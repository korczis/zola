---
id: project.performance-claims-are-measured
version: 1
kind: rule
title: "A performance claim has a reproducible measurement"
description: "Speed and memory claims rest on interleaved release builds, and rejected experiments are recorded."
statement: "Claim a performance effect only with an interleaved release-build comparison that reports time and peak memory, and record the result even when it is negative."
status: active
class: blocking
depends_on: []
tags: [performance]
---

# Rationale

Several obvious optimisations measured slower here. The method is in
`.claude/workflows/performance.md`, and the rejected attempts are in
`docs/performance/OPTIMIZATIONS.md`.

# Verification

```sh
scripts/dev.sh perf-index
scripts/dev.sh papers validate
```

Both check that a closed item or a published number has its evidence. A reviewer judges whether
the measurement supports the claim.
