---
id: project.generated-files-come-from-generators
version: 1
kind: rule
title: "A generated file is changed through its generator"
description: "Generated documents, man pages and completions are never edited by hand."
statement: "Edit the source of a generated file, run scripts/dev.sh generate, and commit both together."
status: active
class: blocking
depends_on: []
tags: [generated]
---

# Rationale

`.claude/README.md` lists each generated file with its source, and
`docs/doctrine/GEN-generated-integrity.md` has the reasons.

# Verification

```sh
scripts/dev.sh generate --check
```
