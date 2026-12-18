---
id: project.recorded-debt-only-shrinks
version: 1
kind: rule
title: "A debt baseline only gets smaller"
description: "The clippy, unsafe and security baselines record old findings and never absorb new ones."
statement: "Fix a new finding instead of adding it to a baseline, and update a baseline only to record a reduction."
status: active
class: blocking
depends_on: []
tags: [debt]
---

# Rationale

The baselines list real findings that are waiting to be fixed. The policies are `RTCH`, `SAFE` and
`SEC` under `docs/doctrine/`.

# Verification

```sh
scripts/dev.sh clippy
scripts/dev.sh doctrine debt
```
