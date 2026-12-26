# 日常维护

[返回首页](../README.md) · [English guide](en/maintenance.md) · [知识结构](knowledge-structure.md) · [贡献指南](../CONTRIBUTING.md)

## 从一篇笔记开始

在 Windows PowerShell 中切换到仓库根目录。路径含空格、中文或 `&` 时用 `Set-Location -LiteralPath '仓库完整路径'`。需要 Git 和 Python 3.10 或更新版本，工具只使用标准库。下面用 `python` 调用解释器，也可以用 `py -3`。本地与 CI 都从根目录运行。

1. 先决定公开范围。新建私人记录可使用已忽略的 `private/`，也可以先在 `.git/info/exclude` 里写精确的仓库相对路径，例如 `/某个目录/待审.md`。这个文件只留在当前 Git 工作区。使用 `git check-ignore -v -- '某个目录/待审.md'` 核对。已跟踪文件须单独复核。
2. 在 Obsidian 沿用已有目录，新建 UTF-8 Markdown。正文按自己的方式写。实验记录可以选用[实验模板](../templates/experiment.md)。无需更改插件、Frontmatter 或附件默认位置。
3. 同一篇笔记只维护一次。新笔记自动进入原目录，主题和项目入口按[映射说明](knowledge-structure.md)人工设置。共享映射只写可公开的名称。
4. 日常运行 `python -B scripts/maintain.py`。检查首页改动和提示，准备提交前运行与 CI 相同的两条命令。

```powershell
python -B -m unittest discover -s tests
python -B scripts/maintain.py --check --ci
```

## 图片、附件与跨笔记链接

把已获授权、已去除隐私信息的资源放在对应笔记旁的 `assets/`。路径从当前文件所在目录计算，使用正斜线和准确的大小写。空格写作 `%20`，文件名中的 `#`、`%`、括号分别写作 `%23`、`%25`、`%28` 和 `%29`。示例仅演示语法。

```markdown
![训练曲线](assets/训练%20曲线.png)
[补充材料](assets/说明.pdf)
[相邻笔记](../模型/训练.md)
[指定标题](../模型/训练.md#实验设计)
```

标题锚点要核对[平台的转换规则](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links)，尤其是标点、空格和同名标题。现有双链、尺寸参数、块引用、动态查询和嵌入保留原文。只有确定目标唯一、授权明确、显示语义一致时才手动转换。避免为修复图片而整体复制上级库。

## 检查范围与输出

默认扫描 Git 已跟踪文件和没有被忽略的新文件。仓库外引用只判断路径，不读取目标。`--all` 在本机纳入被忽略的笔记和数据，仍跳过 Git 元数据、编辑器目录、缓存、报告目录、符号链接和嵌套仓库。它不会把本机保留内容写进首页。`--report` 生成本地报告，确认 `local-reports/` 处于 Git 忽略状态后再使用。报告会替换同名的上一次检查结果。

| 目的 | 命令 |
| --- | --- |
| 查看将更新哪些首页，不写文件 | `python -B scripts/maintain.py --dry-run` |
| 只校验导航 | `python -B scripts/generate_index.py --check` |
| 刷新两个首页 | `python -B scripts/generate_index.py` |
| 检查内部链接和附件 | `python -B scripts/check_links.py` |
| 检查渲染差异 | `python -B scripts/check_compatibility.py` |
| 审查候选文件和本机可达 Git 历史中的凭证线索 | `python -B scripts/audit_publication.py --history` |
| 更新首页、生成两种范围的报告及本机目录 | `python -B scripts/maintain.py --all --report` |
| 包括被忽略文件的单独风险审查 | `python -B scripts/audit_publication.py --all --history --report` |

`local-reports/knowledge.md` 是本地可点击目录。`links`、`compatibility` 和 `audit` 的 JSON 文件提供位置、类别和处理建议。带 `-all` 后缀的报告含本机保留内容，行号 0 表示文件级提示。禁止上传或强制暂存报告。`--check`、`--dry-run` 和 `--ci` 不写报告，不能与 `--report` 同用。

退出码 0 表示未发现阻断项，1 表示发现错误或 `--check` 检测到索引过期，2 表示参数、配置、编码或读取失败。普通 Warning 和 Information 不影响退出码。全量检查会对仅在本地存在的失效引用返回 1，候选集单独判定。`--ci` 隐去引用原文，只给出统计和错误位置。

## 处理问题与首次发布

- 先定位文件和行号。检查拼写、大小写、URL 编码、同名文件和 `git check-ignore -v`。同名双链写全目录。缺少附件且权限不明时，保留原稿并暂缓发布相关文件。
- 阅读检查使用轻量解析器，复杂嵌套、跨行语法、自定义锚点和数学命令可能有误报或漏报。数学公式和 Mermaid 图应在两端预览。外部链接离线跳过。
- 风险工具查找凭证、个人信息、云端共享链接、路径、研究与商业线索、二进制材料和未引用附件。10 MiB 及以上文件只做文件级风险提示。未做图片识别、压缩包解包、授权判断或远程权限验证。历史模式只扫描本地可达提交的文本补丁新增行。浅克隆、删除的引用和二进制历史可能不完整。
- 报告通过仍需核对权利、截图、Notebook 输出和数据使用范围。真实凭证若已泄露应及时撤销并轮换，不要在公开日志复述内容。
- 重新克隆或迁移原库前，单独保存本机排除规则。不要仅复制笔记和 `.gitignore` 就发布。被忽略的文件也可能通过首页、手写链接或配置泄露名称。
- 首次发布前用 `git status --short --ignored` 和 `git ls-files -ci --exclude-standard` 检查范围。按具体文件路径选择性暂存，在本机逐项复核暂存内容、源文件和许可证，再决定是否提交与推送。切勿批量添加整个笔记库。若本地还有未暂存的新笔记，确认首页没有指向它们。
- GitHub Actions 在 push 和 pull request 上执行上述测试与只读检查。默认不上传报告、不提交、不推送。本地全量报告和历史模式不在 CI 中运行。
