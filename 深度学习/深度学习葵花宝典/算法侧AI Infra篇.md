
# 省显存小妙招

## 1.`loss.item()`

每个epoch在batch上累加loss的时候可以在loss后面加上`.item()`以防止显存爆炸并且提升代码运行速度。

在PyTorch中，`loss`的本质是一个张量。并且它是通过模型前向传播计算出来的，所以它内部包含了一个`grad_fn`(梯度函数)属性。这个属性记录了整个模型计算的过程（也就是计算图），方便后续调用`loss.backward()`进行反向传播求导。

如果我们直接写`train_loss += loss`, `train_loss`本质上也是一个Tensor，每次循环累加`train_loss`都会把当前batch的整个计算图连接起来，`train_loss`会在训练进行时变得越来越庞大，显存占用上升，最终可能会导致Out of Memory，即`OOM`。

用`loss.item()`的时候，PyTorch会提取这个Tensor里面的纯数值(Python float)，相当于把计算图丢掉了，大大节省内存。

代码如下做参考：

```
for batch, (X_train, y_train) in enumerate(train_dataloader):

	X_train, y_train = X_train.to(device), y_train.to(device)

    y_train_pred = model(X_train)

    loss = loss_fn(y_train_pred, y_train)
    acc = accuracy_fn(
        y_true=y_train,
        y_pred=y_train_pred.argmax(dim=1)
    )

    optimizer.zero_grad()

    loss.backward()

    optimizer.step()

    train_loss += loss.item()        #  <------------- AT HERE!!!!!!
    train_acc += acc

train_loss /= len(train_dataloader)
train_acc /= len(train_dataloader)

print(f"Train loss: {train_loss:.5f} | Train accuracy: {train_acc:.2f}%")
```



## 2.`optimizer.zero_grad(set_to_none=True)`

首先我们理解梯度储存在哪里，在PyTorch中，每个可训练参数都可以拥有一个`.grad`属性，用于存储`loss.backward()`计算得到的梯度。

举个例子：

```
import torch

w = torch.tensor([1., 2., 3.], requires_grad=True)

loss = (w ** 2).sum()
loss.backward()

print(loss)
print(w.grad)
```

输出：

```
tensor(14., grad_fn=<SumBackward0>)
tensor([2., 4., 6.])
```

此时，GPU上不仅存储了模型参数，还存储了对应的梯度Tensor。

```mermaid
flowchart TB
    subgraph GPU["GPU Memory"]
        direction TB

        subgraph P["Parameter (w)"]
            direction LR
            W1["1.0"] ~~~ W2["2.0"] ~~~ W3["3.0"]
        end

        subgraph G["Gradient (w.grad)"]
            direction LR
            G1["2.0"] ~~~ G2["4.0"] ~~~ G3["6.0"]
        end

        P ~~~ G
    end

    classDef parameter fill:#e0ecff,stroke:#3b82f6,color:#1e293b;
    classDef gradient fill:#fff0dc,stroke:#d97706,color:#1e293b;

    class W1,W2,W3 parameter;
    class G1,G2,G3 gradient;

    style GPU fill:transparent,stroke:#999999
    style P fill:transparent,stroke:transparent
    style G fill:transparent,stroke:transparent
```

如果我们不清除梯度，下一次我们调用`loss.backward()`的时候，PyTorch默认会将新计算的梯度累加到已有的梯度上，而不是直接覆盖。所以在训练的时候我们要用`optimizer.zero_grad()`在反向传播之前清除上一轮的梯度。

对于`optimizer.zero_grad(set_to_none=False)`，它会将梯度Tensor的所有元素设置为零，但是存储梯度的Tensor依然存在，依旧会占用显存。

对于`optimizer.zeor_grad(set_to_non=True)`，直接解除`.grad`对梯度Tensor的引用，相当于把原来梯度Tensor直接从内存里面扔掉，留出来占用的内存。

```mermaid
flowchart TB
    subgraph Original["Original Gradient"]
        direction LR
        G1["2.0"] ~~~ G2["4.0"] ~~~ G3["6.0"]
    end

    Original -->|set_to_none=False| Zero
    Original -->|set_to_none=True| None

    subgraph Zero["False"]
        direction LR
        Z1["0.0"] ~~~ Z2["0.0"] ~~~ Z3["0.0"]
    end

    subgraph None["True"]
        N["None"]
    end

    Zero --> A["Tensor 仍然存在<br/>需要执行置零操作"]
    None --> B["解除 Tensor 引用<br/>不需要逐元素置零"]

    A --> C["保留显存占用"]
    B --> D["显存可以被重新利用"]

    classDef tensor fill:#e0ecff,stroke:#3b82f6,color:#1e293b;
    classDef none fill:#f0f8f3,stroke:#16a34a,stroke-dasharray:5 5,color:#1e293b;
    classDef description fill:transparent,stroke:transparent;
    classDef retained fill:#e0ecff,stroke:transparent,color:#1e293b;
    classDef released fill:#dcfce7,stroke:transparent,color:#1e293b;

    class G1,G2,G3,Z1,Z2,Z3 tensor;
    class N none;
    class A,B description;
    class C retained;
    class D released;

    style Original fill:transparent,stroke:transparent
    style Zero fill:transparent,stroke:transparent
    style None fill:transparent,stroke:transparent
```

