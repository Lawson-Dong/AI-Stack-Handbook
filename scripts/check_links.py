"""Offline link validation against exact on-disk spelling, including on Windows."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

from handbook import Issue, LOCAL, Workspace, main, standalone
from markdown_scan import Page, Ref, parse, title_text

EXTERNAL = re.compile(r"^(?:https?://|//|mailto:|tel:|ftp:|data:)", re.I)


def pages(ws: Workspace) -> dict[str, Page]:
    return {name: parse(name, ws.read(name)) for name in ws.markdown}


def resolve(ws: Workspace, docs: dict[str, Page], src: str, ref: Ref) -> tuple[str, Issue | None]:
    def problem(kind: str, advice: str, level: str = "Error", matched: str = "") -> tuple[str, Issue]:
        return matched, Issue(src, ref.line, level, kind, advice, ref.raw)

    raw = ref.target
    if EXTERNAL.match(raw):
        return "", None
    path, _, anchor = raw.partition("#")
    path = unquote(path.split("?", 1)[0])
    anchor = unquote(anchor)
    if LOCAL.match(path):
        return "", Issue(src, ref.line, "Error", "absolute", "本地或绝对路径无法随仓库迁移，请改用相对路径。", "[本地路径已隐藏]")
    if re.match(r"^[a-z][\w+.-]*:", path, re.I):
        return problem("protocol", "仅特定程序可能支持此协议，请确认兼容性。", "Warning")
    if not raw:
        return problem("empty", "链接没有目标，补充文件或标题。")
    dest = src
    if path:
        portable = path.replace("\\", "/")
        rel = posixpath.normpath(posixpath.join(posixpath.dirname(src), portable))
        if rel == ".." or rel.startswith("../"):
            return problem("outside", "目标在仓库之外，请确认授权后提供仓库内资源。")
        if ref.wiki and not portable.startswith(("./", "../")):
            suffix = posixpath.normpath(portable).casefold()
            options = {suffix, suffix + ".md"}
            matches = [x for x in ws.files if any(x.casefold() == s or
                       x.casefold().endswith("/" + s) for s in options)]
            if len(matches) > 1:
                return problem("ambiguous", "同名目标不唯一，请在双链中补全目录。")
            if not matches:
                return problem("missing-embed" if ref.embed else "missing-wiki",
                               "工作区中没有该目标，核对名称、外部附件位置和授权。")
            dest = matches[0]
            if not any(dest == p or dest.endswith("/" + p)
                       for p in (posixpath.normpath(portable), posixpath.normpath(portable) + ".md")):
                return problem("case", "按实际文件名修正字母大小写。", matched=dest)
        else:
            dest = rel
            if ref.wiki and dest not in ws.files and dest + ".md" in ws.files:
                dest += ".md"
            if dest not in ws.files and (ref.embed or dest not in ws.dirs):
                if any(x.casefold() == dest.casefold() for x in ws.files | ws.dirs):
                    return problem("case", "路径大小写不一致，按实际拼写修正。")
                return problem("missing-image" if ref.embed else "missing", "目标不存在或未纳入范围，请核对路径和 Git 排除规则。")
        if "\\" in path:
            return problem("separator", "改用正斜线以支持 Linux 和 GitHub。", "Warning", dest)
        if not ref.wiki and " " in raw and "](" + "<" not in ref.raw:
            return problem("spaces", "路径内的空格应编码为 %20。", "Warning", dest)
    if anchor and dest in docs:
        page = docs[dest]
        if ref.wiki and anchor.startswith("^"):
            if anchor not in page.blocks:
                return problem("missing-block", "未找到对应块标识，请核对目标段落。", matched=dest)
        elif ref.wiki:
            count = page.headings.count(title_text(anchor))
            if count > 1:
                return problem("ambiguous-heading", "多处同名标题，需手工确认目标。", "Warning", dest)
            if not count and anchor not in page.anchors:
                return problem("anchor", "核对目标标题原文和层次。", matched=dest)
        elif anchor not in page.anchors:
            return problem("anchor", "未匹配 GitHub 标题锚点，请核对小写、标点及重复后缀。", matched=dest)
    return dest, None


def inspect_links(ws: Workspace, docs: dict[str, Page]) -> tuple[list[Issue], set[str]]:
    issues, used = [], set()
    for name, page in docs.items():
        for ref in page.refs:
            dest, issue = resolve(ws, docs, name, ref)
            if dest:
                used.add(dest)
            if issue:
                issues.append(issue)
    return issues, used


def check(ws: Workspace) -> list[Issue]:
    return inspect_links(ws, pages(ws))[0]


if __name__ == "__main__":
    main(lambda: standalone("links", check))
