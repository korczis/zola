---
schema: knowledge/v1
id: upstream-next-unifies-page-and-section
kind: knowledge
class: constraint
title: "Upstream's next branch unifies pages and sections, which the fork's main changes are built on"
description: "Read before planning a merge of the next upstream release"
status: candidate
epistemics: inferred
date: 2026-12-18
tags:
  - upstream
  - architecture
provenance:
  origin: extracted
  derived_from:
    - file:components/render/src/cache.rs
    - file:components/site/src/lib.rs
relations:
  - type: relates_to
    target: file:.ai/repo/adrs/0003-render-cache-shares-values-between-containers.md
  - type: relates_to
    target: file:.ai/repo/adrs/0007-fast-rebuild-refreshes-listings-not-taxonomies.md
---

# Upstream's next branch unifies pages and sections, which the fork's main changes are built on

Read on 2026-12-18 from `upstream/next` at `507830d8`:

- `3b7ec34d` unifies page and section. `Library` has one `pages` map, and the separate `sections`
  map is gone. The design is in upstream's `rfcs/text/001-page-section.md`.
- `9e76c38d` removes `zola serve --fast`.
- `cea49f52` replaces the Sass compiler `grass` with `sasso`.
- `Cargo.toml` requires giallo 0.6.

The fork's render cache, library ordering and fast rebuild all work on separate `pages` and
`sections` maps. So the inference is that merging `next` means writing those changes again on the
new model, while `upstream/master` can still be merged by resolving conflicts. No merge of `next`
was tried.
