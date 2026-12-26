# Maintaining the handbook

[English handbook](../../README.en.md) · [Chinese guide](../maintenance.md) · [Knowledge map](knowledge-structure.md) · [Contributing](contributing.md)

## Adding a note

Run commands from the repository root. On Windows, use `Set-Location -LiteralPath 'full path to the repository'` for paths containing spaces, Chinese characters or `&`. You need Git and Python 3.10 or later. The tools use only the Python standard library. On Windows, `py -3` can replace `python`.

1. Decide what can be shared before creating a file. Keep private material in the ignored `private/` folder or add the exact path to `.git/info/exclude` first, for example `/notes/draft.md`. This rule belongs to the current checkout. Verify it with `git check-ignore -v -- 'notes/draft.md'`. Review already tracked files separately.
2. Create a UTF-8 Markdown file in an existing topic folder in Obsidian. Use your own style or copy the [experiment template](experiment.md). No changes to plugins, frontmatter or default attachment settings are required.
3. Keep one source note. New notes enter the folder index automatically. Use the [mapping guide](knowledge-structure.md) to add topics, translations and project entry points. Include only public names in shared configuration.
4. Run `python -B scripts/maintain.py` and review the homepage changes and diagnostics. Before submitting, run the same commands as CI.

```powershell
python -B -m unittest discover -s tests
python -B scripts/maintain.py --check --ci
```

## Images, attachments and links

Keep approved, sanitized assets in an `assets/` folder beside the note. Resolve paths relative to the current file. Use forward slashes and match the exact case. Encode spaces as `%20`, a literal hash as `%23`, a percent sign as `%25` and parentheses as `%28` and `%29`. These examples illustrate the syntax.

```markdown
![Training curve](assets/training%20curve.png)
[Supplementary material](assets/guide.pdf)
[Another note](../models/training.md)
[Specific heading](../models/training.md#experiment-design)
```

Check [GitHub’s heading rules](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links) for punctuation, spaces and repeated headings. Preserve existing wikilinks, image dimensions, block references, dynamic queries and embeds when their meaning would change. Convert a reference only when the target is unambiguous, its use is authorized and the result preserves the original intent. Avoid copying an entire parent vault to resolve a missing image.

## Scope and commands

By default the tools inspect tracked files and new files visible to Git. Tracked files that match ignore rules trigger an audit error. The tools check references outside the repository without reading their targets. Local `--all` mode includes ignored notes and data, while skipping Git metadata, editor settings, caches, reports, symlinks and nested repositories. It never puts locally withheld notes into the public index.

| Task | Command |
| --- | --- |
| Preview changes without writing | `python -B scripts/maintain.py --dry-run` |
| Check navigation | `python -B scripts/generate_index.py --check` |
| Regenerate both homepages | `python -B scripts/generate_index.py` |
| Check internal links and attachments | `python -B scripts/check_links.py` |
| Check Markdown rendering differences | `python -B scripts/check_compatibility.py` |
| Scan publication candidates and reachable local Git history for possible credentials | `python -B scripts/audit_publication.py --history` |
| Update navigation and create reports for both scopes and a local index | `python -B scripts/maintain.py --all --report` |
| Audit ignored files and local history as well | `python -B scripts/audit_publication.py --all --history --report` |

Check that Git ignores `local-reports/` before using `--report`. New results replace earlier reports with the same name. The local folder index is `local-reports/knowledge.md`. The `links`, `compatibility` and `audit` JSON reports give locations, categories and suggested fixes. The `-all` suffix identifies reports containing withheld material. Line zero means a file-level finding. Never force-add or upload local reports. Read-only options `--check`, `--dry-run` and `--ci` cannot be combined with `--report`.

Exit code 0 means no blocking issues were found. Code 1 indicates an error or a stale index in check mode. Code 2 indicates a problem with arguments, configuration, encoding or file access. Warnings and informational messages do not fail CI. A full local scan can fail on a broken private reference even when the publication candidates pass. CI prints counts and error locations without the raw references.

## Troubleshooting and publishing

- Start with the reported file and line. Check spelling, case, encoding, duplicate names and ignore rules. Qualify ambiguous wikilinks with their folders. Hold back a note if its attachments or permissions are unresolved.
- The parser can miss complex nesting, multiline syntax, custom anchors and math commands. Preview equations and Mermaid diagrams in both readers. External links are skipped during offline checks.
- The audit looks for credentials, personal information, cloud shares, local paths, research or commercial material, binary files and unreferenced attachments. Files of at least 10 MiB receive file-level audit checks only. The tools do not inspect images, unpack archives, determine licensing rights or verify access to external resources. History mode checks added lines in reachable local text patches. Shallow clones, deleted refs and binary histories can leave gaps.
- Review sharing rights, screenshots, notebook outputs and data restrictions even after a clean scan. Revoke and rotate exposed credentials promptly. Never repeat them in public logs.
- Before moving a vault or cloning again, save local exclusion rules separately. Ignored filenames can still appear in hand-written links, generated navigation and configuration.
- Check `git status --short --ignored` and `git ls-files -ci --exclude-standard` before publication. Stage individual paths and review the proposed changes, sources and permissions. Make sure the navigation does not depend on unstaged notes.
- GitHub Actions runs the tests and read-only checks on pushes and pull requests. The workflow does not upload reports, commit or push changes. The full local scan and history mode remain local.
