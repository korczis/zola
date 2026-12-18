# Working with doctrine

The procedure behind `/doctrine`. The rules themselves are in `docs/doctrine/`;
this is how to run them, how to respond when one fails, and how to add one
without making the system worse.

## What a pillar is

A named engineering rule with a checker that can fail. Four parts, all required:

| Part | Where |
| ---- | ----- |
| the rule, and why | `docs/doctrine/<ID>-<slug>.md` |
| the checker | a function in `scripts/dev/doctrine.py` |
| the registration | `scripts/dev/doctrine.toml` |
| the row in the matrix | `docs/doctrine/INDEX.md`, generated |

`scripts/dev.sh doctrine self-test` fails if a registry entry names a checker
that does not exist, and `scripts/dev.sh test-tooling` fails if a policy
document under `docs/doctrine/` belongs to no registered pillar. Both directions
are closed on purpose.

## Running them

```bash
scripts/dev.sh doctrine check --changed          # what the pre-commit hook runs
scripts/dev.sh doctrine check                    # everything
scripts/dev.sh doctrine check --tier pre-push    # the expensive tier
scripts/dev.sh doctrine check --pillar SEC       # one of them
```

`--changed` intersects each pillar's declared scope with the staged files, so an
unrelated commit pays almost nothing. The commit-time tier is under a second
because none of its checkers compile anything.

## When one fails

**Read the policy first.** `scripts/dev.sh doctrine explain <ID>` prints the
document, which states why the rule exists — usually with the specific thing
that went wrong to produce it. Arguing with a rule before reading its reason
wastes the reason.

Then, in order of preference:

1. **Fix the finding.** Normally small. This is the expected path.
2. **Suppress it at the site, with the reason.** Only `SEC` supports this:
   `// SEC:<RULE>_OK — why`. An accepted risk that is one grep away is
   auditable; a deleted check is not.
3. **Bypass, recorded.**
   ```bash
   ZOLA_DOCTRINE_BYPASS=<ID> ZOLA_BYPASS_REASON="why" git commit ...
   ```
   Refused without a reason. Recorded in `.claude/audit/bypass.jsonl`, which is
   committed.

`--no-verify` is none of these. It skips every hook and leaves no trace, which
is the one property that makes the difference: the problem is not that a check
was skipped, it is that nobody can later tell it was.

## Working the recorded debt

`SAFE` and `SEC` are ratchets. Findings that predate the pillar sit in
`scripts/dev/doctrine-baseline.json`; the gate stops the list growing, and does
nothing about its current contents.

```bash
scripts/dev.sh doctrine debt
```

Treat that output as a backlog, because it is one. To work an item:

1. Fix it in **its own commit**. Several of the recorded `SEC` findings change
   observable behaviour when fixed — adding a timeout turns a build that used to
   hang into one that fails — so each needs a `CHANGELOG.md` entry and the
   normal risk gates.
2. Re-record: `scripts/dev.sh doctrine --update`.
3. Check the diff of the baseline file. It should show exactly the one item.

**Never run `--update` to clear a failing gate.** A ratchet whose baseline
tracks whatever the tree happens to contain is not a ratchet.

## Adding a pillar

The bar is deliberately high, and it is one question: *can a machine decide
this?*

If no, the rule goes in `AGENTS.md` as guidance. That is not a lesser place —
"measure before optimising" and "do not weaken an assertion" both live there and
matter more than several pillars. It is just honest about which rules can be
enforced and which rely on judgement.

If yes:

1. Write the checker in `scripts/dev/doctrine.py`, returning a `Result` with
   findings that name a file and a line.
2. **Run it against the current tree before registering it.** If it finds
   existing violations, decide deliberately: fix them, or ratchet them into
   `doctrine-baseline.json` and say so in the policy document. Do not register a
   pillar that fails on the tree it is being added to.
3. Add the registry entry, with a `tier` matched to its cost — anything that
   compiles is `pre-push` at the earliest.
4. Write `docs/doctrine/<ID>-<slug>.md`: the rule, why it exists, banned and
   safe patterns, how to accept a finding, what the recorded debt is.
5. Add tests to `scripts/dev/tests/run.sh` — a fixture that fails and a fixture
   that passes, at minimum. Automation that gates commits is production code.
6. `scripts/dev.sh generate` and `scripts/dev.sh test-tooling`.

## The failure mode this is built against

A doctrine that grows faster than its enforcement. The end state is a long list
of impressive-sounding rules where nobody can tell which are checked, which are
aspirational and which have been quietly broken for a year — at which point the
list has negative value, because it is consulted instead of the code.

The evidence that this is not hypothetical is in this repository: `AGENTS.md`
required a soundness comment on every `unsafe` from the day it was written, and
when the `SAFE` checker was finally written, the only file using `unsafe` had
none. Nobody decided to skip them. The rule just had no way to be noticed.

Eight pillars is not a target to grow past. Every addition should be able to
answer what it caught that review did not.
