
# 我们为什么要考虑架构问题

深度学习领域里面机制（architecture）很重要，玩深度学习核心是玩机制，机制不对数值（算力、数据集大小、神经网络宽度深度、epoch轮数）再高也没用。比如说你用一个线性模型去拟合圆形分类任务的数据你深度和宽度堆得再多loss一样降不了。
一个slogan：”数值是下限，机制是上限。“

在尝试各种机制的很多时候，我们以为似乎用上了更高级的架构，加了更深隐藏层，准确率就会噌噌上涨、loss就会断崖式下降，但是结果甚至不如baseline model。

但是有些时候很简单的设计可以帮助很大。`ResNet`在这方面一直是我的白月光。

```
"That's a thing to note in machine learning, sometimes the thing you thought should work doesn't.

And then the thing you thought might not work does.

It's part science, part art."

------ Daniel Bourke
```

实际上从数学的角度来说，神经网络本质上是在学习某种函数映射，特定的架构是在函数空间中定义并约束模型可以表达的函数集合，可以视作一种在函数空间中的constraint。

假设我们想学习一个未知函数：

$$
f^* : \mathbb{R}^d \rightarrow \mathbb{R}^k
$$

所有可能的映射构成一个极其庞大的函数空间：

$$
\mathcal{F} = \{f : \mathbb{R}^d \rightarrow \mathbb{R}^k\}
$$

当我们选择某种神经网络架构 $\mathcal{A}$ 时，实际上就定义了一个参数化的函数族：

$$
\boxed{
\mathcal{H}_{\mathcal{A}}
=
\{f_{\mathcal{A},\theta} : \theta \in \Theta_{\mathcal{A}}\}
}
$$

其中：

- $\mathcal{A}$：网络架构（Architecture）。
- $\Theta_{\mathcal{A}}$：参数空间（Parameter Space）。
- $\mathcal{H}_{\mathcal{A}}$：假设空间（Hypothesis Space）。
- $f_{\mathcal{A},\theta}$：某一组参数对应的具体函数。

因此：

$$
\mathcal{H}_{\mathcal{A}} \subseteq \mathcal{F}
$$

一个好的架构需要平衡两个问题：

1. 表达能力：函数空间要足够丰富才能够逼近真实目标函数
2. 归纳偏置：要排除不合理的函数/函数族来让神经网络优先学习符合问题性质的函数

constraint太强则可能无法表达真实函数，constraint太弱则增加学习难度和数据需求


---
# 线性和非线性

只要激活函数是线性的，无论堆多少层、加多少神经元，它最终表示的依然是一个彻头彻尾的线性模型，其输出一定是线性的

Universal Approximation Theorem
只要一个前馈神经网络包含至少一层带有”非线性“激活函数的隐藏层，只要神经元足够多，它就可以以任意精度逼近任何连续函数。但是如果没有非线性这个定理会直接作废。

非线性之间亦有分别：

- tanh和Sigmoid：机制很稳，平滑但是上限不高。致命弱点是梯度消失(Gradient Vanishing)。当输入的值很大或者很小的时候，曲线几乎是平的，导数（梯度）趋近于0。在反向传播的时候梯度每传一层衰减一次，如果深度很深传到前面的时候梯度几乎变成零。这就会导致优化器无力更新，变成无能的丈夫（bushi
- ReLU家族：分段折现，机制简单粗暴，一刀斩杀（大于0输出原值小于0直接归零）。完美解决了深层网络的梯度消失问题，计算极快。但是致命弱点是神经元死亡（Dying ReLU)，如果一个神经元的输入一直小于0，它的输出永远是0，梯度也永远是0，不管怎么训练不再更新参数。（`LeakyReLU`解决了这个问题）
- GELU和SiLU：现代大模型标配，机制平滑，结合了Sigmoid的平滑和ReLU的斩杀，不仅避免了神经元死亡，而且在零点附近有“微小的负值输出”，这让神经网络的优化曲面变得极其光滑，收敛速度更快且泛化能力更强

在分类任务的时候我们常常在线性网络里面引入`ReLU`来引入非线性特征，我们管线性层+`ReLU`层的组合网络叫做ReLU网络，ReLU网络本质上是分段线性函数。在二维输入下，线性层可以预测直线，而ReLU层会在直线上面产生一个“折点”，也就是把直线掰成一条折线。

所以ReLU网络在做非线性分类任务的时候，制造非线性的过程就是就是用一个一个线性神经元制造直线，然后再用ReLU层把它们折成折线，用折线的组合来拟合曲线。

在分类更有“非线性”特征的数据集的时候，我们可以通过增加ReLU网络线性层的深度和宽度来提升模型的训练效果。
- 增加ReLU网络线性层的宽度：可以理解为增加多边形的边数这样则更接近曲线
- 增加ReLU网络线性层的深度：有更多折的机会

下面是一个对比实验：
（个人实验链接未公开。）


---

# 分类任务

