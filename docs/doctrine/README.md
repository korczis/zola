# Doctrine

A pillar is an engineering rule with a checker that can fail. This directory
holds one document per pillar; `INDEX.md` beside it is the generated
enforcement matrix, and `scripts/dev/doctrine.toml` is the registry the
generator reads.

```bash
scripts/dev.sh doctrine list             # what exists, and where each one runs
scripts/dev.sh doctrine check            # run every checker
scripts/dev.sh doctrine check --changed  # only the pillars your change touches
scripts/dev.sh doctrine explain SEC      # print a policy document
scripts/dev.sh doctrine debt             # what the ratchets currently tolerate
```

## Why this exists as machinery and not as prose

`AGENTS.md` has always said `unsafe` needs a comment proving soundness. Nothing
checked it, and the one file that uses `unsafe` had none — for as long as the
rule had existed. That is the failure mode this directory is built against: a
written rule with no checker is not a weaker rule, it is an unknown one,
because nobody can tell whether it holds.

So the registry enforces a shape. Every pillar declares a policy document, a
checker, a tier and a bypass. `scripts/dev.sh doctrine check --self-test` fails
when a registry entry names a checker that does not exist, and the tooling
tests fail when a policy document is missing. A pillar cannot be added by
writing prose about it.

The corollary matters as much: **this table is short on purpose**. A doctrine
that grows faster than its enforcement produces exactly the state it was meant
to prevent — a long list of rules where nobody knows which ones are real.

## Tiers

| Tier | Where | Budget |
| ---- | ----- | ------ |
| `pre-commit` | `.githooks/pre-commit` | under a second — these checkers only read files |
| `pre-push` | `.githooks/pre-push` | minutes — may run clippy or a release build |
| `ci` | `.github/workflows/engineering.yml` | whatever it takes |
| `advisory` | reports, never blocks | seconds |

The split is the whole design. A commit hook that takes a minute gets bypassed,
and a bypassed hook enforces nothing, so no checker in the commit-time tier is
allowed to invoke a compiler.

The budget is per tier, not per hook: `.githooks/pre-commit` also runs
`scripts/dev.sh check`, which does type-check the workspace, and that predates
this directory. The rule here constrains what doctrine adds to it — a pillar may
not make commit time worse.

## Ratchets

Two pillars — `SAFE` and `SEC` — carry a baseline in
`scripts/dev/doctrine-baseline.json`. Findings that existed when the pillar
landed are recorded there rather than deleted or declared acceptable; the gate
guarantees only that the list does not grow.

This is deliberate, and it is the honest version of "we enforce security". The
five `SEC` findings recorded today are real: two HTTP clients with no timeout
and three unbounded response reads. Fixing any of them changes observable
behaviour — a build that used to hang would start failing — so each is its own
commit with its own `CHANGELOG.md` entry, not a side effect of installing a
linter.

```bash
scripts/dev.sh doctrine debt        # read the list
# fix one, in its own commit, then:
scripts/dev.sh doctrine --update    # bank the win
```

A count may only go down. If it falls without being banked, the gate fails and
asks you to record it — the same rule the clippy ratchet has always used.

## Bypassing

```bash
ZOLA_DOCTRINE_BYPASS=SEC ZOLA_BYPASS_REASON="why, in a sentence" git commit ...
```

A bypass without a reason is refused. A granted bypass appends a record to
`.claude/audit/bypass.jsonl`, which is committed.

`--no-verify` is not an alternative. It disables the hook without leaving a
trace, which is why `AGENTS.md` bans it: the problem with a silent bypass is not
that the check was skipped, it is that six months later nobody can tell it was.

## Adding a pillar

1. Write the checker in `scripts/dev/doctrine.py` and give it an id.
2. Add the registry entry to `scripts/dev/doctrine.toml`.
3. Write the policy document here, named `<ID>-<slug>.md`.
4. `scripts/dev.sh generate` to rewrite `INDEX.md`.
5. `scripts/dev.sh test-tooling` — it fails if any of the above is missing.

If you cannot write step 1, the rule belongs in `AGENTS.md` as guidance, not
here as doctrine.
