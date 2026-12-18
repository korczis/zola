---
schema: knowledge/v1
id: dependency-audit-branch-is-not-merged
kind: knowledge
class: fact
title: "A branch with security updates of Cargo.lock is pushed but not merged"
description: "Read before touching Cargo.lock or judging the fork's advisories"
status: candidate
epistemics: observed
date: 2026-12-18
tags:
  - security
  - dependencies
provenance:
  origin: extracted
  derived_from:
    - file:Cargo.lock
    - file:SECURITY.md
relations:
  - type: relates_to
    target: file:Cargo.lock
---

# A branch with security updates of Cargo.lock is pushed but not merged

`origin/fix/audit-rust-python` holds one commit that is not on `master`: `b48bef24` of
2026-12-13. It changes only `Cargo.lock`. Its message says it reduces the crates with RustSec
advisories from 14 to 3. That count was not repeated here.

`Cargo.lock` is also one of the files that conflict with `upstream/master`, so the order of the
two merges matters.
