---
schema: knowledge/v1
id: upstream-solved-part-of-the-fork-independently
kind: knowledge
class: fact
title: "Upstream has solved part of what the fork changed, and merging it conflicts"
description: "Read before merging upstream or proposing a performance change"
status: candidate
epistemics: observed
date: 2026-12-18
tags:
  - upstream
  - merge
provenance:
  origin: extracted
  derived_from:
    - commit:5f1da96fa7c09df0871198a5a6a86c042b66dc4f
    - file:docs/performance/STATUS.md
relations:
  - type: relates_to
    target: file:.ai/repo/adrs/0002-template-visible-collections-have-a-stable-order.md
  - type: relates_to
    target: file:.ai/repo/adrs/0003-render-cache-shares-values-between-containers.md
  - type: relates_to
    target: file:.ai/repo/adrs/0006-serve-compresses-pages-or-serves-from-disk.md
---

# Upstream has solved part of what the fork changed, and merging it conflicts

Read on 2026-12-18 from the fork at `5f1da96f` and `upstream/master` at `9e243b4e`. Their common
base is `c53d269a` of 2026-08-13. The fork is 69 commits ahead and 66 behind.

| subject | fork | upstream/master |
| ------- | ---- | --------------- |
| highlighting registry behind an `Arc` | PERF-010 | solved, `73703722` |
| file hashes cached for `get_url` and `get_hash` | PERF-013 | solved, `cda30ad7` and `a7c37cf5` |
| stable order in templates | adr-0002 | solved in part, `543e69d6`; `hidden_pages` is not sorted |
| `load_data` reads and parses outside its lock | PERF-001 | still holds the lock |
| cache shares values between containers | adr-0003 | still serializes them again |
| mimalloc | adr-0005 | absent |
| compressed pages in serve | adr-0006 | absent |
| `--fast` serves the edited page | adr-0007 | not fixed |

A trial merge (`git merge-tree`, nothing written to the tree) reports 16 conflicting files. Most
are in `components/templates`, `components/content` and `components/site`.

The four months of upstream work also contain bug fixes the fork lacks, among them taxonomy
merging (`c2eac8f6`), `get_taxonomy_url` (`d7b9336d`) and base path handling in serve
(`20d0ad10`).

Repeat the reading with:

```bash
git fetch upstream
git rev-list --left-right --count HEAD...upstream/master
git merge-tree --write-tree --messages HEAD upstream/master | grep '^CONFLICT'
```

`upstream/master` at `9e243b4e` (0.23.6) was merged the same day. The table still says which changes
only the fork has. The resolution kept the fork's file hash cache, which checks the time and size of
a file and does not hold its lock while reading, and took upstream's order for translations.
