# LAYR — Crate Layering

**Tier**: `pre-commit` · **Checker**: `layering` → `scripts/dev/repo_map.py check`
**Bypass**: none

## The rule

A crate must not depend on something above it in the layering, and two edges are
forbidden outright:

| Forbidden | Why |
| --------- | --- |
| `content` → `markdown` | `content` stays renderer-agnostic; `site/src/md_render.rs` is the bridge |
| `config` → `content` | configuration is read before any content exists |

The layering itself: `errors` and `console` are leaves; above them `utils` →
`config` → `content` → `render` → (`markdown`, `search`) → `templates` → `site` →
the binary, with `imageproc` and `link_checker` beside `content` on top of
`config`.

## Why

Both forbidden edges are load-bearing rather than aesthetic. `content` →
`markdown` would make the content model depend on one renderer, and the whole
point of `md_render.rs` existing as a separate bridge is that it does not.
`config` → `content` would be a cycle in the build order: configuration is
parsed before the content walk starts.

A dependency cycle anywhere in the workspace is also a failure, independent of
the declared list.

## How it is checked

`scripts/dev/repo_map.py` reads every `components/*/Cargo.toml` and
`scripts/dev/components.toml`, builds the dependency graph, and fails on a
forbidden edge or a cycle — printing the reason recorded in `components.toml`
rather than just the edge, so the failure explains itself.

The same pass generates `docs/architecture/COMPONENTS.md`, which is why a new
component must be described in `components.toml` before the gate passes: an
undocumented crate would silently become an undocumented row.

## Adding or changing an edge

Edit `[invariants].forbidden` in `scripts/dev/components.toml`, with a `reason`.
An invariant with no stated reason is one nobody can evaluate later.

## Running it

```bash
scripts/dev.sh map
scripts/dev.sh doctrine check --pillar LAYR
```
