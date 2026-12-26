"""Conservative Markdown reader for checks. Never rewrites source text."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from html import unescape

from handbook import Issue

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ATX = re.compile(r"^ {0,3}(#{1,6})(?:\s+|$)(.*)$")
INLINE = re.compile(r"(?<![\\`])(`+)(?!`)(.+?)(?<!`)\1(?!`)")
WIKI = re.compile(r"(?<!\\)(!?)\[\[([^\]\n]+?)\]\]")
LINK = re.compile(r"(?<!\\)(!?)\[(?:\\.|[^\[\]\\]|\[[^\]]*\])*\]\(")
DEFINITION = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))")
HTML_LINK = re.compile(r"""<(img|a|source|video|audio)\b[^>]*?\b(?:src|href)=["']([^"']+)["']""", re.I)
DOLLARS = re.compile(r"(?<!\\)\${1,2}")


@dataclass(frozen=True)
class Ref:
    line: int
    raw: str
    target: str
    wiki: bool = False
    embed: bool = False


@dataclass
class Page:
    refs: list[Ref] = field(default_factory=list)
    headings: list[str] = field(default_factory=list)
    anchors: set[str] = field(default_factory=set)
    blocks: set[str] = field(default_factory=set)
    issues: list[Issue] = field(default_factory=list)
    math: int = 0
    tables: int = 0
    fences: int = 0


def title_text(label: str) -> str:
    label = re.sub(r"!?\[([^\]]+)\]\([^)]+\)", r"\1", label)
    label = re.sub(r"<[^>]+>|[`*~]", "", label)
    return unescape(re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"\1", label).strip())


def slug(label: str) -> str:
    return re.sub(r"[^\w -]", "", title_text(label).lower()).replace(" ", "-")


def refs_in(line: str, number: int) -> list[Ref]:
    """Read link destinations with balanced parentheses, escapes and optional titles."""
    refs = []
    for m in WIKI.finditer(line):
        dest = m[2].split("|", 1)[0].rstrip("\\").strip()
        refs.append(Ref(number, m[0], dest, True, bool(m[1])))
    match = DEFINITION.match(line)
    if match:
        refs.append(Ref(number, match[0], match[1] or match[2]))
    for m in HTML_LINK.finditer(line):
        refs.append(Ref(number, m[0], unescape(m[2]), embed=m[1].lower() != "a"))
    for m in LINK.finditer(line):
        depth = 1
        escaped = False
        for pos in range(m.end(), len(line)):
            c = line[pos]
            if escaped:
                escaped = False
                continue
            if c == "\\":
                escaped = True
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if not depth:
                    dest = line[m.end():pos].strip()
                    dest = re.sub(r"""\s+(?:"[^"]*"|'[^']*'|\([^()]*\))$""", "", dest)
                    if dest.startswith("<") and dest.endswith(">"):
                        dest = dest[1:-1]
                    dest = re.sub(r"\\([()#\[\] ])", r"\1", dest)
                    refs.append(Ref(number, line[m.start():pos+1], dest, embed=bool(m[1])))
                    break
    return refs


def cells(line: str) -> list[str]:
    return re.split(r"(?<!\\)\|", line.strip().strip("|"))


