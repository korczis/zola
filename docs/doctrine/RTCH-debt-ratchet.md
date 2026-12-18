# RTCH — Debt Ratchet

**Tier**: `pre-push` · **Checker**: `ratchet` → `scripts/dev/clippy_gate.py`
**Bypass**: none

## The rule

Recorded lint debt may only decrease, and only when the win is banked
deliberately. `scripts/dev/clippy-baseline.json` holds a count per lint. The
gate fails when a lint is new, when an existing one becomes more frequent — and
when one becomes *less* frequent without the baseline being updated.

## Why the third case

The first two are obvious. The third is the one that makes the mechanism work.

If a reduction silently passed, the baseline would drift upward relative to
reality, and the number would slowly stop meaning anything. Requiring the win to
be banked means the file always states the true current debt, so the day someone
asks "how much clippy debt do we have" the answer is in one place and is
correct.

```bash
scripts/dev.sh clippy --list      # the current debt, by lint
scripts/dev.sh clippy --update    # bank a reduction
```

## Why a ratchet and not `-D warnings`

The workspace has pre-existing warnings. Turning them into errors would mean
either a large mechanical commit nobody can review or a permanently red gate
that everyone learns to ignore. A ratchet gives the property that actually
matters — the debt cannot grow — without either.

The same shape is used by `SAFE` and `SEC` in
`scripts/dev/doctrine-baseline.json`. `scripts/dev.sh doctrine debt` prints all
of it.

## Cost

`cargo clippy --workspace --all-targets`, so this runs at `pre-push`, not at
commit time. It is skipped with an explanation when clippy is not installed —
never silently passed.

## Running it

```bash
scripts/dev.sh clippy --list
scripts/dev.sh doctrine check --pillar RTCH
```
