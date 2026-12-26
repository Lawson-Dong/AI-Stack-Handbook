"""Shared workspace, diagnostics and CLI. All paths in memory use POSIX separators."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
REPORTS = "local-reports"
SKIP = {".git", ".obsidian", ".trash", ".idea", ".vscode", "__pycache__", ".venv",
        "venv", "env", "node_modules", ".cache", ".pytest_cache", ".ipynb_checkpoints", REPORTS}
ENGINEERING = {"scripts", "tests", "configs", "docs", "templates", ".github"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".avif", ".heic"}
ATTACHMENTS = IMAGES | {".pdf", ".docx", ".xlsx", ".pptx", ".zip", ".mp3", ".mp4",
                        ".wav", ".mov", ".webm", ".epub", ".drawio"}
NOTES = {".md", ".ipynb", ".canvas"}
LOCAL = re.compile(r"^(?:[a-z]:[/\\]|file:|obsidian:|\\\\|/|~[/\\])", re.I)
SENSITIVE = re.compile(
    r"[\x00-\x1f@]|::|https?:|file:|obsidian:|(?:password|passwd|token|secret|api[_-]?key)\s*[:=]"
    r"|(?:sk-|gh[pousr]_|github_pat_|AKIA)[\w-]{8,}|\d{10,}|[A-Za-z0-9_-]{36,}", re.I)


def safe(value: str) -> str:
    decoded = unquote(value)
    if LOCAL.match(decoded) or SENSITIVE.search(decoded) or "?" in decoded or len(value) > 240:
        return "[已隐藏，请按行号在本机查看]"
    return value


def git(root: Path, *args: str) -> list[str]:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True)
    return [x for x in result.stdout.decode("utf-8").split("\0") if x]


def indirect(path: Path) -> bool:
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)


def is_note(name: str) -> bool:
    p = Path(name)
    return (p.suffix.lower() in NOTES and p.parts[0] not in ENGINEERING
            and not any(part.startswith(".") for part in p.parts)
            and p.stem.casefold() not in {"readme", "readme.en", "contributing", "license",
                                         "changelog", "security", "code_of_conduct"})


class Workspace:
    def __init__(self, root: Path = ROOT, full: bool = False):
        self.root = root.resolve()
        self.full = full
        if not (self.root / ".git").exists():
            raise ValueError("需要在独立 Git 仓库中运行，防止漏用本地排除规则")
        visible = set(git(self.root, "ls-files", "-coz", "--exclude-standard"))
        self.tracked_ignored = set(git(self.root, "ls-files", "-ciz", "--exclude-standard"))
        visible.difference_update(self.tracked_ignored)
        self.indirect: set[str] = set()
        self.files: set[str] = set()
        self.skipped: set[str] = set()

        def failed(error: OSError) -> None:
            raise error

        for base, dirs, names in os.walk(self.root, onerror=failed):
            for item in dirs[:] + names:
                path = Path(base) / item
                name = path.relative_to(self.root).as_posix()
                folder = item in dirs
                if item == ".git":
                    if folder:
                        dirs.remove(item)
                    continue
                if indirect(path) or (folder and (path / ".git").exists()):
                    if full or name in visible:
                        self.indirect.add(name)
                    if folder:
                        dirs.remove(item)
                elif folder and item.casefold() in SKIP:
                    dirs.remove(item)
                    if full and item in {".obsidian", ".vscode", ".idea"}:
                        self.skipped.add(name)
                elif not folder and (full or name in visible):
                    self.files.add(name)
        self.notes = sorted(x for x in self.files if is_note(x))
        self.markdown = sorted(x for x in self.files if x.lower().endswith(".md"))
        self.dirs = {q.as_posix() for x in self.files for q in Path(x).parents}

    def read(self, name: str) -> str:
        if name not in self.files:
            raise ValueError("缺少文件或文件已排除")
        return (self.root / name).read_bytes().decode("utf-8-sig")


@dataclass(frozen=True)
class Issue:
    path: str
    line: int
    level: str
    kind: str
    advice: str
    reference: str = ""

    def record(self) -> dict:
        return {**asdict(self), "path": safe(self.path), "reference": safe(self.reference)}


def write_report(ws: Workspace, name: str, data: str) -> None:
    folder = ws.root / REPORTS
    if (not re.fullmatch(r"[\w-]+\.(?:json|md)", name)
            or folder.is_symlink() or (folder.exists() and indirect(folder))):
        raise ValueError("报告目录不安全")
    target = folder / name
    if (target.is_symlink() or (target.exists() and
            (indirect(target) or target.stat().st_nlink != 1)) or
            git(ws.root, "ls-files", "-z", "--", REPORTS)):
        raise ValueError("报告路径不安全")
    if not git(ws.root, "check-ignore", "--", REPORTS + "/" + name):
        raise ValueError("报告路径必须被 Git 忽略")
    folder.mkdir(exist_ok=True)
    content = data.encode("utf-8")
    if not target.exists() or target.read_bytes() != content:
        target.write_bytes(content)


def display(label: str, issues: list[Issue], detail: bool = True, ci: bool = False) -> int:
    counts = Counter(i.level for i in issues)
    print(label, " ".join(f"{level}={counts[level]}" for level in ("Error", "Warning", "Information")))
    for issue in issues:
        if detail or issue.level == "Error":
            item = issue.record()
            ref = "" if ci else item["reference"]
            print(f"  {item['path']}:{issue.line} [{issue.level}/{issue.kind}] {ref} {issue.advice}")
    return int(counts["Error"] > 0)


def report(ws: Workspace, label: str, issues: list[Issue]) -> None:
    name = label + ("-all" if ws.full else "") + ".json"
    data = {"scope": "local" if ws.full else "candidate", "files": len(ws.files),
            "issues": [i.record() for i in issues]}
    write_report(ws, name, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def options(description: str, index: bool = False, audit: bool = False) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    if audit:
        parser.add_argument("--history", action="store_true", help="检查本地 Git 可达历史中的新增行")
    if index:
        modes = parser.add_mutually_exclusive_group()
        modes.add_argument("--check", action="store_true", help="仅校验，索引过期时返回 1")
        modes.add_argument("--dry-run", action="store_true", help="仅预览，不写文件")
    parser.add_argument("--all", action="store_true", help="包含本地保留材料，仅用于本机审查")
    parser.add_argument("--report", action="store_true", help="输出到 Git 忽略的 local-reports/")
    parser.add_argument("--ci", action="store_true", help="仅显示统计和错误位置")
    args = parser.parse_args()
    if args.report and (args.ci or getattr(args, "check", False) or getattr(args, "dry_run", False)):
        parser.error("--report 与只读模式互斥")
    return args


def standalone(name: str, check: Callable[[Workspace], list[Issue]]) -> int:
    args = options(name)
    ws = Workspace(full=args.all)
    issues = check(ws)
    if args.report:
        report(ws, name, issues)
    return display(name, issues, not args.ci, args.ci)


def main(run: Callable[[], int]) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        status = run()
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"无法完成检查 ({type(error).__name__})，请核对 Git、UTF-8、配置、标记和路径权限。", file=sys.stderr)
        status = 2
    raise SystemExit(status)
