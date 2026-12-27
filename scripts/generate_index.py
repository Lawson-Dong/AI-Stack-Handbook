"""Show the original Obsidian folder tree in both README files."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import hashlib
import html
import json
import re
from pathlib import PurePosixPath
from urllib.parse import quote

from handbook import Workspace, git, main, options, safe, write_report

START = "<!-- AUTO-GENERATED-INDEX:START -->"
END = "<!-- AUTO-GENERATED-INDEX:END -->"
MAP = "configs/knowledge_map.json"


def escape(text: str) -> str:
    return re.sub(r"([\\[\]*_`|])", r"\\\1", html.escape(text, quote=False))


def link(name: str, label: str, prefix: str = "") -> str:
    return f"[{escape(label)}]({prefix}{quote(name, safe='/')})"


def tree(notes: list[str], prefix: str = "", translations: dict | None = None,
         folders: dict | None = None) -> str:
    lines, previous = [], ()
    for name in sorted(notes, key=lambda s: PurePosixPath(s).parts):
        if safe(name) != name:
            raise ValueError("文件名需要人工核对")
        path = PurePosixPath(name)
        dirs = path.parts[:-1]
        for i, part in enumerate(dirs):
            if previous[:i+1] != dirs[:i+1]:
                folder = "/".join(dirs[:i+1])
                part = (folders or {}).get(folder, part)
                lines.append("  " * i + "- **" + escape(part) + "/**")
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
        label = item.get("en", PurePosixPath(source).stem)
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
    # Keep drafts in the local Obsidian index until selected for publication.
    tracked = set(git(ws.root, "ls-files", "-z"))
    notes = [name for name in ws.notes if name in tracked]
    if mapping["notes"].keys() - set(notes):
        print(f"{MAP} 中有英文映射指向未纳入 Git 的原稿，请核对路径。")
        return 1
    translated = english_links(ws, mapping["notes"])
    if any(path not in tracked for path, _ in translated.values()):
        print(f"{MAP} 中有译文未纳入 Git，请核对路径。")
        return 1
    blocks = {
        "README.md": "## 笔记目录\n\n" + tree(notes),
        "README.en.md": "## Notes by folder\n\n" + tree(
            notes, translations=translated, folders=mapping.get("folders_en")),
    }
    changes = {}
    for name, body in blocks.items():
        if name not in ws.files:
            raise ValueError("缺少 README")
        path = ws.root / name
        if path.stat().st_nlink != 1:
            raise ValueError("拒绝写入硬链接")
        data = path.read_bytes()
        result = replace_block(data, body)
        if result != data:
            changes[path] = result
    print(f"index 笔记={len(notes)} 待更新={len(changes)}")
    for path, result in changes.items():
        if check or dry_run:
            print(f"  {path.name} 索引差异，请运行 python scripts/generate_index.py")
        else:
            path.write_bytes(result)
            print(f"  {path.name} 已更新")
    return int(check and bool(changes))


def local_tree(ws: Workspace) -> None:
    body = (f"# 本机目录 · {len(ws.notes)} 个文件\n\n包括待审和空白笔记。仅供本机使用，请勿提交。\n\n"
            + tree(ws.notes, "../") + "\n")
    write_report(ws, "knowledge.md", body)


def run() -> int:
    args = options("按 Obsidian 原目录生成 README 导航", index=True)
    status = update(Workspace(), args.check or args.ci, args.dry_run)
    if args.report:
        local_tree(Workspace(full=args.all))
    return status


if __name__ == "__main__":
    main(run)
