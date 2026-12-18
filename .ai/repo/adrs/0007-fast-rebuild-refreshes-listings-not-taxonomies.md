---
schema: adr/v1
id: adr-0007
kind: adr
title: "serve --fast refreshes the page and its listings, and leaves taxonomies stale"
status: proposed
date: 2026-12-18
tags:
  - serve
  - incremental
related:
  - file:components/site/src/lib.rs
  - file:components/site/tests/fast_rebuild.rs
  - file:docs/performance/INCREMENTAL-BUILD-DESIGN.md
provenance:
  origin: extracted
  derived_from:
    - commit:691e68f5
    - commit:5f1da96f
    - file:components/site/tests/fast_rebuild.rs
---

# 7. serve --fast refreshes the page and its listings, and leaves taxonomies stale

## Context

`--fast` rendered from a cache built before the edit, so it served the old page. Once that was
fixed, the sections that list the page were still stale.

## Decision

An edit refreshes the render cache, then re-renders the page and every section that lists it.
Membership is looked up, because a `transparent` section hands its pages to its ancestors.
Taxonomy terms, the taxonomy list and the sitemap stay stale until a full rebuild.

## Alternatives

- Also refresh taxonomy terms: `site::queue` has no job for a single term, and adding one would
  put the output path logic in two places.
- A dependency graph: designed in `INCREMENTAL-BUILD-DESIGN.md` and postponed there.

## Consequences

- A test asserts the stale terms, so changing that is a deliberate act.
- Upstream removed `--fast` on its `next` branch (`9e76c38d`). Merging that branch reopens this
  decision.

## Evidence

`components/site/tests/fast_rebuild.rs`.
