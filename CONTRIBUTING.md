# 参与 AI-Stack-Handbook

[English contribution guide](docs/en/contributing.md)

优先提交可以单独核查的小改动。保留作者的推导过程和个人表达。发现技术争议时，先给出反例、来源或复现步骤。

## 报告问题

1. 在仓库的 Issues 中搜索相同主题。提供相对文件名、标题和必要的行号，说明实际理解与预期差异。
2. 失效链接请注明阅读环境和目标类型。涉及计算结果时，写明假设、参数、软件版本及最小复现步骤。
3. 请勿把凭证、个人身份、私有链接或未经许可的截图贴进公开 Issue。涉及隐私时先通过仓库已启用的私密渠道联系维护者。没有可用私密渠道时，只说明问题类别。

## 提交修改

- 从最新主分支创建工作分支。正文以简体中文为主，保留必要的英文术语。模板可选。
- 新笔记放入已有主题目录。按[知识结构](docs/knowledge-structure.md)维护人工分类，使用[维护指南](docs/maintenance.md)里的相对链接。
- 说明引用来源、授权和修改范围。只贡献有权提供的内容。请阅读 [LICENSE](LICENSE)，在合并前与维护者确认复用条款，避免引入授权冲突。
- 在根目录运行以下命令，检查中英文首页及所有拟提交的文件。报告仅留本机。

```powershell
python -B scripts/maintain.py
python -B -m unittest discover -s tests
python -B scripts/maintain.py --check --ci
git status --short
git diff --cached --name-only
```

在 Pull Request 中写清改动动机、受影响的笔记、验证结果和仍需核对的内容。说明是否改变数学假设、代码行为或实验结论。请勿附本机审查报告或完整终端日志。
