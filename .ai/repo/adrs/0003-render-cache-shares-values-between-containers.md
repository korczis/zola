---
schema: adr/v1
id: adr-0003
kind: adr
title: "The render cache shares page values instead of serializing them into each container"
status: proposed
date: 2026-12-18
tags:
  - memory
  - rendering
related:
  - file:components/render/src/cache.rs
provenance:
  origin: extracted
  derived_from:
    - commit:98b6170d
    - file:docs/performance/OPTIMIZATIONS.md
---

# 3. The render cache shares page values instead of serializing them into each container

## Context

`Value::from_serializable` walks a structure through serde and rebuilds every `Value` it meets.
Passing a section or a taxonomy term with its pages inside therefore copied each page once per
container it belonged to.

## Decision

A container is serialized with an empty placeholder for its children. `replace_entry` then puts
the existing `Arc`-backed values in their place.

## Alternatives

- Running the old pass in parallel (PERF-005b): the same copies on more threads. It was dropped
  once the phase became cheap.

## Consequences

- A container field that holds already built values must use the placeholder, never
  `from_serializable` with the children inside.
- Replacing an existing key keeps its position, which relies on `preserve_order` (adr-0002).

## Evidence

`docs/performance/OPTIMIZATIONS.md`, section PERF-005a, holds the measurements.