那下一次Backward怎么办？如果`set_to_none=False`，相当于我们在全零的梯度张量上进行累加；如果`set_to_none=True`，则直接将梯度存入`.grad`，不需要与一个全零Tensor进行张量加法，也可以提升计算效率。

整体代码示意如下：

```
for batch, (X_train, y_train) in enumerate(train_dataloader):

	X_train, y_train = X_train.to(device), y_train.to(device)

    y_train_pred = model(X_train)

    loss = loss_fn(y_train_pred, y_train)
    acc = accuracy_fn(
        y_true=y_train,
        y_pred=y_train_pred.argmax(dim=1)
    )

    optimizer.zero_grad()

    loss.backward()

    optimizer.step(set_to_none=False)    #  <------------- AT HERE!!!!!!

    train_loss += loss.item()        
    train_acc += acc

train_loss /= len(train_dataloader)
train_acc /= len(train_dataloader)

print(f"Train loss: {train_loss:.5f} | Train accuracy: {train_acc:.2f}%")
```

---

# 权重的存储方式

深度学习模型的权重本质上是一个多维数组（张量）

在训练过程中，权重在显存里，每一层的权重组成一个张量对象，一个张量对象由两部分组成：

- 元数据：形状(shape)、数据类型(`dtype`，如`float32`、`bfloat16`)、步长(stride)、所在设备(`cpu`或`cuda：0`)
- 数据本身：一块连续的一维内存，按行优先顺序存放所有数字。比如形状为`[4096，4096]`、类型为`bf16`的矩阵，就是`4096×4096×2 字节 ≈ 32MB` 的一段连续字节。

训练结束之后，我们用PyTorch的`model.state_dict()`来返回一个有序字典：

```
python
{
  "embed_tokens.weight":            Tensor[32000, 4096],
  "layers.0.self_attn.q_proj.weight": Tensor[4096, 4096],
  "layers.0.mlp.up_proj.weight":     Tensor[11008, 4096],
  ...
  "lm_head.weight":                 Tensor[32000, 4096],
}
```

这个字典里面键值对的值对应的数据类型是`torch.Tensor`。模型里面的参数类型是`nn.Parameter`，但`model.state_dict()`默认会对每个参数调用`.detech()`。注意这里只存参数，不存网络结构。如果我们要用这个权重和其对应的网络结构做前向传播，我们需要先用代码把模型结构建好，再把权重按这个字典对应的key一一塞进各层。

我们估算权重文件大小的时候用如下公式：

文件大小 ≈ 参数量 × 每个参数的字节数(这个看`dtpye`)

如下是`dtype`和字节数的对照表，作为参考：

| dtype               | PyTorch 写法              | 位数     | 字节数 | 说明                                       |
| ------------------- | ----------------------- | ------ | --- | ---------------------------------------- |
| float64 / double    | `torch.float64`         | 64     | 8   | 科学计算用，深度学习很少用                            |
| **float32 / fp32**  | `torch.float32`         | 32     | 4   | PyTorch 默认类型，也用于主权重和优化器状态                |
| tf32                | （计算模式）                  | 19 有效位 | 4   | 只是 Ampere 及更新 GPU 上矩阵乘法的内部精度，存储时仍然是 fp32 |
| **bfloat16 / bf16** | `torch.bfloat16`        | 16     | 2   | 指数范围和 fp32 相同，现在大模型训练和推理的主流              |
| **float16 / fp16**  | `torch.float16`         | 16     | 2   | 精度比 bf16 高，但范围小，容易溢出                     |
| fp8（E4M3 / E5M2）    | `torch.float8_e4m3fn` 等 | 8      | 1   | 在 H100 等新卡上用于训练和推理                       |
| int8                | `torch.int8`            | 8      | 1   | 常见的量化类型                                  |
| uint8               | `torch.uint8`           | 8      | 1   | 常用来存图像像素，或打包低位数据                         |
| int4 / nf4          | （打包存储）                  | 4      | 0.5 | 每两个数打包进一个字节，GPTQ、AWQ、QLoRA 用             |
| fp4（MXFP4 / NVFP4）  | （打包存储）                  | 4      | 0.5 | Blackwell 一代 GPU 支持                      |
| int64 / long        | `torch.int64`           | 64     | 8   | 索引和 token id 的默认类型                       |
| int32               | `torch.int32`           | 32     | 4   |                                          |
| int16               | `torch.int16`           | 16     | 2   |                                          |
| bool                | `torch.bool`            | 8      | 1   | 每个布尔值占 1 字节，不是 1 bit                     |
| complex64           | `torch.complex64`       | 64     | 8   | 实部、虚部各占一个 fp32                           |

