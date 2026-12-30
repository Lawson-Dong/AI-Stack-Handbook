
## 1. 数据分布消融（Data Distribution Ablation）

研究真实数据与合成数据的最佳组合。

严格来说，本次竞赛对应真实采集图像和合成图像。

|实验编号|Real|Synthetic|
|---|--:|--:|
|D0|100%|0%|
|D1|90%|10%|
|D2|75%|25%|
|D3|50%|50%|
|D4|25%|75%|
|D5|10%|90%|
|D6|0%|100%|
|D7|Synthetic Pretrain|Real Fine-tuning|
|D8|动态混合比例|动态混合比例|

这里的比例指训练采样比例，固定总训练步数。

## 2. 神经网络架构与损失函数消融（Architecture & Loss Ablation）

### 2.1 Backbone

|编号|Architecture|
|---|---|
|M0|ResNet50|
|M1|ResNet101|
|M2|ConvNeXt-Tiny|
|M3|ConvNeXt-Base|
|M4|ViT-B/16|
|M5|DINOv2 ViT-B/14|
|M6|TransReID|
|M7|Part-Aware Transformer|

### 2.2 Loss Function

|编号|Loss Function|
|---|---|
|L0|ID Loss|
|L1|Triplet Loss|
|L2|Soft Margin Triplet Loss|
|L3|Contrastive Loss|
|L4|SupCon Loss|
|L5|ArcFace|
|L6|ID + Triplet|
|L7|ID + Soft Margin Triplet|
|L8|ID + SupCon|
|L9|ID + Category + Triplet|

其中 L9 可以用来研究辅助分类任务是否有利于实例检索。

## 3. 联合损失权重消融（Loss Weighting Ablation）

我建议将你说的「联合损失函数分布」正式命名为 **Loss Weighting Strategy**。

以 ID Loss 和 Triplet Loss 为例：

\[ \boxed{ \mathcal L_{\text{total}} = \lambda_1\mathcal L_{\text{ID}} + \lambda_2\mathcal L_{\text{Triplet}} } \]

### 3.1 静态权重消融

|编号|ID Loss|Triplet Loss|
|---|--:|--:|
|W0|1.00|0.00|
|W1|1.00|0.25|
|W2|1.00|0.50|
|W3|1.00|1.00|
|W4|1.00|2.00|
|W5|1.00|4.00|
|W6|0.00|1.00|

### 3.2 动态权重消融

这里可以尝试一个值得验证的假设。

训练初期侧重身份分类，建立初步的类别可分性；训练后期逐渐提高度量学习的权重，优化检索排序。

例如：

\[ \lambda_{\text{ID}}(t) = 1-0.8\frac{t}{T} \]\[ \lambda_{\text{Triplet}}(t) = 0.2+0.8\frac{t}{T} \]

|训练进度|ID 权重|Triplet 权重|
|---|--:|--:|
|0%|1.0|0.2|
|25%|0.8|0.4|
|50%|0.6|0.6|
|75%|0.4|0.8|
|100%|0.2|1.0|

权重相同并不意味着梯度贡献相同，因此还应记录各个损失对共享 Encoder 的梯度范数。

---

# 二、组合消融策略

真正重要的是研究这三条主线之间的**交互效应（Interaction Effects）**。

例如：

- ResNet50 的最佳合成数据比例可能是 25%。
- ViT 的最佳合成数据比例可能是 50%。
- 合成数据越多，最佳 Triplet Loss 权重可能越大。
- 某种架构可能更适合动态损失权重。

以上都是待验证的假设。

因此，我们不能简单地将三组独立实验的第一名组合起来，就认为得到了最优模型。

我建议分阶段推进。

|阶段|实验内容|预计配置数|
|---|---|--:|
|Stage 0|建立 Baseline 与本地验证体系|1|
|Stage 1|数据分布消融|9|
|Stage 2|Backbone 消融|8|
|Stage 3|Loss Function 消融|10|
|Stage 4|联合损失权重消融|10|
|Stage 5|优秀候选配置交叉组合|24|
|Stage 6|超参数精调与多随机种子验证|视结果决定|
|Stage 7|Ensemble、TTA、Re-ranking|视结果决定|

前期筛选时保留多个候选，并穿插少量交叉实验，降低错过最佳组合的风险。

# 三、统一实验记录体系

每次实验都记录以下信息：

|类别|指标|
|---|---|
|**核心评价指标**|**Validation mAP@100**|
|检索性能|Rank-1、Rank-5、Rank-10|
|训练状态|Train Loss、Validation Loss|
|数据分布|Real Ratio、Synthetic Ratio|
|模型配置|Backbone、Embedding Dimension|
|损失配置|Loss Type、Loss Weight|
|表征几何|PR、Effective Rank、Fisher Ratio|
|梯度分析|Gradient Norm、Gradient Cosine Similarity|
|工程性能|Training Time、GPU Memory|
|官方评分|Kaggle Public Score|

本地验证集必须按照 Object ID 隔离，并尽可能模拟官方跨摄像头检索场景。