我们通常会在分类任务中使用`MLP`(全连接神经网络)

在任何深度学习分类任务中，最后一层（输出层）绝对不能放`ReLU`。

在二分类中，我们通过`Sigmoid`函数把logits映射到0到1之间。
- 如果logit是正数，`Sigmoid`输出>0.5 （预测为 Class 1）
- 如果logit是负数，`Sigmoid`输出<0.5 （预测为 Class 0）
如果我们在最后一层用了`ReLU`，所有的输出全是正数，再经过`Sigmoid`，所有的概率全部≥0.5，模型会疯狂地预测所有样本都是Class 1，永远无法正确分类 Class 0

当然第一层（输入层）也不能放`ReLU`
如果输入层放了，那数据的某些feature（负的）会直接归零，信息完全丢失，数据集就毁了

`input_layer`->`hidden_layer`->`output_layer`

我们可以把非线性激活放在`hidden_layer`里面，注意`input_layer`和`output_layer`必须为线性激活。

在分类任务中一般是：
`logits`->`probabilities`-> `labels`
- 双分类任务中我们会用`sigmoid`把`logits`转换成`probabilities`
- 多分类任务中我们会用`softmax`把`logits`转换成`probabilitis`

转换成probabilities之后，我们再用`torch.round`或者`torch.argmax`转换成`labels`

---

# CNN的前向传播数据流

其实可以把`CNN`里面的channels数类比为`MLP`里面的features数。

`CNN`的信息处理本质是将大量含噪的空间像素信息进一步编码，提纯转化成信息密度更高的语义信息。

对于深度学习计算机视觉，不论架构，其核心都是用n个channels（n个features）来学习某个局部位置的特征。

CNN是感受“邻域”
ViT是感受“全局”

可以想象这样一个三维长方体：

二维的图片在x-z平面，向y里面纵深的是channel的维度（相当于有几个feature），然后卷积核在图片上滑动（或者是注意力头一次性算出全局权重），模型学到的是卷积核上的权重。

一个卷积核扫一遍会产生一个channel，我们会在该卷积层定义`out_channels=n`，这个n就是卷积核的数量，所以我们有n个卷积核，总共扫n遍，输入给下一层的就有n个channel。

channel数量=卷积核数量=feature数量=特征图数量

比如说`MNIST`手写数字分类任务：

输入特征是1

`nn.Conv2d(in_channels=1, out_channels=32, kernel_size=3)`

这里我们接收一张channel/feature/特征图维度为1的原始图片，然后用32个长宽分别为3，厚度为1的卷积核扫描32遍，产生“缩水“之后的32个特征图，堆叠成一个三维张量，喂给下一层。

这里我们有32×1×3×3=288个数据类型为`tensor.float32`的数据作为权重。

下一个卷积层我们写：

`nn.Conv2d(in_channels=32, out_channels=64, kernel_size=3)`

这里我们接手channel/feature/特征图维度为32的三维张量，然后用64个长宽分别为3，厚度为32的卷积核扫描64遍，产生进一步”缩水“之后的64个特征图，堆叠成一个三维张量，喂给下一层。

这里我们有64×32×3×3=18432个数据类型为`tensor.float32`的数据作为权重。

...

如此往复就是`CNN`前向传播的数据流。

---

# 架构参数解耦

在现代深度学习中我们常常需要模型架构(Architecture)和模型参数(Weights)解耦 

在写好模型架构的类之后，我们会先设置模型创建函数的列表来存放不同的模型架构：

```
models = [
	lambda: Architecture_1(...)
	lambda: Architecture_2(...)
	lambda: Architecture_3(...)
	...
]
```

然后我们会用下面三行代码来实例化模型架构+权重参数：

```
model = models[i]()              # 创建模型架构
model.load_state_dict(weights)   # 加载训练好的权重
model.eval()                     # 切换到评估模式
```

---

# 关于在实现模型架构的时候到底用显式定义还是用`nn.Sequential`

如果某个block是具有分支的计算流，那最好用显式定义
如果某个block是线性计算流，那可以用`nn.Sequential`来让代码更加整洁

显式定义：

```
class MLP(nn.Module):
	def __init__(self):
		super().__init__()
		self.layer_1 = nn.Linear(
			input_feature,
			hidden_feature
		)
		self.layer_2 = nn.ReLU()
		self.layer_3 = nn.Linear(
			input_feature,
			output_feature
		)
	
	def forward(self,x):
		x = self.layer_1(x)
		x = self.layer_2(x)
		x = self.layer_3(x)
		return x
```

`nn.Sequential`定义：

```
class MLP(nn.Module):
	def __init__(self):
		super().__init__()
		self.layers = nn.Sequential(
			nn.Linear(
				input_feature,
				hidden_feature
			)
			nn.ReLU()
			nn.Linear(
				hidden_feature,
				output_frature
			)
		)
		
	def forward(self):
		return self.layers(self,x)
```

