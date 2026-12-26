"""Generate only the marked README blocks. Classification stays human-owned."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import hashlib
import html
import json
import re
from pathlib import PurePosixPath
from urllib.parse import quote

from handbook import Workspace, main, options, safe, write_report

START = "<!-- AUTO-GENERATED-INDEX:START -->"
END = "<!-- AUTO-GENERATED-INDEX:END -->"
MAP = "configs/knowledge_map.json"


def escape(text: str) -> str:
    return re.sub(r"([\\[\]*_`|])", r"\\\1", html.escape(text, quote=False))


def link(name: str, label: str, prefix: str = "") -> str:
    return f"[{escape(label)}]({prefix}{quote(name, safe='/')})"


def tree(ws: Workspace, prefix: str = "", translations: dict | None = None,
         folders: dict | None = None) -> str:
    lines, previous = [], ()
    for name in sorted(ws.notes, key=lambda s: PurePosixPath(s).parts):
        if safe(name) != name:
            raise ValueError("文件名需要人工核对")
        path = PurePosixPath(name)
        dirs = path.parts[:-1]
        for i, part in enumerate(dirs):
            if previous[:i+1] != dirs[:i+1]:
                folder = "/".join(dirs[:i+1])
                part = (folders or {}).get(folder, part)
                lines.append("  " * i + "- **" + escape(part) + "**")
        label = path.stem if path.suffix.lower() == ".md" else path.name
        target, label = (translations or {}).get(name, (name, label))
        lines.append("  " * len(dirs) + "- " + link(target, label, prefix))
        previous = dirs
    return "\n".join(lines)


def english_links(ws: Workspace, entries: dict) -> dict[str, tuple[str, str]]:
    """Use a translation only for the source revision it was reviewed against."""
    translated = {}
    for source, item in entries.items():
        target = item.get("en_path", source)
        label = item["en"]
        if target != source:
            if not target.startswith("docs/en/notes/") or target not in ws.files:
                raise ValueError("英文译文路径无效")
            data = ws.read(source).replace("\r\n", "\n").encode("utf-8")
            marker = f"<!-- source-sha256: {hashlib.sha256(data).hexdigest()} -->"
            if marker not in ws.read(target).splitlines():
                print(f"Translation needs review: {safe(target)}")
                target, label = source, label + " (Chinese, translation under review)"
        translated[source] = target, label
    return translated


def render(ws: Workspace, lang: str, mapping: dict) -> str:
    zh = lang == "zh"
    lines = ["## 知识地图" if zh else "## Knowledge map", ""]
    groups = mapping["groups"]
    entries = mapping["notes"]
    translated = {} if zh else english_links(ws, entries)
    for key, group in groups.items():
        links = [link(*translated.get(name, (name, item[lang])))
                 for name, item in entries.items() if key in item["groups"]]
        if not links:
            continue
        if key == "practice":
            lines.extend(["", "## 实践索引" if zh else "## Hands-on work", ""])
            lines.extend("- " + item for item in links)
        else:
            lines.append(f"- **{escape(group[lang])}** · " + " · ".join(links))
    label = (f"按原目录浏览 {len(ws.notes)} 篇笔记" if zh
             else f"Browse {len(ws.notes)} notes by folder")
    directory = tree(ws, translations=translated, folders=None if zh else mapping.get("folders_en"))
    lines.extend(["", "<details>", f"<summary>{label}</summary>", "", directory, "", "</details>"])
    return "\n".join(lines)


def replace_block(data: bytes, body: str) -> bytes:
    text = data.decode("utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("缺少标记或重复标记")
    before, rest = text.split(START)
    if END not in rest:
        raise ValueError("标记顺序错误")
    old, after = rest.split(END)
    newline = "\r\n" if old.startswith("\r\n") else "\n"
    if not old.startswith(newline) or not old.endswith("\n") or (before and not before.endswith("\n")):
        raise ValueError("标记需要独占一行")
    if after and not after.startswith(("\r\n", "\n")):
        raise ValueError("结束标记需要独占一行")
    return (before + START + newline * 2 + body.replace("\n", newline)
            + newline * 2 + END + after).encode("utf-8")


def update(ws: Workspace, check: bool, dry_run: bool) -> int:
    if ws.full:
        raise ValueError("禁止将本地保留内容写入首页")
    mapping = json.loads(ws.read(MAP))
    for number, (name, item) in enumerate(mapping["notes"].items(), 1):
        if name not in ws.notes or set(item["groups"]) - mapping["groups"].keys():
            print(f"{MAP} 第 {number} 个映射的文件不在候选范围，或分类键不存在。")
            return 1
    changes = {}
    for name, lang in (("README.md", "zh"), ("README.en.md", "en")):
        if name not in ws.files:
            raise ValueError("缺少 README")
        path = ws.root / name
        if path.stat().st_nlink != 1:
            raise ValueError("拒绝写入硬链接")
        data = path.read_bytes()
        result = replace_block(data, render(ws, lang, mapping))
        if result != data:
            changes[path] = result
    print(f"index 笔记={len(ws.notes)} 待更新={len(changes)}")
    for path, result in changes.items():
        if check or dry_run:
            print(f"  {path.name} 索引差异，请运行 python scripts/generate_index.py")
        else:
            path.write_bytes(result)
            print(f"  {path.name} 已更新")
    return int(check and bool(changes))


def local_tree(ws: Workspace) -> None:
    body = (f"# 本机目录 · {len(ws.notes)} 个文件\n\n包括待审和空白笔记。仅供本机使用，请勿提交。\n\n"
            + tree(ws, "../") + "\n")
    write_report(ws, "knowledge.md", body)


def run() -> int:
    args = options("README 目录与知识地图", index=True)
    status = update(Workspace(), args.check or args.ci, args.dry_run)
    if args.report:
        local_tree(Workspace(full=args.all))
    return status


if __name__ == "__main__":
    main(run)
