# AI-Stack-Handbook

**人工智能技术栈与实践宝典** · 简体中文 | [Read the handbook in English](README.en.md)

这里记录我在真实项目和算法研究中遇到的问题，以及我如何用推导、代码和实验去理解它们。笔记主要用简体中文撰写，保留了常用的英文术语和代码示例。

目录沿用 Obsidian 原有结构。目前的笔记都属于算法侧，AI Infra 和 Data Infra 暂无独立笔记。

原目录中的强化学习笔记是空白占位。ManiSkill3 只收录通用内容，TailNet 仅保留说明。未公开的配图和个人资料留在本地。

<!-- AUTO-GENERATED-INDEX:START -->

## 笔记目录

- **AI Infra/**
  - [AI Infra notes](AI%20Infra/AI%20Infra%20notes.md)
- **Linux/**
  - [Introduction](Linux/Introduction.md)
  - [Linux Learning Note](Linux/Linux%20Learning%20Note.md)
  - [Manage My First AI Experiment](Linux/Manage%20My%20First%20AI%20Experiment.md)
  - [Setup Environment](Linux/Setup%20Environment.md)
  - [Training Deep Neural Networks](Linux/Training%20Deep%20Neural%20Networks.md)
- [Urban Elements ReID Challenge 2027](Urban%20Elements%20ReID%20Challenge%202027.md)
- **具身智能/**
  - [ManiSkill3](%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/ManiSkill3.md)
  - [VLA模型](%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/VLA%E6%A8%A1%E5%9E%8B.md)
  - [仿真数据篇](%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/%E4%BB%BF%E7%9C%9F%E6%95%B0%E6%8D%AE%E7%AF%87.md)
  - [控制工程知识](%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/%E6%8E%A7%E5%88%B6%E5%B7%A5%E7%A8%8B%E7%9F%A5%E8%AF%86.md)
- **强化学习/**
  - [强化学习葵花宝典](%E5%BC%BA%E5%8C%96%E5%AD%A6%E4%B9%A0/%E5%BC%BA%E5%8C%96%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8.md)
- **机器学习/**
  - [机器学习葵花宝典](%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8.md)
- **深度学习/**
  - [TailNet](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/TailNet.md)
  - [nano-GPT](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/nano-GPT.md)
  - **深度学习葵花宝典/**
    - [不同的layer](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E4%B8%8D%E5%90%8C%E7%9A%84layer.md)
    - [优化目标和损失函数](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E4%BC%98%E5%8C%96%E7%9B%AE%E6%A0%87%E5%92%8C%E6%8D%9F%E5%A4%B1%E5%87%BD%E6%95%B0.md)
    - [多任务学习篇 (Multi-task Learning)](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E5%A4%9A%E4%BB%BB%E5%8A%A1%E5%AD%A6%E4%B9%A0%E7%AF%87%20%28Multi-task%20Learning%29.md)
    - [数据准备与数据处理篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E6%95%B0%E6%8D%AE%E5%87%86%E5%A4%87%E4%B8%8E%E6%95%B0%E6%8D%AE%E5%A4%84%E7%90%86%E7%AF%87.md)
    - [架构（Architecture)篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E6%9E%B6%E6%9E%84%EF%BC%88Architecture%29%E7%AF%87.md)
    - [特征工程篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%89%B9%E5%BE%81%E5%B7%A5%E7%A8%8B%E7%AF%87.md)
    - [研究和实验篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%A0%94%E7%A9%B6%E5%92%8C%E5%AE%9E%E9%AA%8C%E7%AF%87.md)
    - [算法侧AI Infra篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%AE%97%E6%B3%95%E4%BE%A7AI%20Infra%E7%AF%87.md)
    - [表征学习篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%A1%A8%E5%BE%81%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
    - [训练篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%AE%AD%E7%BB%83%E7%AF%87.md)
    - [迁移学习篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%BF%81%E7%A7%BB%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
    - [集成学习篇](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E9%9B%86%E6%88%90%E5%AD%A6%E4%B9%A0%E7%AF%87.md)
  - [深度学习葵花宝典](%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8.md)

<!-- AUTO-GENERATED-INDEX:END -->

## 学习方法

从一个可以动手验证的问题开始（Learning by Doing），把理论写成实现（Theory into Practice），用实验检验判断（Experiment-driven Learning）。工程中出现的限制会引出新的研究问题（Research through Engineering），复盘时再修正笔记（Continuous Improvement）。

**Theory → Implementation → Experiment → Engineering → Reflection → Knowledge**

## 阅读与参与

- 在 GitHub 上按上方目录查找笔记。索引规则见[知识结构](docs/knowledge-structure.md)。
- 在本地用 Obsidian 将仓库副本作为库打开，从 `README.md` 开始。阅读导航无需社区插件。
- 在 VS Code 中打开仓库根目录，用 Markdown 预览查看笔记与相对链接。新增内容和检查命令见[维护指南](docs/maintenance.md)。

这些是持续更新的个人学习与研究记录。部分理解可能有偏差，示例和结论也可能尚未充分验证。欢迎通过 Issue 或 Pull Request 提供可核查的更正，提交前请阅读[贡献指南](CONTRIBUTING.md)。

## 作者与许可

[Lawson Dong](https://github.com/Lawson-Dong) · Undergraduate Student at UC San Diego

仓库的许可条款见 [LICENSE](LICENSE)。第三方图片、论文、教材和引用代码须分别核对来源与许可。
