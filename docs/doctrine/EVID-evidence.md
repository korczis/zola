# EVID — Evidence

**Tier**: `pre-commit` · **Checker**: `evidence` → `perf_index.py check` + `papers.py validate`
**Bypass**: none

## The rule

A claim resolves to the artifact that produced it.

* A `PERF-*` backlog item closes by citing what delivered it: a `**Commit.**`
  line, or an `**Upstream.**` line naming the dependency release that fixed it.
* A reference to a `PERF-*` id resolves to an item that exists.
* A completed entry names an item that was actually defined.
* A number in a paper is declared once in that paper's `data/measurements.toml`
  and validated against the artifact it came from — never retyped by hand into
  the prose, a figure and a social post.

## Why

`AGENTS.md` puts it plainly: a performance claim without a reproducible
measurement is not admissible, and a gate you did not run is reported as "not
run", never as passing. Both are cultural rules, and cultural rules decay in
exactly one way — the claim outlives the evidence, and by the time anybody
checks, the artifact is gone and the number is folklore.

The rule about not retyping a number is the specific lesson from
`.claude/workflows/publication.md`: the moment the same benchmark figure exists
in three files, two of them are eventually wrong and there is no way to tell
which.

## What the checkers catch

| Failure | Message |
| ------- | ------- |
| item marked done with no evidence | `cites neither **Commit.** nor **Upstream.**` |
| reference to an undefined item | `<id> is referenced by docs/performance/NOTES.md but is not defined in HOTSPOTS.md` |
| completion for an item that was never defined | `no such item is defined` |
| paper number that does not match its artifact | reported by `papers validate` |

Rejected experiments are a legitimate closure and need no completion entry —
`docs/performance/OPTIMIZATIONS.md` is append-only and deliberately includes
what did not work. A negative result is a result.

## Running it

```bash
scripts/dev.sh perf-index
scripts/dev.sh papers validate
scripts/dev.sh doctrine check --pillar EVID
```
