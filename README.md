# AI-Stack-Handbook

**人工智能技术栈与实践宝典** · 简体中文 | [Read the handbook in English](README.en.md)

这里记录我在真实项目和算法研究中遇到的问题，以及我如何用推导、代码和实验去理解它们。笔记主要用简体中文撰写，保留了常用的英文术语和代码示例。

## 从一次训练开始

同一个问题可以从三个角度读。例如，训练一个图像分类器时，先看原始数据能提供哪些特征，再看如何调整预训练模型，最后回到训练循环，检查梯度和显存是怎样管理的。

| 技术主线 | 要回答的问题 | 在实践中的作用 |
| --- | --- | --- |
| AI Model & Algorithm | 模型学什么，如何判断改进有效？ | 选择模型、学习方法和评估方式 |
| AI Infrastructure | 怎样让训练和推理高效运行？ | 提供计算、内存管理和系统支持 |
| Data Infrastructure | 输入从哪里来，质量如何保证？ | 生产、组织、验证和管理数据 |

三条主线描述长期方向。当前数据方向主要涉及特征需求和训练时的数据加载。完整的数据生产、版本管理与质量验证仍待积累。

<!-- AUTO-GENERATED-INDEX:START -->

## 知识地图

- **模型与算法** · [正规方程与参数估计](%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8.md) · [Dropout 与推理模式](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E4%B8%8D%E5%90%8C%E7%9A%84layer.md) · [ResNet 迁移学习与分组学习率](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%BF%81%E7%A7%BB%E5%AD%A6%E4%B9%A0%E7%AF%87.md) · [软投票与标签预测](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E9%9B%86%E6%88%90%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
- **AI 计算基础设施** · [大语言模型推理请求流程](AI%20Infra/AI%20Infra%20notes.md) · [梯度、显存与权重存储](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%AE%97%E6%B3%95%E4%BE%A7AI%20Infra%E7%AF%87.md) · [用 DataLoader 组织训练与验证循环](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%AE%AD%E7%BB%83%E7%AF%87.md)
- **数据基础设施** · [从原始数据确定特征需求](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%89%B9%E5%BE%81%E5%B7%A5%E7%A8%8B%E7%AF%87.md) · [用 DataLoader 组织训练与验证循环](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%AE%AD%E7%BB%83%E7%AF%87.md)

## 实践索引

- [ResNet 迁移学习与分组学习率](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%BF%81%E7%A7%BB%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
- [软投票与标签预测](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E9%9B%86%E6%88%90%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
- [用 DataLoader 组织训练与验证循环](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%AE%AD%E7%BB%83%E7%AF%87.md)

<details>
<summary>按原目录浏览 8 篇笔记</summary>

- **AI Infra**
  - [AI Infra notes](AI%20Infra/AI%20Infra%20notes.md)
- **机器学习**
  - [机器学习葵花宝典](%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8.md)
- **深度学习**
  - **深度学习葵花宝典**
    - [不同的layer](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E4%B8%8D%E5%90%8C%E7%9A%84layer.md)
    - [特征工程篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%89%B9%E5%BE%81%E5%B7%A5%E7%A8%8B%E7%AF%87.md)
    - [算法侧AI Infra篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%AE%97%E6%B3%95%E4%BE%A7AI%20Infra%E7%AF%87.md)
    - [训练篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%AE%AD%E7%BB%83%E7%AF%87.md)
    - [迁移学习篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%BF%81%E7%A7%BB%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
    - [集成学习篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E9%9B%86%E6%88%90%E5%AD%A6%E4%B9%A0%E7%AF%87.md)

</details>

<!-- AUTO-GENERATED-INDEX:END -->

实践索引指向笔记中的实现与分析。一个练习可能同时涉及数据、模型和计算，因此会出现在多个入口。尚未核实公开范围的项目和附件不列入首页。

## 学习方法

从一个可以动手验证的问题开始（Learning by Doing），把理论写成实现（Theory into Practice），用实验检验判断（Experiment-driven Learning）。工程中出现的限制会引出新的研究问题（Research through Engineering），复盘时再修正笔记（Continuous Improvement）。

**Theory → Implementation → Experiment → Engineering → Reflection → Knowledge**

## 阅读与参与

- 在 GitHub 上按问题选择知识地图中的入口，或展开原目录查找文件。分类依据见[知识结构](docs/knowledge-structure.md)。
- 在本地用 Obsidian 将仓库副本作为库打开，从 `README.md` 开始。阅读导航无需社区插件。
- 在 VS Code 中打开仓库根目录，用 Markdown 预览查看笔记与相对链接。新增内容和检查命令见[维护指南](docs/maintenance.md)。

这些是持续更新的个人学习与研究记录。部分理解可能有偏差，示例和结论也可能尚未充分验证。欢迎通过 Issue 或 Pull Request 提供可核查的更正，提交前请阅读[贡献指南](CONTRIBUTING.md)。

## 作者与许可

[Lawson Dong](https://github.com/Lawson-Dong) · Undergraduate Student at UC San Diego

仓库的许可条款见 [LICENSE](LICENSE)。第三方图片、论文、教材和引用代码须分别核对来源与许可。
