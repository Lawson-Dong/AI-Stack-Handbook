"""Refresh the bilingual navigation and run the same offline checks as CI."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

from audit_publication import inspect_audit
from check_compatibility import inspect_compatibility
from check_links import inspect_links, pages
from generate_index import local_tree, update
from handbook import Workspace, display, main, options, report


def run() -> int:
    args = options("知识库维护", index=True)
    public = Workspace()
    status = update(public, args.check or args.ci, args.dry_run)
    for ws in ([public, Workspace(full=True)] if args.all else [public]):
        print("本机全量" if ws.full else "发布候选")
        docs = pages(ws)
        links, used = inspect_links(ws, docs)
        results = {"links": links, "compatibility": inspect_compatibility(docs),
                   "audit": inspect_audit(ws, links, used)}
        for label, issues in results.items():
            if args.report:
                report(ws, label, issues)
            status |= display(label, issues, detail=False, ci=True)
        if args.report and (ws.full or not args.all):
            local_tree(ws)
    print("离线扫描不核验外部访问权限、图像内容或转载授权。")
    return status


if __name__ == "__main__":
    main(run)
