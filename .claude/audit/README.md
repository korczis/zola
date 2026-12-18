# `.claude/audit/` — the bypass ledger

`bypass.jsonl` records every time a doctrine pillar was deliberately skipped.
One JSON object per line: when, which pillar, the stated reason, the branch, the
commit and the user.

It is committed. That is the entire mechanism.

## Why a ledger and not a prohibition

An escape hatch nobody can use does not make the rule stronger. It makes people
reach for `--no-verify`, which skips *everything* and leaves no trace — so the
strict version of the rule produces a weaker outcome than the permissive one.

So the bypass is available and costs one sentence:

```bash
ZOLA_DOCTRINE_BYPASS=SEC ZOLA_BYPASS_REASON="vendored fixture, not a credential" \
  git commit -m "..."
```

A bypass without a reason is refused outright. A bypass with one is granted, and
appended here.

The value is retrospective. Six months on, "why is this check off" has an
answer, and a pillar that shows up in this file every week is a pillar that is
wrong — either too broad, or guarding something the repository has stopped
caring about. Reading this file is how you find that out; without it, the same
information exists only as a habit nobody can see.

## Reading it

```bash
jq -r '"\(.at)  \(.pillar)  \(.branch)  \(.reason)"' .claude/audit/bypass.jsonl
jq -r .pillar .claude/audit/bypass.jsonl | sort | uniq -c | sort -rn
```

## What is not here

`--no-verify` is invisible to this ledger, by construction — it disables the
hook before any of this code runs. `AGENTS.md` bans it for that reason, and the
ban is a convention, not a mechanism. If it ever needs to be a mechanism, the
place is a server-side check, not another local hook.
