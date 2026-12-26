"""Report rendering differences without editing notes."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

from pathlib import Path
from check_links import pages
from handbook import IMAGES, Issue, Workspace, main, standalone
from markdown_scan import Page


def inspect_compatibility(docs: dict[str, Page]) -> list[Issue]:
    issues = []
    for name, page in docs.items():
        issues.extend(page.issues)
        for ref in page.refs:
            if not ref.wiki:
                continue
            kind, advice = "wikilink", "GitHub 不解析双链，确认唯一目标后可使用标准相对链接。"
            if "#^" in ref.target:
                kind, advice = "block-reference", "GitHub 无块引用，保留标识并考虑增加标题链接。"
            elif ref.embed:
                if Path(ref.target).suffix.lower() in IMAGES:
                    kind, advice = "image-embed", "GitHub 无法直接嵌图，确认授权和尺寸后改用相对图片链接。"
                else:
                    kind, advice = "transclusion", "GitHub 无法展开嵌入内容，可加普通跳转链接。"
            issues.append(Issue(name, ref.line, "Warning", kind, advice, ref.raw))
    return sorted(issues, key=lambda i: (i.path, i.line, i.kind))


def check(ws: Workspace) -> list[Issue]:
    return inspect_compatibility(pages(ws))


if __name__ == "__main__":
    main(lambda: standalone("compatibility", check))
