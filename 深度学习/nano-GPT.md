

一下所有都在预训练`nanoGPT`的语境下展开，不涉及推理和前向传播。

```mermaid
flowchart TD
    idx["输入 token idx (B, T)"]
    wte["wte 词嵌入"]
    wpe["wpe 位置嵌入"]
    embsum["相加 + dropout"]

    idx --> wte & wpe
    wte & wpe --> embsum

    subgraph block["Block × 12"]
        direction TB
        ln1["ln_1 (LayerNorm)"]
        attn["CausalSelfAttention<br/>12 头，因果掩码"]
        add1(("+"))
        ln2["ln_2 (LayerNorm)"]
        mlp["MLP<br/>768→3072, GELU, →768"]
        add2(("+"))
        ln1 --> attn --> add1 --> ln2 --> mlp --> add2
    end

    embsum --> ln1
    embsum -. 残差 .-> add1
    add1 -. 残差 .-> add2

    add2 --> lnf["ln_f (最终 LayerNorm)"]
    lnf --> head["lm_head (Linear)<br/>与 wte 共享权重"]
    head --> logits["logits (B, T, 50304)"]

    classDef emb fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef core fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    class wte,wpe,head emb
    class attn,mlp core
```

# 1.关于自然语言预处理

`nanoGPT`在预训练的时候，会把所有喂给它的语料中的几百万、几千万甚至几亿的Token(不管什么标点、回车、空格)，全部首尾相接，拼成一个极其长的一维数组。

然后我们要生成一个Batch为32，token数为1024的数据。`nanoGPT`会在这个一维数组中，随机抽取32个起点（Random Offsets）

对于每个起点，`nanoGPT`会向后切出1024个Token，作为一组。这里有个细节：因为我们要做“预测下一个Token”，它会把标签向后错开一位。这样切32次我们就得到了一个形状为（32，1024）的标签矩阵。然后我们再用这个标签矩阵去一维数组中索引。

`batch_size`就是每一步训练同时处理几段序列，我们可以把一段序列当成计算机视觉任务里面的一个sample。上图的B就是`batch_size`。

# 2.关于词嵌入和位置嵌入

768指的是词向量嵌入高维空间的维度`n_embd`，50304是`GPT-2`的词表大小`block_size`，1024是模型的最大上下文长度`block_size`。

但是注意一点，`GPT-2`使用的是`BPE`（字节对编码）分词器。它通过统计海量文本，提炼出了50256个高频词根/子词，再加一个特殊的结束符`<|endoftext|>`，总共就是50257个token。但是GPU底层调用的矩阵乘法库`cuBLAS`和Tensor Core如果遇到50257这种极其古怪的数字，在进行内存分块(Tiling)和线程束(Warp)调度的时候，会切出很多奇怪的东西导致内存不对齐(Memory Misalignment)，算力利用率会暴跌。

而我们刚好可以注意到50304是128的倍数：128×393=50304

- `wte`(词嵌入输出张量):形状是`(batch_size, sequence_length, n_embd)`。在`nano-GPT`里面是`(32, 1024, 768)`(32组，每组1024个token，每个token 768维)。
- `wpe`（位置嵌入切片张量):形状是`(sequence_length, n_embd)`。在`nano-GPT`里面是`(1024, 768)`(取1024个token，每个token 768维)

（配图仅在本地保留。）

# 3.关于注意力头

我们可以把一个注意力头(Attention Head)类比成`CNN`里面的一个特征图(channel/feature map)

注意力头是特征特化的，12个头里，Head 1可能只找“代词指代关系”，Head 2可能只找“语法结构”， Head 3可能只找“位置相邻的词”。它们本质上都是在提取不同维度的特征。并且Transformer最后会把所有Head计算出的结果拼接起来，再乘上输出矩阵变成最终输出。

# 4.关于一个block

我们来分析一下一个block里面前向传播的时候的信息流：

张量进入Block，Attention会观察全局。通过Q，K，V的矩阵乘法，计算出一个token跟全局其它所有token的关系。这样做就会把上下文（这个batch）的信息，全部整合到当前Token的向量里。然后把这个信息送到MLP(FFN)里面。它会先把输入张量映射到一个维度四倍大的高维空间，疯狂在这个高维空间里面变形、挤压、非线性加工，提取出高级的“语义特征”。

