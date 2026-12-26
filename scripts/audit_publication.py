"""Local heuristics only. Never print matched text, URLs, secrets or notebook output."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import json
import re
import subprocess

from check_links import inspect_links, pages
from handbook import ATTACHMENTS, IMAGES, Issue, Workspace, display, main, options, report

MIB = 1024 * 1024
WEIGHTS = {".ckpt", ".safetensors", ".pt", ".pth", ".onnx", ".gguf", ".bin", ".weights"}
DATA = {".csv", ".h5", ".hdf5", ".parquet", ".jsonl", ".arrow", ".npy", ".npz", ".db", ".sqlite"}
TEXT = {".md", ".py", ".js", ".ts", ".ipynb", ".canvas", ".txt", ".config", ".ini", ".json",
        ".yml", ".yaml", ".toml", ".xml", ".sh", ".ps1", ".csv", ".jsonl", ".env", ".conf",
        ".log", ".sql", ".html", ".cpp", ".c", ".java", ".rs", ".svg", ".tf", ".properties"}
CREDENTIAL_RE = re.compile(
    r"(?:\b(?:sk-(?:proj-)?|gh[pousr]_|github_pat_|xox[baprs]-|AIza)[a-zA-Z0-9_-]{16,}"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"
    r"|(?i:bearer)\s+[\w.-]{16,}|https?://[^/\s:@]+:[^/\s@]+@"
    r"|(?i:[?&](?:access_token|key|api_key|password|signature)=)[^\s&)]+"
    r"|(?i:\b(?:[\w-]*?(?:api[_-]?key|access[_-]?key|secret|password|passwd|token)|密码|口令)\b)"
    r"""["']?\s*[:=]\s*["']?(?!\$\{|os\.|getenv\b|None\b|True\b|False\b)[^\s"'\x60,;}{]{4,})""")
RULES = [
    ("local-path", r"(?i)(?<![\w:])[a-z]:[\\/](?!/)|file:/+|/(?:home|Users|mnt|root|content|kaggle)/",
     "本机路径可能包含身份信息，发布前替换为通用示例。"),
    ("personal", r"(?i)[\w.+-]+@(?:[\w.-]+\.\w+|[\w.-]+:)|\b1[3-9]\d{9}\b|\b\d{17}[\dX]\b"
                 r"|\bA\d{8}\b|学号|身份证|微信号|手机号|student[ _-]?id|(?<!\d)\+?1[-. ]?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}",
     "核对个人和合作者身份、联系方式、主机及账户。"),
    ("cloud-share", r"(?i)(?:drive|docs|colab\.research)\.google\.com/|1drv\.ms/|dropbox\.com/",
     "检查私人云盘或 Notebook 的共享权限及链接令牌。"),
    ("repository", r"(?i)(?:github\.com|gitlab\.com|bitbucket\.org)[:/][^/\s)]+/[^\s)]+|git@|私有仓库",
     "离线无法判定仓库可见性，请核查权限与内容。"),
    ("course", r"(?i)课件|作业|教材|课程资料|assignment\b|homework\b|\b[A-Z]{2,5} \d{2,3}[A-Z]\b",
     "确认课程、作业和教材的传播与学术诚信限制。"),
    ("third-party", r"(?i)论文|转载|截图|arxiv\.org/|\.pdf\b|copyright|huggingface\.co/datasets/",
     "检查第三方材料的来源、署名、许可证和再分发权。"),
    ("research", r"(?i)tail[ _-]?net|实验结果|研究计划|尚未发表|未公开|未发表|unpublished|消融结果",
     "核对发表状态、合作者意见和研究数据公开范围。"),
    ("business", r"(?i)water[ _-]?pipe|机密|商业计划|客户信息|专有数据|内部实现|内部工程|产品设计|保密|confidential|proprietary",
     "由权利人核对业务实现、客户、产品和数据公开范围。"),
]
CHECKS = [(kind, re.compile(regex), advice) for kind, regex, advice in RULES]


def scan_text(name: str, source: str) -> list[Issue]:
    issues = []
    for n, line in enumerate(source.splitlines(), 1):
        if CREDENTIAL_RE.search(line):
            issues.append(Issue(name, n, "Error", "credential", "疑似凭证，暂停发布并在本机复核，必要时撤销并轮换。"))
        for kind, pattern, advice in CHECKS:
            if name.startswith(("scripts/", "tests/", ".git")) and kind not in {"local-path", "personal", "cloud-share"}:
                continue
            if pattern.search(line):
                issues.append(Issue(name, n, "Warning", kind, advice))
    return issues


def inspect_audit(ws: Workspace, links: list[Issue], used: set[str]) -> list[Issue]:
    risks = []
    for name in sorted(ws.tracked_ignored):
        risks.append(Issue(name, 0, "Error", "tracked-ignored", "文件已被跟踪，忽略规则不会使其退出版本控制。"))
    for name in sorted(ws.indirect | ws.skipped):
        risks.append(Issue(name, 0, "Warning", "skipped", "配置、链接或嵌套仓库未展开，需单独核对。"))
    for issue in links:
        if issue.kind in {"outside", "absolute", "missing-embed", "missing-image", "missing-wiki", "missing"}:
            risks.append(Issue(issue.path, issue.line, "Warning", "dependency", "资源不存在或依赖工作区外路径，核查来源、内容和授权。"))
    for name in sorted(ws.files):
        path = ws.root / name
        suffix = path.suffix.lower()
        size = path.stat().st_size

        def flag(kind: str, advice: str, level: str = "Warning") -> None:
            risks.append(Issue(name, 0, level, kind, advice))

        if size >= 10 * MIB:
            flag("large", "文件达到 10 MiB，未做正文扫描，检查存储方式及隐私。")
        if suffix in WEIGHTS:
            flag("weights", "模型参数或二进制文件，确认来源和分发许可。")
        if suffix in DATA or re.search(r"(?i)(?:^|/)(?:private|datasets?|raw|_private|backups?)/", name):
            flag("data", "可能包含原始数据、个人记录或备份，逐项核对。")
        sensitive = re.search(r"(?i)^(?:\.env(?:\..*)?|id_rsa|id_ed25519|credentials.*|secrets?.*|.*\.(?:key|pem|p12|pfx)|client_secret.*|service-account.*)$", path.name)
        if sensitive:
            flag("sensitive-config", "检查本地配置和私钥，禁止提交真实凭证。")
        if suffix in ATTACHMENTS:
            flag("image-review" if suffix in IMAGES else "attachment-review",
                 "需人工检查截图、元数据、版权及隐私，未做 OCR 或二进制解析。")
            if name not in used:
                flag("unused", "未在扫描到的 Markdown 中找到引用，请人工核对，勿自动删除。", "Information")
        if suffix == ".canvas":
            flag("canvas", "核对画布节点、文件和外部依赖。")
        if re.search(r"(?i)water[ _-]?pipe|tail[ _-]?net|confidential|未公开|内部资料|保密", name):
            flag("project", "项目文件需要确认研究或商业公开范围。")
        if size >= 10 * MIB or (suffix not in TEXT and not sensitive and suffix in WEIGHTS | ATTACHMENTS):
            continue
        data = path.read_bytes()
        if b"\0" in data:
            flag("binary", "二进制或非 UTF-8 内容未做完整扫描。", "Information")
            continue
        try:
            source = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            flag("encoding", "无法按 UTF-8 检查，需人工确认。")
            continue
        risks.extend(scan_text(name, source))
        if suffix == ".ipynb":
            try:
                notebook = json.loads(source)
                for cell in notebook["cells"]:
                    if cell.get("outputs"):
                        flag("notebook-output", "输出可能含图像、日志、路径或密钥，请逐个核对。")
                        break
            except (ValueError, KeyError, TypeError, AttributeError):
                flag("notebook-format", "Notebook 无法解析，请手动核对。")
    return sorted(risks, key=lambda i: (i.path, i.line, i.kind))


def check(ws: Workspace) -> list[Issue]:
    return inspect_audit(ws, *inspect_links(ws, pages(ws)))


def history(ws: Workspace) -> list[Issue]:
    """Optional local check of reachable textual patches. Do not expose diff contents."""
    args = ["git", "-C", str(ws.root), "log", "--all", "--no-ext-diff", "--no-textconv",
            "--format=commit:%H", "--no-color", "--no-renames", "-p", "--unified=0"]
    results = []
    commit = ""
    with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        assert proc.stdout
        for data in proc.stdout:
            line = data.decode("utf-8", "replace")
            if line.startswith("commit:"):
                commit = line[7:19]
            elif line.startswith("+") and not line.startswith("+++") and CREDENTIAL_RE.search(line):
                results.append(Issue("commit/" + commit, 0, "Error", "history-credential",
                                     "历史补丁疑似含凭证，请在本机调查并处理，未改写历史。"))
        if proc.wait():
            raise ValueError("历史检查未完成")
    return list(dict.fromkeys(results))


def run() -> int:
    args = options("audit", audit=True)
    ws = Workspace(full=args.all)
    issues = check(ws)
    if args.history:
        issues.extend(history(ws))
    if args.report:
        report(ws, "audit", issues)
    print("仅启发式筛查，未核验权限、授权或图片内容。通过不代表可公开。")
    return display("audit", issues, not args.ci, args.ci)


if __name__ == "__main__":
    main(run)
