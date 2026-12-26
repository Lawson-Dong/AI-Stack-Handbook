# Contributing to AI-Stack-Handbook

[English handbook](../../README.en.md) · [Chinese guide](../../CONTRIBUTING.md)

Small, independently verifiable changes are easiest to review. Preserve the author’s reasoning and voice. For a technical disagreement, start with a counterexample, a reference or a way to reproduce the result.

## Reporting a problem

1. Search existing issues first. Include the relative file path, heading and relevant lines. Describe what you read and what you expected.
2. For broken links, mention the reading environment and the type of target. For numerical results, include assumptions, parameters, software versions and a minimal reproduction.
3. Keep credentials, personal details, private links and unapproved screenshots out of public issues. Use an established private reporting channel for sensitive material if one is available. Otherwise, describe only the category of the problem.

## Submitting changes

- Start a branch from the latest main branch. The source notes are primarily in Simplified Chinese and use English technical vocabulary where helpful. Templates are optional.
- Place new notes in the existing subject folders. Use the [topic mapping guide](knowledge-structure.md) and the relative-link examples in [Maintenance](maintenance.md).
- Identify your sources, permissions and changes. Contribute only material you have the right to share. Read the [repository license](../../LICENSE) and resolve any questions about reuse before merging.
- From the repository root, run the following checks and review both homepages and the files you intend to submit. Keep local review reports private.

```powershell
python -B scripts/maintain.py
python -B -m unittest discover -s tests
python -B scripts/maintain.py --check --ci
git status --short
git diff --cached --name-only
```

In your pull request, explain the motivation, affected notes, checks performed and any open questions. State whether you changed mathematical assumptions, code behavior or experimental conclusions. Omit local audit reports and full terminal logs.
