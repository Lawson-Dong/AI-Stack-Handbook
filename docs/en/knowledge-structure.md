# How the handbook is organized

[English handbook](../../README.en.md) · [Chinese guide](../knowledge-structure.md) · [Maintenance](maintenance.md)

## Two ways to find a note

**Browse by folder** when you know where a file lives. The index walks the repository and lists Markdown notes, notebooks and Obsidian canvases in their original hierarchy. A new note appears even if it has no topic or YAML frontmatter. Scripts, tests, configuration, project documentation, templates, hidden directories and ignored files stay out of the public index. Use Obsidian to view a canvas.

**Browse the knowledge map** when you have a question in mind. A person chooses the topics for each note. The generator checks the paths and group keys. One note can appear in several places without duplicating its contents.

| Key | Track | Current starting points |
| --- | --- | --- |
| `algorithm` | AI Model & Algorithm | Normal equations, dropout, transfer learning and ensembles |
| `compute` | AI Infrastructure | Inference requests, GPU memory, weights and training loops |
| `data` | Data Infrastructure | Feature requirements and batch loading |

For example, a training loop uses a DataLoader to connect data preparation to computation. Its note belongs to both `data` and `compute` while staying in the Deep Learning Handbook folder. Add a topic to the public map once readers have something to explore.

## Editing the map

In [knowledge_map.json](../../configs/knowledge_map.json), each key under `groups` identifies a topic. Add `zh` and `en` labels, then associate a note with that key. Empty groups remain hidden. Keep secondary topics after the three main tracks and place `practice` last.

Under `notes`, use the exact repository-relative source path with forward slashes. Supply a title in each language and a list of group keys. The optional `en_path` selects an English translation. An article already written in English can use its original path for both editions.

```json
{
  "深度学习/深度学习葵花宝典/训练篇.md": {
    "zh": "用 DataLoader 组织训练与验证循环",
    "en": "Training and evaluation loops with DataLoader",
    "en_path": "docs/en/notes/training-loop.md",
    "groups": ["compute", "data", "practice"]
  }
}
```

For a project, check that the note, source code and attachments can be shared. Add its entry point to the relevant tracks and include `practice`. Describe what was actually tried. Keep private project names, unpublished results and sensitive paths out of shared configuration.

Run `python -B scripts/generate_index.py`. The topic list follows configuration order. The folder tree sorts by the original path and uses English folder labels from `folders_en`. The generator updates only the marked blocks in the two homepages. If a note moves, update the map and incoming links before running all checks.

## Checking a translation

Keep the original note as the source. Store translations in `docs/en/notes/` with a link to the original and a `source-sha256` comment recording the reviewed revision. If the original changes, the generator flags the translation for review and links to the original until the translation catches up.

Compare the prose, examples, equations and code first. After review, run this command from the repository root with the actual source path.

```powershell
python -B -c "import hashlib,pathlib,sys; data=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig'); print(hashlib.sha256(data.encode('utf-8')).hexdigest())" 'path/to/source.md'
```

Replace the digest in the translation’s `<!-- source-sha256: … -->` comment, then regenerate the index. The digest detects source changes. It cannot evaluate the accuracy of a translation.
