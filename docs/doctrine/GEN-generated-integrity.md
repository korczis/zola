# GEN — Generated Integrity

**Tier**: `pre-commit` · **Checker**: `generated` → the three generators in `--check` mode
**Bypass**: none

## The rule

A generated document is rewritten by its generator and never edited by hand.
Edit the source, regenerate, commit both.

| Generated | Source | Generator |
| --------- | ------ | --------- |
| `docs/architecture/COMPONENTS.md` | crate manifests + `scripts/dev/components.toml` | `scripts/dev/repo_map.py` |
| `docs/performance/STATUS.md` | `HOTSPOTS.md`, `OPTIMIZATIONS.md` | `scripts/dev/perf_index.py` |
| `docs/papers/INDEX.md` | each paper's `metadata.toml` | `scripts/papers/papers.py` |
| `docs/doctrine/INDEX.md` | `scripts/dev/doctrine.toml` + the policy documents | `scripts/dev/doctrine.py` |
| `docs/papers/*/figures/*.svg` | `figures.toml` + benchmark artifacts | `scripts/papers/figures.py` |
| man pages, shell completions | `src/cli.rs` | `build.rs`, at build time |

Each carries a do-not-edit banner on its first line, and the tooling tests check
that the banner is still there.

## Why

A hand-edited generated file is worse than a stale one. It looks authoritative,
survives review, and is silently destroyed the next time anybody runs the
generator — taking whatever was true in the edit with it. The failure is not
noisy; it is a fact that quietly stops being recorded.

The `--check` mode exists so this is caught at commit time rather than as a
surprising diff three commits later.

## How it is checked

Every generator can render its output to a string and compare it to what is on
disk. A mismatch fails with the exact command to run:

```
docs/architecture/COMPONENTS.md is out of date.
    Run:
        scripts/dev.sh generate
```

## Running it

```bash
scripts/dev.sh generate           # rewrite everything
scripts/dev.sh generate --check   # what CI runs
scripts/dev.sh doctrine check --pillar GEN
```
