---
schema: knowledge/v1
id: giallo-0-6-drops-the-shared-regset-lock
kind: knowledge
class: fact
title: "Giallo 0.6.0 no longer has the shared lock that vendor/giallo patches"
description: "The exit condition of the vendored copy; a benchmark is still owed"
status: candidate
epistemics: observed
date: 2026-12-18
tags:
  - dependencies
  - highlighting
provenance:
  origin: extracted
  derived_from:
    - file:vendor/README.md
    - commit:08fb9b7ba8eeaab23ef6e50235a1cb4c079df4de
relations:
  - type: relates_to
    target: file:.ai/repo/adrs/0004-giallo-is-vendored-until-a-release-drops-the-shared-lock.md
---

# Giallo 0.6.0 no longer has the shared lock that vendor/giallo patches

Read on 2026-12-18 from the source of the giallo tag `v0.6.0`. It depends on `fancy-regex` in
place of Oniguruma. `src/grammars/caches.rs` keeps compiled regexes in a `papaya::HashMap` behind
`OnceLock` and `Arc`. None of the files read (the registry, the tokenizer and six files under
`src/grammars/`) contains a `Mutex`.

Two things are not known yet:

- **Speed and memory.** The `markdown-heavy` scenarios have not been run against 0.6.0.
- **Output.** A different regex engine can tokenize differently, so highlighted HTML may change.
  Compare it with `scripts/dev.sh equiv`.

`vendor/README.md` lists the steps that remove the copy.
