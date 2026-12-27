# Notes by folder

[English handbook](../../README.en.md) · [Chinese guide](../knowledge-structure.md) · [Maintenance](maintenance.md)

Write notes in the existing Obsidian folders. The folder hierarchy determines the index, and the Chinese edition uses the original filenames. Each note appears once. No categories, tags or YAML are required.

- **Local index.** Run `python -B scripts/generate_index.py --all --report` to refresh `local-reports/knowledge.md`. This private index includes drafts and notes awaiting review.
- **GitHub index.** The two homepages follow the same hierarchy and list only notes tracked by Git. After reviewing and staging each new note for publication, run `python -B scripts/maintain.py` to refresh both editions.

[knowledge_map.json](../../configs/knowledge_map.json) stores English labels and translation paths. New notes link to the original by default. For a translated note, use its original relative path as the key in `notes` and set `en` and `en_path`. English folder labels are optional under `folders_en`.

## Checking a translation

Keep the original note as the source. Store translations in `docs/en/notes/` with a link to the original and a `source-sha256` comment recording the reviewed revision. If the original changes, the generator flags the translation for review and links to the original until the translation catches up.

Compare the prose, examples, equations and code first. After review, run this command from the repository root with the actual source path.

```powershell
python -B -c "import hashlib,pathlib,sys; data=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig'); print(hashlib.sha256(data.encode('utf-8')).hexdigest())" 'path/to/source.md'
```

Replace the digest in the translation’s `<!-- source-sha256: … -->` comment, then regenerate the index. The digest detects source changes. It cannot evaluate the accuracy of a translation.
