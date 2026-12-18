---
schema: adr/v1
id: adr-0008
kind: adr
title: "A rule becomes doctrine only when a checker can fail it"
status: proposed
date: 2026-12-18
tags:
  - governance
  - tooling
related:
  - file:docs/doctrine/README.md
  - file:scripts/dev/doctrine.py
  - file:scripts/dev/doctrine.toml
  - file:.github/workflows/engineering.yml
provenance:
  origin: extracted
  derived_from:
    - file:docs/doctrine/README.md
    - file:scripts/dev/doctrine.toml
---

# 8. A rule becomes doctrine only when a checker can fail it

## Context

Rules written only as prose drifted away from the code, and nobody could tell which of them were
enforced.

## Decision

`scripts/dev/doctrine.toml` registers each pillar with its checker, and `doctrine self-test`
fails when the checker does not exist. Checks that only read files run at commit, and checks that
compile run at push. Older findings sit in a baseline that may only shrink. A bypass needs a
reason and is recorded in a tracked ledger.

## Alternatives

- Prose reviewed by people: the state before, with no signal when it drifted.
- No bypass at all: people would use `--no-verify`, which leaves no trace.

## Consequences

- A rule without a checker stays guidance in `AGENTS.md`.
- The git hooks are opt-in, so for anyone who has not installed them CI is the first enforcement.
- The project rules in `.ai/repo/rules/project/` point to these pillars and do not replace them.

## Evidence

`docs/doctrine/INDEX.md` is the generated list of pillars and where each one runs.
