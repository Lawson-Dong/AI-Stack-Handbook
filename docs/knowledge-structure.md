# 知识结构与分类

[中文首页](../README.md) · [English guide](en/knowledge-structure.md) · [维护指南](maintenance.md)

## 两种入口

**原目录**回答文件放在哪里。工具以仓库根目录为起点，按原路径列出 Markdown、Notebook 和 Canvas。新笔记只需保存一次。未分类笔记自动出现在目录中，无须写 YAML。脚本、测试、配置、说明文档、模板、隐藏目录和 Git 排除项不进入公开目录。GitHub 对 Canvas 的展示能力有限，查看画布请使用 Obsidian。

**知识地图**回答从哪篇笔记入手。每个条目指向同一份原文。分类以人工阅读为准，脚本只验证路径和分类键。

| 分类键 | 主线 | 已有切入点 |
| --- | --- | --- |
| `algorithm` | AI Model & Algorithm | 正规方程、Dropout、迁移学习、集成学习 |
| `compute` | AI Infrastructure | 推理请求、显存、权重、训练与验证循环 |
| `data` | Data Infrastructure | 确定所需特征、在训练中加载批次 |

例如，训练循环里的 DataLoader 连接数据组织与计算过程。它可以同时归在 `data` 和 `compute`，文件继续放在《深度学习葵花宝典》子目录中。已有主题之外的方向，等有可读笔记再加入地图。

## 维护分类

编辑 [knowledge_map.json](../configs/knowledge_map.json)。`groups` 的键对应主题，`zh` 和 `en` 是双语显示名。新增分类时先加入这两个字段，再在 `notes` 中给文章关联该键。空分类不显示。建议将辅助分类放在三条主线之后，`practice` 保持最后。

`notes` 使用精确的仓库相对路径作为键，统一使用正斜线。值中填写双语标题和分类数组。例如，训练篇的映射为

```json
{
  "深度学习/深度学习葵花宝典/训练篇.md": {
    "zh": "用 DataLoader 组织训练与验证循环",
    "en": "Training and evaluation loops with DataLoader",
    "en_path": "docs/en/notes/training-loop.md",
    "groups": ["compute", "data", "practice"]
  }
}
```

新增实践项目时，先核对可公开的笔记、代码出处和附件权限。将可独立阅读的入口笔记映射到所属技术方向，并加上 `practice`。标题说明实际做过的练习，避免将实验想法写成已验证结果。不要把待公开的项目名和路径写进共享配置。

运行 `python -B scripts/generate_index.py`。地图遵循配置顺序，目录按原路径稳定排序。两个首页只有自动标记间的内容会更新。调整文件名时请同步映射和跨笔记引用，再做一次完整检查。

## 英文译文

中文原稿继续作为内容源。独立译文放在 `docs/en/notes/`，在映射中用 `en_path` 指向它。已用英文写作的原稿可直接复用。目录名的英文显示由 `folders_en` 控制。

译文顶部的 `source-sha256` 注释记录校对过的原稿版本。原稿变化后，再生成首页时会提示复核并让英文入口暂时指回原稿。可先照常写中文笔记。校对译文和代码后，再用[英文指南中的命令](en/knowledge-structure.md#checking-a-translation)计算并更新注释。
