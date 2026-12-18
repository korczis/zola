# DOCI — Documentation Impact

**Tier**: `advisory` — reports, never blocks · **Checker**: `doc_impact` → `scripts/dev/impact.py --strict`
**Bypass**: not needed; it cannot fail a run

## The rule

The documents that describe the behaviour behind a changed path get
acknowledged. `scripts/dev.sh impact` lists them, along with the risk class of
the change and the gates that class requires.

Acknowledging is not the same as editing. A refactor under
`components/config/` may need no documentation at all. Saying so is fine;
ignoring the list is not.

## Why this one is advisory

Every other pillar answers a question with one correct answer: does this crate
depend on that one, does this file have a `SAFETY` comment, do these bytes
match. "Does this change need a documentation update" does not have one. A gate
that blocks on it would be wrong often enough that people would learn to bypass
it — and a pillar people route around costs more than it collects, because it
teaches the habit of bypassing on the ones that are not advisory.

So it reports. `--strict` mode exists and is used in `quality-full` and in the
risk table, where a HIGH-risk change with no test edit is a real failure; but
the doctrine tier stays advisory on purpose.

## What it reports

* which components a change touches, and their dependents;
* the risk class — LOW / MEDIUM / HIGH / CRITICAL — and the gates it requires;
* the documents that describe the changed behaviour;
* side effects, such as `src/cli.rs` regenerating man pages and completions.

## Running it

```bash
scripts/dev.sh impact
scripts/dev.sh impact --strict          # fails a HIGH change with no test edit
scripts/dev.sh doctrine check --pillar DOCI
```
