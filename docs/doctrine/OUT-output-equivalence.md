# OUT — Output Equivalence

**Tier**: `pre-push` · **Checker**: `output_equivalence` → `scripts/dev/equiv.py`
**Bypass**: none — but the checker reports, it does not guess

## The rule

If a change touches the code that produces output bytes, there must be a
recorded comparison saying whether the bytes moved. Not a claim that they did
not: a comparison, run on this working tree, that either says *identical* or
lists what changed.

Scope, kept in step with `scripts/dev/doctrine.toml`:

```
components/site/src/        components/render/src/      components/markdown/src/
components/templates/src/   components/content/src/
```

## Why

`AGENTS.md` puts it in the first paragraph: Zola's users run it in CI and
publish the bytes it writes, so output stability and URL stability are part of
the product rather than implementation detail. The risk table already classes
the output queue, the render cache and the pipeline order as CRITICAL and
demands byte-for-byte equivalence for changes to them.

That requirement had no tool. "Byte-for-byte equivalence" was something a
reviewer was supposed to be satisfied about, which in practice means a change is
merged because it looks like it should not affect output. The point of this
pillar is that "should not" and "does not" are different claims, and only one of
them is checkable.

## How the evidence is produced

```bash
scripts/dev.sh equiv record     # build the merge base in a detached worktree
scripts/dev.sh equiv compare    # build this tree, diff every output file
```

`record` adds a `git worktree` at the base ref, builds it `--release`, builds
`test_site` and `test_site_i18n` into temporary directories and stores a sha256
per output file. `compare` does the same for the working tree and diffs the two
manifests. Both artifacts land in `.claude/context/`, which is gitignored:
they describe one working tree at one moment and are worthless to anyone else.

Release builds, because that is what people run, and both fixture sites, because
`test_site_i18n` is the only one that exercises translation output paths.

## What the gate actually checks

`scripts/dev/equiv.py status` — which is what the pillar runs — answers one
question: *is there current evidence for the edits in this tree?*

* No file in scope changed → passes, nothing to prove.
* Files in scope changed and no comparison was recorded → fails, with the two
  commands to run.
* A comparison exists but predates the current edits → fails. Evidence recorded
  before an edit is not evidence about it, so the result stores a fingerprint of
  the content of every in-scope file and `status` recomputes it.
* A current comparison exists → passes, and prints its verdict, whether that
  verdict was *identical* or *these forty files changed*.

That last case is the important one. **A difference is a result, not a
failure.** A change to the markdown renderer is supposed to change output; the
pillar's job is to make sure somebody looked at what moved, not to forbid
movement. What it prevents is the other case — the refactor that was believed
to be output-neutral and was not.

## Nondeterministic output

`record` builds the baseline **twice** and compares the two runs against each
other. A file whose bytes differ between two builds of the same tree does not
depend on the change under test, so it is excluded from the comparison and
listed separately.

That guard is not hypothetical. The first real run of this tool found ten such
files: `test_site_i18n` emits its translation list in a different order on every
build. `CLAUDE.md` states the invariant that forbids this —

> Anything templates iterate must have a stable order […] a `HashMap` anywhere
> on that path makes two runs of the same binary emit different HTML.

— and there is a test for it, `render::cache::tests::taxonomies_serialize_in_a_stable_order`,
which covers taxonomies. Translations are not covered:
`Library.translations` is an `AHashMap<PathBuf, AHashSet<PathBuf>>`
(`components/content/src/library.rs:56`) and `find_translations`
(`library.rs:480`) collects that set into a `Vec` without sorting it.

So a site with translations produces different HTML on every build. That is a
defect in the product, not in this tool, and it is tracked separately — the
point here is that a pillar found on its first run something a documented
invariant, a code review and a targeted test had all missed.

## Cost

Two release builds. This is why the pillar runs at `pre-push` and not at
`pre-commit`: a commit hook with a compiler in it gets bypassed, and a bypassed
hook enforces nothing.

## Running it

```bash
scripts/dev.sh equiv record
scripts/dev.sh equiv compare
scripts/dev.sh doctrine check --pillar OUT   # the gate's own view
scripts/dev.sh equiv clean                   # drop the artifacts
```
