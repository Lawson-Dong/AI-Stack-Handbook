
# `nn.Dropout()`

我们先说Dropout，Dropout的作用主要是防止过拟合，在此之前要先了解Dropout在干什么，以及PyTorch里面不同的Dropout有什么区别。

在训练的时候，`nn.Dropout(p=0.5)`对输入张量的每个元素独立地以0.5的概率置零，并有0.5的概率保留并乘以`1/(1-p)=2`做缩放，也就是期望丢掉一半的输出特征/单元并且剩下的保留做缩放，作为下一层的输入。注意这里不是精确丢一半，也不是永久删除。每一个训练`epoch`丢掉的神经元集合大概率不一样。

Dropout处理的是张量，不是对architecture里的神经元和channel做操作，Dropout之后architecture还是那个architecture但是输出会变。输出变的不是数据结构，该是多少维度的张量还是多少维度的张量，只是从数学期望的角度说一半的值归零了。

一般情况下我们会用下面两种Dropout方式：

| 特性         | [**nn.Dropout**](https://docs.pytorch.org/docs/2.15/generated/torch.nn.modules.dropout.Dropout.html) | [**nn.Dropout2d**](https://docs.pytorch.org/docs/2.15/generated/torch.nn.Dropout2d.html) |
| ---------- | ---------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| **丢弃粒度**   | 单个神经元数值                                                                                              | 整个**2D通道**（2D特征图）                                                                        |
| **输入形状示例** | `(N, features)`                                                                                      | `(N, C, H, W)`                                                                           |
| **典型搭配层**  | 全连接层 `nn.Linear`                                                                                     | 二维卷积层 `nn.Conv2d`                                                                        |
| **设计目的**   | 通用正则化，防止全连接层过拟合                                                                                      | 在图像数据中促进特征图独立性                                                                           |

用`nn.Dropout()`的话，要放在`Linear()`层前`Flatten()`层后面。即:

```
Flatten → Dropout → Linear
```

写成代码就是：
```
self.classifier = nn.Sequential(
        nn.Flatten(),
        nn.Dropout(p=0.5),
        nn.Linear(
            in_features=hidden_units*7*7,
            out_features=output_shape
        )
    )
```


在这个位置，`Linear` 层是极其容易“死记硬背”的（参数量爆炸会导致过拟合）。我们在特征进入全连接层之前，随机把它们“断网”一半（`p=0.5`)，这就逼迫 `Linear` 层不能依赖某几个特定的特征，必须学会用各种残存的线索来做分类。

在推理的时候我们想用完整的模型做前向传播，不想用`nn.Dropout()`，这时候PyTorch的自动化处理包会帮我们。我们只需要用`model.eval()`就可以关闭Dropout，而如果我们使用`model.train()`，Dropout就会被启用，随机置零并缩放。

---