残差连接实现两个事情：
1. 在传入下一层/下一个block的时候不要忘了之前的信息
2. 反向传播的时候梯度不会消失，可以堆更多层

# 5.关于为什么用`layernorm`而不用`batchnorm`

我们还是看`(batch_size, sequence_length, n_embd)`，
`batchnorm`是对每个特征维度在`batch_size`×`sequence_length`个数上求均值和方差，做normalization，统计量要跨样本、跨位置算；`layernorm`对每个token在它自己的`n_embd`个数上求均值和方差，每个token只看自己（固定在batch里面的位置和在sequence里面的位置）

如果我们用`BatchNorm`的话会带来一些问题：

1. 泄露未来信息：在训练的时候`BatchNorm`是在所有特征维度上做的平均和方差，那第i个特征维度归一化之后就带上了未来token的信息，掩码注意力直接白做。
2. 训推行为不一致
3. 序列长度不一、有padding的时候统计量会被污染：文本长度不一样，对于相对较短的序列要补上padding(相当于注入一些无意义的值，比如0或者pad token)。`BatchNorm`是逐个特征维度去统计batch内所有token在该维度上的分量的。如果padding token也参与统计，它们在每一维的分量都会混进这一维的均值和方差里面，于是真实token在每一维上的分量都会被拉偏。
4. 文本的batch统计量不稳：文本中同一个token的同一个特征维度在不同句子和不同词之间波动很大，batch统计量方差大，训练会抖动。

# 6.关于掩码注意力

GPT是一个自回归模型，它的任务是根据已有的token预测下一个token。掩码注意力是为了防止当前token在计算Attention的时候获取未来token的信息。

我们假设输入序列是：

`I love deep learning`

那么每个token可以获得的信息是（注意attention实现的时候是计算每个Key在Query下的attention）：

（配图仅在本地保留。）

这相当于划定了Query的注意力边界。

代码实现：

```
att = att.masked_fill(
	self.bias[:, :, :T, :T] == 0,     # 二维切片是下三角boolean矩阵
	float("-inf")                     # 把所有True的位置换成负无穷
)
```

这里T是当前实际输入x的Token数量

# 7. 关于语言模型输出头

语言模型输出头的任务本质上是把每个Token的上下文特征向量从Feature Space映射到Vocabulary Space，从而得到词表中每一个候选Token作为下一个Token的预测分数。

经过Transformer之后，每个Token都具有一个包含上下文信息的C维特征向量，维度是768：

（配图仅在本地保留。）

经过Language Modeling Head，我们假设词表只有8个token，则输出：

（配图仅在本地保留。）

矩阵中每个元素的意义是这样：

例如第二行第三列的4.9，表示在已知上下文是`I love`的情况下，模型对下一个Token是`deep`给出的预测分数是4.9。

再比如第一行第三列的1.2，表示在已知上下文是`I`的情况下，模型对下一个Token是`deep`给出的预测分数是1.2。

再比如第二行第四列的2.1，表示在已知上下文是`I love`的情况下，模型对下一个Token是`learning`给出的预测分数是2.1。

数学公式做参考：

$$\underbrace{X}_{(B,T,C)} @ \underbrace{W_{\text{LM}}^T}_{(C,N_{\text{vocab}})} = \underbrace{\text{Logits}}_{(B,T,N_{\text{vocab}})}$$
# 8. 关于损失函数

**交叉熵损失**（cross-entropy）

**1. 模型输出 `logits`，形状 `(B, T, V)`。** 每个token位置都有 V = 50304 个分数，对应词表里每个 token。
**2. 答案是 `targets`，形状 `(B, T)`。** `get_batch` 里的 `y`，词表id对应正确的下一个 token。
**3. 对每个位置：`softmax` 转成概率。**

```python
loss = F.cross_entropy(
	logits.view(-1, logits.size(-1)),   # (B, T, V) -> (B*T, V)
	target.view(-1),                    # (B*T,)
	ignore_index=-1
)
```

