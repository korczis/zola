---
schema: adr/v1
id: adr-0005
kind: adr
title: "mimalloc is the default global allocator"
status: proposed
date: 2026-12-18
tags:
  - memory
  - dependencies
related:
  - file:Cargo.toml
  - file:src/main.rs
provenance:
  origin: extracted
  derived_from:
    - commit:b15a5349
    - file:docs/performance/OPTIMIZATIONS.md
---

# 5. mimalloc is the default global allocator

## Context

On a site whose pages are megabytes long, the platform allocator took about a quarter of the
build's CPU: every worker repeatedly builds, minifies and drops large strings.

## Decision

The binary uses mimalloc through the default-on `mimalloc` feature. `--no-default-features`
restores the platform allocator.

## Alternatives

- Off by default: the sites that need it would not find it, and no regression was measured on
  small sites.

## Consequences

- One more native dependency. It adds no build requirement, because Oniguruma already needed a
  C toolchain. That argument ends if giallo stops using Oniguruma.
- `alloc-stats` installs its own allocator, so its timings are never comparable.

## Evidence

`docs/performance/OPTIMIZATIONS.md`, section PERF-012.
