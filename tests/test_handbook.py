"""All filesystem fixtures live in independent temporary repositories."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import audit_publication as audit
import check_compatibility as compat
import check_links as links
import generate_index as index
from handbook import Workspace, report, write_report
from markdown_scan import parse


class Repo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q", "-b", "main")
        self.write(".gitignore", ".obsidian/\nprivate/\nlocal-reports/\n.env\n__pycache__/\n")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def write(self, name, data=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode("utf-8"))
        return path

    def problems(self, source):
        self.write("文档/开始.md", source)
        return links.check(Workspace(self.root))

    def kinds(self, source):
        return [i.kind for i in self.problems(source)]


class LinkTests(Repo):
    def test_unicode_paths_percent_and_case(self):
        self.write("中文/二 级/三层/例子 #1 (A)&%.md", "# 学习 Plans!")
        href = "../中文/二%20级/三层/例子%20%231%20%28A%29%26%25.md#学习-plans"
        self.assertEqual(self.kinds(f"[读]({href})"), [])
        self.assertEqual(self.kinds(f"[读]({href.replace('A','a')})"), ["case"])

    def test_wiki_alias_heading_and_blocks(self):
        self.write("课程/算法.md", "# 训练 步骤\n正文 ^step-2\n")
        self.assertFalse(self.problems("[[算法]] [[算法|别名]] [[算法#训练 步骤|训练]] ![[算法#^step-2]]"))
        self.assertEqual(self.kinds("[[算法#另一个]] [[算法#^bad]]"), ["anchor", "missing-block"])

    def test_ambiguous_and_qualified(self):
        self.write("A/同名.md")
        self.write("B/同名.md")
        self.assertEqual(self.kinds("[[同名]] [[A/同名|A]] [[B/同名.md]]"), ["ambiguous"])

    def test_embeds_and_attachment(self):
        self.write("img/A 1.png")
        self.write("文档/file.pdf")
        self.assertFalse(self.problems("![[A 1.png|500]] ![[file.pdf]] ![示意](../img/A%201.png)"))
        self.assertEqual(self.kinds("![[x.png]] ![x](missing.png) [a](no.pdf)"),
                         ["missing-embed", "missing-image", "missing"])

    def test_case_wiki_and_anchors(self):
        self.write("文档/Ref.md", "# Test with `PyTorch`\n# Test with `PyTorch`\n")
        self.assertEqual(self.kinds("[[ref]] [a](Ref.md#test-with-pytorch-1) [b](Ref.md#bad)"),
                         ["case", "anchor"])

    def test_local_and_outside_vs_external(self):
        issues = self.problems("[w](C:/example/a.md)\n[u](/home/example/a.png)\n"
                               "[p](..%2F..%2Fsecret.md)\n[web](https://example.org/#top)\n"
                               "[mail](mailto:person@example.org) [cloud](file:///temp/test.md)")
        self.assertEqual([(i.line, i.kind) for i in issues],
                         [(1, "absolute"), (2, "absolute"), (3, "outside"), (5, "absolute")])
        self.assertNotIn("example", str([i.record() for i in issues]))

    def test_inline_and_fenced_code_not_scanned(self):
        text = ("`[[example]]` ``x ` [link](absent.md)``\n````md\n```\n![[bad.png]]\n````\n"
                "~~~py\n[[bad]]\n~~~\n    [x](bad)\n<!-- [[missing]] -->\n"
                "> ```\n> [missing](missing)\n> ```\n$[[tensor]]$\n")
        self.assertFalse(self.problems(text))
        self.assertEqual(self.kinds(text + "[[真实缺失]]"), ["missing-wiki"])

    def test_balanced_parentheses_and_definitions(self):
        self.write("文档/a(b).md", "标题\n====")
        self.write("文档/a.png")
        self.assertFalse(self.problems('[a](a(b).md#标题 "hint")\n[pic]: a.png\n<img src="a.png">'))
        self.assertEqual(self.kinds("[pic]: ghost.png"), ["missing"])

    def test_ignored_and_missing(self):
        self.write(".obsidian/state.md", "[[missing]]")
        self.write("private/skip.md", "[[missing]]")
        self.assertEqual(self.kinds("[x](../private/skip.md)"), ["missing"])
        self.assertEqual(Workspace(self.root).notes, ["文档/开始.md"])

    def test_mixed_syntax(self):
        body = ("---\ntitle: t\n---\n# 开始\n### 跳级\n> [!info] 提示\n"
                "```dataview\nLIST\n```\n```mermaid\ngraph TD\n```\n"
                "|a|b|\n|---|---|\n|a|\n"
                "[[a]] ![[pic.png|25]] ![[file]] [[a#^block]]\n"
                "文字 $x$ 与 $$y$$\n$$\nx")
        page = parse("a.md", body)
        checks = compat.inspect_compatibility({"a.md": page})
        self.assertEqual(page.math, 2)
        self.assertTrue({"frontmatter", "heading-level", "callout", "plugin", "mermaid",
                         "table-row", "wikilink", "image-embed", "transclusion",
                         "block-reference", "display-math"} <= {x.kind for x in checks})
        self.assertFalse(any(x.level == "Error" for x in checks))
        self.assertEqual(parse("a.md", "```py\nimport os").issues[0].level, "Error")

    def test_nested_external_link(self):
        self.write("bad.md", "[text]([title](https://example.org))")
        ws = Workspace(self.root)
        self.assertFalse(links.check(ws))
        self.assertEqual(compat.check(ws)[0].kind, "nested-link")


class IndexTests(Repo):
    def setUp(self):
        super().setUp()
        self.note = "例子/二 层/计算 (v2) #5%+[样例].md"
        self.write(self.note, "# 标题")
        self.write("未分类.md", "example")
        self.write("private/保留.md")
        self.write("templates/模板.md")
        self.write("docs/help.md")
        self.write(".obsidian/app.json")
        self.git("add", "--", self.note, "未分类.md")
        self.mapping = {"notes": {self.note: {"en": "Sample"}}}
        self.config = self.write(index.MAP, json.dumps(self.mapping, ensure_ascii=False))
        for name in ("README.md", "README.en.md"):
            self.write(name, f"\ufeff# 手写开头\r\n{index.START}\r\n旧内容\r\n{index.END}\r\n手写尾部")

    def update(self, check=False, dry=False):
        with redirect_stdout(io.StringIO()):
            return index.update(Workspace(self.root), check, dry)

    def snapshot(self):
        return {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*")
                if p.is_file() and ".git" not in p.relative_to(self.root).parts}

    def test_generation_and_idempotence(self):
        self.assertEqual(self.update(), 0)
        before = self.snapshot()
        zh = (self.root / "README.md").read_bytes().decode("utf8")
        self.assertTrue(zh.startswith("\ufeff# 手写开头\r\n"))
        self.assertTrue(zh.endswith("\r\n手写尾部"))
        self.assertNotIn("\n", zh.replace("\r\n", ""))
        self.assertIn("未分类", zh)
        self.assertEqual(zh.count("%20%28v2%29%20%235%25%2B%5B"), 1)
        self.assertIn("[Sample]", (self.root / "README.en.md").read_text(encoding="utf8"))
        self.assertNotIn("保留", zh)
        self.assertNotIn("模板", zh)
        self.assertFalse(links.check(Workspace(self.root)))
        self.assertEqual(self.update(), 0)
        self.assertEqual(self.update(check=True), 0)
        self.assertEqual(before, self.snapshot())
        self.write("例子/新文.md")
        self.assertEqual(self.update(check=True), 0)
        self.assertIn("新文", index.tree(Workspace(self.root, full=True).notes))
        self.git("add", "--", "例子/新文.md")
        self.assertEqual(self.update(check=True), 1)
        self.update()
        self.assertIn("新文", (self.root / "README.md").read_text(encoding="utf8"))
        self.assertEqual(before[self.config], self.snapshot()[self.config])

    def test_original_folders_are_the_only_navigation(self):
        for name in ("AI Infra/推理.md", "深度学习/专题/算法侧AI Infra篇.md", "具身智能/仿真.md"):
            self.write(name, "# 示例")
            self.git("add", "--", name)
        self.assertEqual(self.update(), 0)
        for file in ("README.md", "README.en.md"):
            body = (self.root / file).read_text(encoding="utf8")
            self.assertIn("- **AI Infra/**\n  - [推理]", body)
            self.assertIn("- **深度学习/**\n  - **专题/**\n    - [算法侧AI Infra篇]", body)
            self.assertEqual(body.count("[算法侧AI Infra篇]"), 1)
            self.assertIn("- **具身智能/**\n  - [仿真]", body)
            self.assertNotIn("### ", body)
            self.assertNotIn("<details>", body)

    def test_marker_protection_validates_both_first(self):
        self.write("README.en.md", "untouched")
        before = self.snapshot()
        with self.assertRaises(ValueError):
            self.update()
        self.assertEqual(before, self.snapshot())
        with self.assertRaises(ValueError):
            index.replace_block((index.START * 2 + index.END).encode(), "x")

    def test_missing_mapping_cannot_leak_into_homepage(self):
        self.mapping["notes"]["private/保留.md"] = self.mapping["notes"][self.note]
        self.write(index.MAP, json.dumps(self.mapping))
        before = self.snapshot()
        self.assertEqual(self.update(), 1)
        self.assertEqual(before, self.snapshot())

    def test_translation_is_selected_only_for_the_reviewed_revision(self):
        target = "docs/en/notes/sample.md"
        digest = hashlib.sha256("# 标题".encode()).hexdigest()
        self.write(target, f"# Sample\n\n<!-- source-sha256: {digest} -->\n")
        self.mapping["notes"][self.note]["en_path"] = target
        self.write(index.MAP, json.dumps(self.mapping))
        self.assertEqual(self.update(check=True), 1)
        self.git("add", "--", target)
        self.assertEqual(self.update(), 0)
        english = self.root / "README.en.md"
        self.assertEqual(english.read_text(encoding="utf8").count(f"]({target})"), 1)
        self.assertNotIn(target, (self.root / "README.md").read_text(encoding="utf8"))
        self.write(self.note, "# 标题\n新增内容")
        self.assertEqual(self.update(check=True), 1)
        self.assertEqual(self.update(), 0)
        self.assertNotIn(target, english.read_text(encoding="utf8"))
        self.assertIn("translation under review", english.read_text(encoding="utf8"))

    def test_missing_translation_does_not_replace_either_readme(self):
        self.mapping["notes"][self.note]["en_path"] = "docs/en/notes/no-file.md"
        self.write(index.MAP, json.dumps(self.mapping))
        before = self.snapshot()
        with self.assertRaises(ValueError):
            self.update()
        self.assertEqual(before, self.snapshot())

    def test_cli_read_only(self):
        shutil.copytree(SCRIPTS, self.root / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        before = self.snapshot()
        for name in ("generate_index", "maintain"):
            for mode in ("--check", "--dry-run"):
                result = subprocess.run([sys.executable, "-B", f"scripts/{name}.py", mode],
                                        capture_output=True, cwd=self.root,
                                        env={**os.environ, "PYTHONUTF8": "1"})
                self.assertEqual(result.returncode, 1 if mode == "--check" else 0)
                self.assertEqual(before, self.snapshot())

    def test_local_only_index_is_never_published(self):
        ws = Workspace(self.root, full=True)
        index.local_tree(ws)
        self.assertIn("保留", (self.root / "local-reports/knowledge.md").read_text(encoding="utf8"))
        with self.assertRaises(ValueError):
            index.update(ws, False, False)
        self.assertNotIn("local-reports/knowledge.md", Workspace(self.root).files)


class AuditTests(Repo):
    def test_detection_without_secret_in_output(self):
        fake = "sk-" + "e" * 24
        self.write("a.md", "api_key" + " = " + fake + "\n[link](file:///private/info)\n")
        self.write("lab.ipynb", json.dumps({"cells": [{"outputs": [{"text": fake}]}]}))
        ws = Workspace(self.root)
        issues = audit.check(ws)
        self.assertTrue({"credential", "notebook-output", "dependency"} <= {i.kind for i in issues})
        report(ws, "audit", issues)
        data = (self.root / "local-reports/audit.json").read_text(encoding="utf8")
        self.assertNotIn(fake, data)
        self.assertNotIn("file://", data)
        self.assertNotIn(fake, str([i.record() for i in links.check(ws)]))

    def test_ignored_config_and_unreferenced_assets(self):
        self.write("file.png")
        self.write("used.png")
        self.write("read.md", "![[used.png]]")
        self.write(".env", "empty")
        ws = Workspace(self.root, full=True)
        risks = audit.check(ws)
        self.assertEqual([i.path for i in risks if i.kind == "unused"], ["file.png"])
        self.assertIn("sensitive-config", {i.kind for i in risks})
        self.assertFalse(audit.history(ws))

    def test_tracked_then_ignored_is_flagged(self):
        self.write("tracked.md", "fixture")
        self.git("add", "--", "tracked.md")
        self.write(".gitignore", "tracked.md\n")
        ws = Workspace(self.root)
        self.assertNotIn("tracked.md", ws.notes)
        risks = audit.check(ws)
        self.assertIn("tracked-ignored", {i.kind for i in risks})

    def test_reports_require_an_ignored_destination(self):
        ws = Workspace(self.root)
        with self.assertRaises(ValueError):
            write_report(ws, "../leak.md", "fixture")
        self.write(".gitignore", "")
        with self.assertRaises((ValueError, subprocess.CalledProcessError)):
            write_report(ws, "audit.json", "fixture")
        self.assertFalse((self.root / "local-reports").exists())

    def test_credential_in_config_and_notebook_output(self):
        fake = "ghp_" + "z" * 30
        self.write(".env", "SAMPLE=" + fake)
        self.write("test.ipynb", json.dumps({"cells": [{"outputs": [{"text": fake}]}]}))
        issues = audit.check(Workspace(self.root, full=True))
        self.assertEqual({x.path for x in issues if x.kind == "credential"}, {".env", "test.ipynb"})
        self.assertNotIn(fake, str([i.record() for i in issues]))


if __name__ == "__main__":
    unittest.main()