**为什么要 `view`？** `F.cross_entropy` 要求输入是 `(N, 类别数)`，答案是 `(N,)`，也就是 N 个独立样本的分类问题。它不关心哪个位置属于哪句话，所以把 B 和 T 两个维度压平成一维，变成 B×T 个"从 50304 个类别里选一个"的分类问题。

**几个有用的参考值**

1. **初始loss应该约为10.8**：初始化完成模型对词表里所有token的打分差不多，相当于均匀地猜，每个token被猜中的概率约为1/50304。那`loss=−log(1/50304) = ln(50304) ≈ 10.83`。
2. **困惑度（perplexity）：e^loss**：意思是模型平均“在多少个候选之间犹豫”。比方说 loss = 3的时候困惑度约为20，相当于模型会在20个词里犹豫。
3. **大概的目标**: 在Tiny Shakespeare上用`GPT-2`分词，小模型从头训练，验证集loss能降到5左右就说明模型学到了东西；如果发现train loss还在降要注意过拟合，因为这个数据集只有约30万个token。

# 9.关于`wte`、`wpe`和`nn.Embedding()`

`nn.Embedding()`可以建立tokenized之后的自然语言文本和高维特征空间中向量的关系（通过词表`wte`）。

我们知道`GPT-2`的映射词表有50257个token，为了让GPU算的更快向上补齐到50304，每个token对应一个高维特征空间中的向量，在`nanoGPT`里面我们把向量维度设为768维。

我们拿到形状为（B， T）的token id张量之后，在每个token的位置去用id找词表中对应的768维向量，然后把那个位置上的id替换成C维向量，形成三维向内的纵深，这样我们输出的张量就是（B, T, C）

```python
torch.nn.Embedding(num_embeddings, embedding_dim)
```

| 参数               | 含义                                        |
| ---------------- | ----------------------------------------- |
| `num_embeddings` | 映射词表里有多少个token（`nanoGPT` 的 `wte` 是 50304） |
| `embedding_dim`  | 高维特征空间的向量有多少维（768）                        |

假设嵌入维度是 4，嵌入矩阵是：

| ID  | Token | 向量                     |
| --- | ----- | ---------------------- |
| 0   | 我     | [0.1, 0.2, -0.1, 0.3]  |
| 1   | 爱     | [0.4, -0.2, 0.5, 0.1]  |
| 2   | 你     | [-0.3, 0.6, 0.2, -0.4] |
| 3   | <unk> | [0, 0, 0, 0]           |

`wpe`（word position embedding）是位置嵌入表，给序列里的每个位置分配一个与高维向量，让模型知道每个 token 在序列中的第几位。注意力本身不区分顺序，没有位置信息的话，"狗咬人"和"人咬狗"在模型看来是一样的。

```python
wpe = nn.Embedding(config.block_size, config.n_embd)
```

| 参数                  | 含义                                               |
| ------------------- | ------------------------------------------------ |
| `config.block_size` | 一共有多少个位置，也就是最大上下文长度 `block_size`（nanoGPT 是 1024） |
| `config.n_embd`     | 每个位置向量的维度，跟 `wte` 相同（768），这样两者才能相加               |

区分二者输入：`wte` 的输入是 token id，形状 `(B, T)`；`wpe` 的输入是position id`torch.arange(T)`，即 `[0, 1, 2, ..., T-1]`，形状 `(T,)`。查表后把维度为C并且携带位置特征的向量替换掉position id，得到 `(T, C)`。

`pos_embd` 没有 batch 维度，因为对于这个batch里面的所有sequence，只要位置一样（比如说都是sequence中的第一个token），position id对应出来的高维位置特征的向量都是一样的。相加时 PyTorch 自动把 `(T, C)` 广播到 batch 里的每一个序列上。

```python
token_embd = self.transformer.wte(idx)                               # (B, T, C)
pos_embd = self.transformer.wpe(torch.arange(t, device=idx.device))  # (T, C)
x = token_embd + pos_embd                                            # (B, T, C)
```

`wte`和`wpe`都是可训练模块，也就是说我们把文本喂给`nanoGPT`，它会自己学习高维特征空间中token和token之间的语义关系和位置关系
