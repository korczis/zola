#!/usr/bin/env bash
# PreToolUse hook: refuse three shell commands this repository has rules about.
#
#   1. `--no-verify` — banned by AGENTS.md. The objection is not that a check
#      gets skipped; it is that it gets skipped invisibly. The doctrine bypass
#      does the same job and leaves a record.
#   2. wholesale snapshot acceptance (`cargo insta accept`, `--accept`) —
#      AGENTS.md: review snapshot changes, never accept them to make a run green.
#   3. `scripts/dev.sh doctrine --update` with no other work in the command —
#      banking a ratchet win is deliberate, and doing it to silence a failure is
#      the one thing the ratchet exists to prevent.
#
# Each refusal names the alternative. A guard that only says no gets worked
# around; one that says what to do instead gets followed.
#
# Self-test: bash guard-bash.sh --self-test

set -euo pipefail

# Drop `-m "…"` / `--message=…` arguments before matching. A commit message that
# talks about `--no-verify` is not a use of it, and a guard that fires on a
# mention is a guard people learn to dismiss. Wrappers that can execute the
# quoted text — `bash -c "…"`, `eval` — are deliberately left intact.
strip_messages() {
  sed -E \
    -e 's/(^|[[:space:]])(-m|--message)[[:space:]]+"[^"]*"/\1/g' \
    -e "s/(^|[[:space:]])(-m|--message)[[:space:]]+'[^']*'/\1/g" \
    -e 's/(^|[[:space:]])--message="[^"]*"/\1/g' \
    <<<"$1"
}

verdict() { # verdict <command> -> prints a rule id, or nothing
  local cmd
  cmd=$(strip_messages "$1")
  if grep -qE '(^|[^A-Za-z0-9-])--no-verify([^A-Za-z0-9_-]|$)' <<<"$cmd"; then
    echo NO_VERIFY
    return
  fi
  if grep -qE 'insta[[:space:]]+accept|cargo[[:space:]]+insta[[:space:]].*--accept|INSTA_UPDATE=(always|force)' <<<"$cmd"; then
    echo SNAPSHOT_ACCEPT
    return
  fi
  if grep -qE 'doctrine[[:space:]]+(--update|update)([^A-Za-z0-9_-]|$)' <<<"$cmd"; then
    echo RATCHET_UPDATE
    return
  fi
}

reason_for() {
  case "$1" in
    NO_VERIFY)
      echo 'AGENTS.md bans --no-verify: it skips every hook and leaves no trace, so six months later nobody can tell it happened. If a doctrine pillar is genuinely wrong for this commit, use the recorded bypass instead: ZOLA_DOCTRINE_BYPASS=<ID> ZOLA_BYPASS_REASON="why" git commit ... — see docs/doctrine/README.md.' ;;
    SNAPSHOT_ACCEPT)
      echo 'AGENTS.md: review snapshot changes with `cargo insta review`; never accept them wholesale to make a run green. A snapshot diff is the test telling you the output changed — read it before agreeing.' ;;
    RATCHET_UPDATE)
      echo 'Banking a ratchet win is deliberate, and running it to silence a failing gate is exactly what the ratchet prevents. Fix the finding in its own commit first (scripts/dev.sh doctrine debt lists them), then re-record. If you have genuinely fixed one, say so and run it again — this guard is advisory and the user can approve it.' ;;
  esac
}

if [ "${1:-}" = "--self-test" ]; then
  failures=0
  expect() { # expect <rule-or-empty> <command>
    local got
    got=$(verdict "$2")
    if [ "$got" != "$1" ]; then
      printf 'FAIL: expected [%s], got [%s]: %s\n' "$1" "$got" "$2" >&2
      failures=$((failures + 1))
    fi
  }
  expect NO_VERIFY 'git commit --no-verify -m x'
  expect NO_VERIFY 'git push --no-verify'
  expect SNAPSHOT_ACCEPT 'cargo insta accept'
  expect SNAPSHOT_ACCEPT 'cargo insta test --accept'
  expect SNAPSHOT_ACCEPT 'INSTA_UPDATE=always cargo test'
  expect RATCHET_UPDATE 'scripts/dev.sh doctrine --update'
  # Legitimate neighbours that must not be caught.
  expect '' 'git commit -m "mention --no-verify in the message"'
  expect '' 'cargo insta review'
  expect '' 'scripts/dev.sh doctrine check --changed'
  expect '' 'scripts/dev.sh doctrine debt'
  expect '' 'scripts/dev.sh quality'
  expect '' 'git status --porcelain'
  if [ "$failures" -gt 0 ]; then
    printf 'guard-bash: self-test FAILED (%d)\n' "$failures" >&2
    exit 1
  fi
  printf 'guard-bash: self-test OK\n'
  exit 0
fi

INPUT=$(cat)
COMMAND=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // ""')
RULE=$(verdict "$COMMAND")

if [ -n "$RULE" ]; then
  # `ask` rather than `deny`: every one of these is legitimate occasionally, and
  # the user is the right person to decide. What the hook guarantees is that it
  # is never done silently.
  jq -n --arg reason "$(reason_for "$RULE") Hook: .claude/hooks/guard-bash.sh." '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "ask",
      permissionDecisionReason: $reason
    }
  }'
fi

exit 0