在定义PyTorch模型之后，即执行`model = Model()`后，权重以**树状结构**挂在模型对象上

举个例子：
```
class Model(nn.Module):
	def __init__():
		super().__init__()
		self.fc1 = nn.Liner(4,8)
		self.block = nn.Sequential(
			nn.ReLU(),
			nn.Linear(8,2)
		)
		self.bn = nn.BatchNorm1d(8)
		
model = Model()
```

实例化完成之后，对象内部大概是这样：

```
model (Model)
├── _parameters: {}                      ← Model 自己没有直接定义参数
├── _modules:
│   ├── "fc1"  → Linear
│   │     └── _parameters: {"weight": Parameter[8,4], "bias": Parameter[8]}
│   ├── "block" → Sequential
│   │     └── _modules:
│   │          ├── "0" → ReLU    (没有参数)
│   │          └── "1" → Linear
│   │               └── _parameters: {"weight": Parameter[2,8], "bias": Parameter[2]}
│   └── "bn" → BatchNorm1d
│         ├── _parameters: {"weight": [8], "bias": [8]}       ← 可训练
│         └── _buffers: {"running_mean": [8], "running_var": [8], "num_batches_tracked": []}  ← 不训练，但会保存
```

在模型里面，parameters本质上是Tensor，因为`nn.Parameter`是`torch.Tensor`的子类，默认`requires_grad=True`。每个张量只想一块底层的Storage，即一段连续的一维内存。实例化时这块内存在CPU上，`dtype`默认是`float32`。所以在GPU上训练的时候我们需要`model.to(device)`

此外，如果我们把模型看成”架构(architecture) + 权重(weight)"，架构本身也占用内存，但是占用的是Python对象的内存。

以上面的`model = Model()`为例，“**架构**“实际上是如下的东西：
- 每个模块的实例：一个`nn.Linear`、`nn.ReLU`就是一个Python对象，内部带着`_parameters`、`_modules`、`_buffers`、钩子等若干字典
- 超参数属性：比如`in_features=4096`、`eps=1e-5`、`training=True`，都是普通的Python`int`、`float`、`bool`等数据类型
- 类的代码：`forward`等方法编译后的字节码。每个类只存一份，不随实例数量增加。
- 张量的元数据：每个参数的Python包装对象，记录`shape`、`stride`、`dtype`、`device`，以及指向Storage的指针，每个大约几百字节

当我们把模型移到GPU后，架构仍然留在CPU。`model.to(device)`只会把张量的数据搬到显存。模块对象、字典、张量元数据都还是CPU内存里的Python对象，只不过Storage指针改成指向显存地址。

可以在PyTorch里面验证：只建架构而不分配权重

PyTorch有一个[`meta`](https://docs.pytorch.org/docs/2.15/meta.html)设备，是一个"虚拟设备"，放在上面的张量只记录形状和类型而不分配实际内存。我们可以在PyTorch里面做个实验：

```
import torch
import torch.nn as nn

with torch.device("meta"):
	model = nn.Sequential(*[nn.Linear(4096, 4096) for _ in range(32)])
	
print(model[0].weight)
```

输出长这样：

```
Parameter containing:
tensor(..., device='meta', size=(4096, 4096), requires_grad=True)
```

对meta设备上的张量做运算，只输出结果的形状而不做真正的计算：

```
a = torch.empty(32, 4096, device="meta")
w = torch.empty(4096, 11008, device="meta")
y = a @ w
print(y)
```

输出：

```
torch.Size([32, 11008])
tensor(..., device='meta', size=(32, 11008))
```

Hugging Face在加载大模型的时候就用了这个技巧：先在meta设备上"空建"架构，再把权重逐个加载进去，避免在内存里先随机初始化一遍、再整个覆盖掉。

同时分布式训练的时候也可以这样做按需分配：`FSDP`、`TorchTitan`等分布式训练框架会先在meta上建整个模型，再让每张卡只为自己负责的那一份参数分配真实内存，这样就不会出现每场卡里面都加载完整权重的情况。
