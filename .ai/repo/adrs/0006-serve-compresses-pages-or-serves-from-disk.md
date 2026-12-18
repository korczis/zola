---
schema: adr/v1
id: adr-0006
kind: adr
title: "zola serve holds pages compressed, and --store-html serves them from disk"
status: proposed
date: 2026-12-18
tags:
  - serve
  - memory
related:
  - file:components/site/src/lib.rs
  - file:components/site/tests/serve_modes.rs
  - file:src/cmd/serve.rs
provenance:
  origin: extracted
  derived_from:
    - commit:c712c29d
    - commit:57802477
    - file:docs/performance/OPTIMIZATIONS.md
---

# 6. zola serve holds pages compressed, and --store-html serves them from disk

## Context

`zola serve` kept the whole rendered site in memory uncompressed, and `--store-html` kept it in
memory and on disk at once.

## Decision

`SITE_CONTENT` holds zstd-compressed bytes and is private behind the `site_content_*` functions.
`--store-html` selects `BuildMode::Disk`, and the request handler reads from the output
directory.

## Alternatives

- Render a page when it is requested: the largest change. It would end near the memory use that
  `--store-html` already reaches. It stays open as the rest of PERF-016.

## Consequences

- Callers never see whether the bytes are compressed.
- Startup pays for compression on very large sites.
- Upstream keeps `SITE_CONTENT` public and uncompressed and still has `BuildMode::Both`, so every
  upstream change to serve needs adapting.

## Evidence

`docs/performance/OPTIMIZATIONS.md`, section PERF-016, and
`components/site/tests/serve_modes.rs`.
