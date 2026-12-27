# 笔记目录

[中文首页](../README.md) · [English guide](en/knowledge-structure.md) · [维护指南](maintenance.md)

直接在 Obsidian 原目录里写笔记。文件夹决定层级，文件名就是中文目录中的标题。每篇笔记只出现一次，无需填写分类、标签或 YAML。

- **本机目录**包含本地草稿和待审笔记。运行 `python -B scripts/generate_index.py --all --report`，在 `local-reports/knowledge.md` 中查看。该目录仅供本机使用。
- **GitHub 首页**沿用相同层级，只列入已由 Git 跟踪的笔记。新笔记确认可以公开并按文件暂存后，运行 `python -B scripts/maintain.py` 更新中英文目录。

## 英文译文

[knowledge_map.json](../configs/knowledge_map.json) 只维护英文显示名和译文路径。没有译文的笔记直接链接原稿。仅在需要英文标题或译文时，才需在 `notes` 中增加原稿相对路径和对应的 `en`、`en_path`。英文文件夹名可在 `folders_en` 中设置。

译文顶部的 `source-sha256` 记录校对过的原稿版本。原稿变更后，英文入口暂时指回原稿。校对完成后，按[英文指南](en/knowledge-structure.md#checking-a-translation)更新校验值。
