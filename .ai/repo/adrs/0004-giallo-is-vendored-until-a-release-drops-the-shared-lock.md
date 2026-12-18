---
schema: adr/v1
id: adr-0004
kind: adr
title: "Giallo is vendored with a patch until a release drops its shared lock"
status: proposed
date: 2026-12-18
tags:
  - dependencies
  - highlighting
related:
  - file:vendor/README.md
  - file:docs/performance/giallo-thread-local-regset.patch
  - file:Cargo.toml
provenance:
  origin: extracted
  derived_from:
    - commit:08fb9b7b
    - file:vendor/README.md
---

# 4. Giallo is vendored with a patch until a release drops its shared lock

## Context

Giallo 0.5.2 shared one `Mutex<RegSet>` between all threads, so syntax highlighting did not
parallelise.

## Decision

The fork builds against `vendor/giallo`, a patched copy with one `RegSet` per thread, through
`[patch.crates-io]`. The copy is temporary: `vendor/README.md` lists the steps that remove it
once a release contains a fix.

## Alternatives

- A `Registry` clone per thread inside Zola: as fast, with no vendoring, but it duplicates every
  grammar and costs more memory.

## Consequences

- The fork maintains a copy of a dependency and gets none of its fixes automatically.
- The exit condition needs checking whenever giallo releases. Giallo 0.6.0 replaced the regex
  engine and appears to meet it; see the candidate note
  `giallo-0-6-drops-the-shared-regset-lock`.

## Evidence

`docs/performance/OPTIMIZATIONS.md`, section PERF-002, compares both options.
