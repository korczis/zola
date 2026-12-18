---
id: project.template-visible-order-is-stable
version: 1
kind: rule
title: "Whatever a template iterates has a stable order"
description: "No hash container reaches a template without an explicit order."
statement: "Sort anything collected by iterating a hash map or set before a template can see it, and add a test that fails without the sort."
status: active
class: blocking
depends_on: []
tags: [output, determinism]
---

# Rationale

Two builds by one binary must write the same bytes. The decision is adr-0002.

# Verification

```sh
cargo test -p render stable_order
cargo test -p content order
```

No checker finds a new unordered path by itself. `scripts/dev.sh equiv` reports files that differ
between two builds of one tree, and a reviewer covers the rest.
