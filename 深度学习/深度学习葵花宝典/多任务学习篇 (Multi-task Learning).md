
# 核心思想

假设我们有三个不同的学习任务，传统的Single-Task Learning会分别训练三个神经网络，而Multi-Task Learning会做出一个很优雅的假设：

不同任务之间，是否存在可以共同利用的底层信息和表征？

如果存在，我们就可以尝试使用多任务学习的架构。

当然，不同的任务意味着我们要优化不同的损失函数，所以这个时候对于优化目标的确认、数学翻译和不同优化目标之间的权衡（以上统称损失函数设计）变得格外重要。


# 经典架构

我们看奠基论文[Multitask Learning: A Knowledge-Based Source of Inductive Bias](https://static.aminer.org/pdf/PDF/000/334/653/multitask_learning_a_knowledge_based_source_of_inductive_bias.pdf)的这个架构图：

（配图仅在本地保留。）

我们可以把它redraw成一个更直观的图：

（配图仅在本地保留。）

这就是多任务学习中非常经典的Hard Parameter Sharing

数学上，设共享隐藏层为：

$$
\mathbf{h} = \sigma(W_s\mathbf{x} + b_s)
$$

四个任务分别拥有独立的输出层参数：

$$
\hat{y}_1 = g_1(W_1\mathbf{h} + b_1)
$$
$$
\hat{y}_2 = g_2(W_2\mathbf{h} + b_2)
$$
$$
\hat{y}_3 = g_3(W_3\mathbf{h} + b_3)
$$
$$
\hat{y}_4 = g_4(W_4\mathbf{h} + b_4)
$$


# 优化目标设计

`MTL`真正有趣的地方，在于优化目标的设计，而不仅仅是Shared Backbone的架构设计。

## 1.Weighted Sum Design

假设我们有四个任务，每个任务都有自己的 Loss Function：
$$
\mathcal{L}_1,\quad \mathcal{L}_2,\quad \mathcal{L}_3,\quad \mathcal{L}_4
$$
最直接的设计是 Weighted Sum：
$$
\mathcal{L}_{\text{total}}
=
\sum_{i=1}^{4}\lambda_i\mathcal{L}_i
$$
其中 $\lambda_i$ 是第 $i$ 个任务的损失权重（Loss Weight）。

这样的好处是简洁，但是会存在如下问题：

### (1) Gradient Conflict

$\mathcal{L}_{\text{total}}=0$，梯度消失直接不更新权重了

### (2) Gradient Magnitude Imbalance

即使不同任务之间完全不存在Gradient Conflict, 其梯度大小也可能存在巨大差异

定义第 $i$ 个任务对 Shared Backbone 的梯度：
$$
\mathbf{g}_i=\nabla_{W_s}\mathcal{L}_i
$$
Shared Backbone 的实际梯度为：
$$
\mathbf{g}_{\text{total}}
=
\sum_{i=1}^{4}\lambda_i\mathbf{g}_i
$$
假设两个任务的梯度幅值分别为：
$$
\|\mathbf{g}_1\|_2=100,\qquad
\|\mathbf{g}_2\|_2=1
$$

在两个任务的 Loss Weight 相等的情况下，即使二者的梯度方向不冲突，最终更新方向仍然可能几乎完全由 Task 1 主导。

这会导致 **Task Dominance（任务主导）**，使得共享表征过度偏向某一个任务。