def parse(path: str, source: str) -> Page:
    page = Page()
    fence = None
    yaml = 0
    comment = False
    display = 0
    last_level = 0
    table_cols = 0
    previous = ""
    lines = source.splitlines()

    def note(n: int, kind: str, advice: str, level: str = "Warning") -> None:
        page.issues.append(Issue(path, n, level, kind, advice))

    for n, raw in enumerate(lines, 1):
        if n == 1 and raw.strip() == "---":
            yaml = n
            note(n, "frontmatter", "元数据在两端的呈现不同，核对字段及隐私。", "Information")
            continue
        if yaml:
            if raw.strip() in {"---", "..."}:
                yaml = 0
            continue
        line = re.sub(r"^(?: {0,3}> ?)+", "", raw)
        if fence:
            marker, start = fence
            if re.fullmatch(r" {0,3}" + marker[0] + "{" + str(len(marker)) + r",}\s*", line):
                fence = None
            continue
        if comment:
            if "-->" not in line:
                continue
            line = line.split("-->", 1)[1]
            comment = False
        if m := FENCE.match(line):
            fence = (m[1], n)
            page.fences += 1
            lang = m[2].strip().lower().split(" ", 1)[0]
            if lang == "mermaid":
                note(n, "mermaid", "图表依赖渲染器版本，请预览节点和标签。", "Information")
            if lang in {"dataview", "dataviewjs", "tasks", "query", "tracker", "ad-note", "button"}:
                note(n, "plugin", "GitHub 只展示代码，保留插件查询并补充阅读上下文。")
            previous = ""
            continue
        if line.startswith(("    ", "\t")) and not line.lstrip().startswith(("- ", "* ", "+ ")):
            previous = ""
            continue
        if re.search(r"`(?:=|\$=).+?`", line):
            note(n, "plugin", "Dataview 行内计算依赖插件，GitHub 不执行。")
        visible = INLINE.sub(lambda m: " " * len(m[0]), line)
        visible = re.sub(r"<!--.*?-->", "", visible)
        if "<!--" in visible:
            visible = visible.split("<!--", 1)[0]
            comment = True
        if re.search(r"%%|<%|%>|(?:^|\s)dv\.", visible):
            note(n, "plugin", "注释或模板可能直接显示，请检查插件依赖和可见信息。")
        if re.match(r"^\s*>\s*\[!\w+\]", raw, re.I):
            note(n, "callout", "折叠和样式可能变化，请核对 GitHub 提示块。", "Information")

        # Hide math from link detection without changing the source or rendering it.
        parts, offset, inline = [], 0, False
        for token in DOLLARS.finditer(visible):
            if not display and not inline:
                parts.append(visible[offset:token.start()])
            if token[0] == "$$" and not inline:
                if display:
                    page.math += 1
                    display = 0
                else:
                    display = n
            elif not display:
                if inline:
                    page.math += 1
                inline = not inline
            offset = token.end()
        if not display:
            parts.append(visible[offset:])
        if inline:
            note(n, "inline-math", "单个美元符号可能是正文或未闭合公式，请检查定界符。")
        if re.search(r"\\(?:begin\{(?:align\*?|equation\*?)\}|require\{|newcommand|includegraphics|label\{|tag\{)", visible):
            note(n, "math-command", "公式命令可能受 MathJax 环境限制，保留推导并预览。")
        text = "".join(parts)
        for ref in refs_in(text, n):
            if re.match(r"^\[.*?\]\(https?://", ref.target, re.I):
                note(n, "nested-link", "外部链接嵌套在目标字段，可能无法点击。核对标题后只保留一层链接。")
            else:
                page.refs.append(ref)
        for block in re.finditer(r"(?:^|\s)\^([\w-]+)\s*$", text):
            page.blocks.add("^" + block[1])
            note(n, "block-id", "块标识在 GitHub 中按正文显示。", "Information")
        for anchor in re.finditer(r"""<a\s+(?:id|name)=["']([^"']+)["']""", text, re.I):
            page.anchors.add(anchor[1])
        heading = ATX.match(line)
        if heading or (previous.strip() and re.fullmatch(r" {0,3}(?:=+|-+)\s*", text)):
            if heading:
                level, label = len(heading[1]), re.sub(r"\s+#+\s*$", "", heading[2])
            else:
                level, label = (1 if "=" in text else 2), previous
            if last_level and level > last_level + 1:
                note(n, "heading-level", "标题跳级可能影响大纲，请检查层次。")
            last_level = level
            page.headings.append(title_text(label))
            base = slug(label)
            key, seq = base, 0
            while key in page.anchors:
                seq += 1
                key = f"{base}-{seq}"
            if seq:
                note(n, "duplicate-heading", "重复标题使用数字后缀锚点，核对引用。", "Information")
            page.anchors.add(key)
        if "|" in text and "|" in previous and all(re.fullmatch(r"\s*:?-+:?\s*", c) for c in cells(text)):
            table_cols = len(cells(text))
            page.tables += 1
            if table_cols != len(cells(previous)):
                note(n, "table-header", "表头与分隔行列数不同，检查竖线转义。")
        elif table_cols and "|" in text:
            if len(cells(text)) != table_cols:
                note(n, "table-row", "表格列数不一致，检查缺失单元格或未转义竖线。")
        else:
            table_cols = 0
        previous = text
    if fence:
        note(fence[1], "open-fence", "代码围栏未闭合，后续正文可能被吞入代码块。", "Error")
    if yaml:
        note(yaml, "open-frontmatter", "未找到元数据结束行，请检查分隔符。")
    if display:
        note(display, "display-math", "块公式可能未闭合，请检查双美元符号。")
    return page
