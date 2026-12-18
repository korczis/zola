---
description: Run, explain or audit the machine-checked engineering rules
argument-hint: "[check | explain <ID> | debt | list] "
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

Work the doctrine pillars: $ARGUMENTS

* no argument or `check` → `scripts/dev.sh doctrine check --changed`
* `all` → `scripts/dev.sh doctrine check`
* `explain <ID>` → `scripts/dev.sh doctrine explain <ID>`
* `debt` → `scripts/dev.sh doctrine debt`
* `list` → `scripts/dev.sh doctrine list`

## Reporting

Report each pillar with its real outcome. A pillar you did not run is reported
as "not run", never as passing — a skipped checker (clippy missing, python too
old) is a skip, and saying so is the whole point.

## When a pillar fails

1. Run `scripts/dev.sh doctrine explain <ID>` and read it before arguing with
   the rule. Every policy document states why the rule exists, usually with the
   incident that produced it.
2. Fix the finding. That is the normal path and it is usually small.
3. If the rule is genuinely wrong for this change, do not reach for
   `--no-verify`. Use the recorded bypass, and put the reason in it:

   ```bash
   ZOLA_DOCTRINE_BYPASS=<ID> ZOLA_BYPASS_REASON="why" git commit ...
   ```

   Do not run this on the user's behalf without saying what you are bypassing
   and why. A bypass is a judgement call about a rule the repository chose, and
   that call is the user's.

## The ratchets

`SAFE` and `SEC` grandfather the findings that predate them. `doctrine debt`
prints the list. Two things follow:

* A finding in that list is **real**, not waived. Fixing one is a normal task.
* Fixing one is its **own commit** — several of them change observable
  behaviour, which needs a `CHANGELOG.md` entry. Then bank it with
  `scripts/dev.sh doctrine --update`.

Never run `doctrine --update` to make a red gate green. That inverts the entire
mechanism: the baseline would start recording whatever the tree happens to
contain instead of what the repository has agreed to tolerate.

## Adding a pillar

Only with a checker. `scripts/dev/doctrine.py` implements them,
`scripts/dev/doctrine.toml` registers them, `docs/doctrine/<ID>-<slug>.md`
states the rule, and `scripts/dev.sh generate` rewrites the index. If you cannot
write the checker, the rule belongs in `AGENTS.md` as guidance instead.

Full procedure: `.claude/workflows/doctrine.md`. Matrix: `docs/doctrine/INDEX.md`.
