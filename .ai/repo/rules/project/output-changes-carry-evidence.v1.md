---
id: project.output-changes-carry-evidence
version: 1
kind: rule
title: "A change to the output path carries a byte comparison"
description: "Output bytes are part of the product, so a change that can move them says whether it did."
statement: "When a change touches code that produces output, record a comparison against the merge base, and explain every byte that moved."
status: active
class: blocking
depends_on: []
tags: [output]
---

# Rationale

Users publish the bytes Zola writes. The scope and the reasons are in
`docs/doctrine/OUT-output-equivalence.md`.

# Verification

```sh
scripts/dev.sh equiv record
scripts/dev.sh equiv compare
scripts/dev.sh equiv status
```

The `OUT` pillar runs the last one at push and in `quality-full`.
