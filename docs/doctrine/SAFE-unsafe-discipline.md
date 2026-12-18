# SAFE — Unsafe Discipline

**Tier**: `pre-commit` (ratcheted) · **Checker**: `unsafe_discipline` in `scripts/dev/doctrine.py`
**Bypass**: none

## The rule

Every `unsafe` in `components/` and `src/` carries a `// SAFETY:` comment that
states why it is sound, and the number of `unsafe` sites per file is a ratchet:
it may not grow, and a file that had none may not acquire one silently.

## Why

`AGENTS.md` has said this since it was written:

> There is effectively none. Do not introduce any without a comment that proves
> soundness and a measurement that shows it is worth it.

Nothing checked it. When this pillar was implemented, the one file in the
workspace that uses `unsafe` — `src/alloc_stats.rs`, the counting global
allocator behind `--features alloc-stats` — had nine `unsafe` sites and zero
`SAFETY` comments. Not because anybody decided to skip them: because a rule
nobody runs is a rule nobody notices breaking.

That is the argument for the whole `docs/doctrine/` directory in one file.

## What counts as justified

A `SAFETY` comment qualifies if it is:

* in the contiguous run of comment or attribute lines directly above the item —
  this is how a multi-line justification attaches to an `unsafe impl` or an
  `unsafe fn`; or
* within the preceding twelve lines inside the same item — this is how an
  `unsafe` block inherits the justification written for the `unsafe fn` that
  encloses it.

Both forms are idiomatic Rust, and accepting only one of them would push people
toward writing the comment where the checker looks rather than where a reader
does.

## Banned

```rust
unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
    unsafe { System.dealloc(ptr, layout) }      // no justification anywhere
}
```

## Safe

```rust
// SAFETY: the caller guarantees `ptr` came from this allocator under `layout`.
// Every pointer this allocator hands out came from `System`, so returning it to
// `System` under the same layout is the matching operation.
unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
    LIVE.fetch_sub(layout.size() as u64, Ordering::Relaxed);
    unsafe { System.dealloc(ptr, layout) }
}
```

## The ratchet

`scripts/dev/doctrine-baseline.json` records the count per file. Adding an
`unsafe` to a file that had none fails; so does raising the count in a file that
already had some. Lowering it also fails, and asks you to bank the win:

```bash
scripts/dev.sh doctrine --update
```

The number is allowed to go down, and only deliberately — the same rule the
clippy ratchet uses, for the same reason: a count that drifts in both directions
without anybody noticing is not a baseline.

`AGENTS.md` also requires a *measurement* showing the `unsafe` is worth it. That
half is not machine-checkable and stays a review question.

## Running it

```bash
scripts/dev.sh doctrine check --pillar SAFE
```
