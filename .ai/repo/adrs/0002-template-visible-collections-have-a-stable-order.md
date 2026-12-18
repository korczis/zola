---
schema: adr/v1
id: adr-0002
kind: adr
title: "Every collection a template can iterate has a stable order"
status: proposed
date: 2026-12-18
tags:
  - output
  - determinism
related:
  - file:components/render/src/cache.rs
  - file:components/content/src/library.rs
  - file:components/content/src/front_matter/page.rs
  - file:Cargo.toml
provenance:
  origin: extracted
  derived_from:
    - commit:a81717ce
    - file:components/content/src/library.rs
---

# 2. Every collection a template can iterate has a stable order

## Context

Two builds by the same binary wrote different HTML, because templates iterated hash-ordered
maps. Byte-for-byte comparison, which every performance change here depends on, could not
work while that was true.

## Decision

Order is fixed where data leaves a hash container, not in each template function. `tera` is
built with `preserve_order`, `PageFrontMatter.taxonomies` is a `BTreeMap`, and `Library` orders
whatever it collects by iterating its maps: unsorted section pages and hidden pages by path,
translations by language.

## Alternatives

- `preserve_order` alone: it would preserve a random insertion order.
- Hash containers with a fixed seed: reproducible, but the order would mean nothing to a
  template author.

## Consequences

- A new hash container on the path to a template needs an explicit order and a test.
- The output differs from older Zola versions in order, never in content (`CHANGELOG.md`).
- Upstream made the same choice in `543e69d6`, except for `hidden_pages`. The fork took over
  upstream's order for translations when it merged 0.23.6.

## Evidence

Commit `a81717ce` records the before and after. The tests are
`taxonomies_serialize_in_a_stable_order` in `components/render/src/cache.rs` and the ordering
tests at the end of `components/content/src/library.rs`.
