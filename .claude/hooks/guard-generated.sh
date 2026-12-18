#!/usr/bin/env bash
# PreToolUse hook: refuse to edit a generated document.
#
# `CLAUDE.md` and `AGENTS.md` both say not to hand-edit generated output, and
# `scripts/dev.sh generate --check` catches it at commit time. This catches it
# at the moment it happens instead, when the fix is still one command and the
# reason is still in view.
#
# The GEN pillar is the same rule; this hook is not a second policy, it is the
# earlier of two places the one policy is applied.
#
# Self-test: bash guard-generated.sh --self-test

set -euo pipefail

# Paths written by a generator. Kept in step with the table in .claude/README.md.
is_generated() {
  case "$1" in
    */docs/architecture/COMPONENTS.md|docs/architecture/COMPONENTS.md) return 0 ;;
    */docs/performance/STATUS.md|docs/performance/STATUS.md)           return 0 ;;
    */docs/papers/INDEX.md|docs/papers/INDEX.md)                       return 0 ;;
    */docs/doctrine/INDEX.md|docs/doctrine/INDEX.md)                   return 0 ;;
    */docs/papers/*/figures/*.svg|docs/papers/*/figures/*.svg)         return 0 ;;
    */completions/*|completions/*)                                     return 0 ;;
    *.1|*/man/*)                                                       return 0 ;;
  esac
  return 1
}

# Which command rewrites it, so the refusal is actionable rather than a wall.
regenerator() {
  case "$1" in
    *COMPONENTS.md) echo "edit the crate manifests or scripts/dev/components.toml, then: scripts/dev.sh generate" ;;
    *STATUS.md)     echo "edit docs/performance/HOTSPOTS.md or OPTIMIZATIONS.md, then: scripts/dev.sh generate" ;;
    *papers/INDEX.md) echo "edit the paper's metadata.toml, then: scripts/dev.sh generate" ;;
    *doctrine/INDEX.md) echo "edit scripts/dev/doctrine.toml or the policy document, then: scripts/dev.sh generate" ;;
    *.svg)          echo "edit the paper's figures.toml, then: scripts/dev.sh papers figures <paper-dir>" ;;
    *)              echo "this is produced by the build from src/cli.rs; edit that instead" ;;
  esac
}

if [ "${1:-}" = "--self-test" ]; then
  failures=0
  expect() { # expect <block|allow> <path>
    if is_generated "$2"; then got=block; else got=allow; fi
    if [ "$got" != "$1" ]; then
      printf 'FAIL: expected %s, got %s: %s\n' "$1" "$got" "$2" >&2
      failures=$((failures + 1))
    fi
  }
  expect block "docs/architecture/COMPONENTS.md"
  expect block "/repo/docs/architecture/COMPONENTS.md"
  expect block "/repo/docs/performance/STATUS.md"
  expect block "/repo/docs/doctrine/INDEX.md"
  expect block "/repo/docs/papers/zperf-001/figures/build.svg"
  # Sources, not output.
  expect allow "/repo/docs/performance/HOTSPOTS.md"
  expect allow "/repo/docs/performance/OPTIMIZATIONS.md"
  expect allow "/repo/docs/architecture/decisions/0001-x.md"
  expect allow "/repo/docs/doctrine/SEC-security.md"
  expect allow "/repo/scripts/dev/doctrine.toml"
  expect allow "/repo/components/site/src/lib.rs"
  if [ "$failures" -gt 0 ]; then
    printf 'guard-generated: self-test FAILED (%d)\n' "$failures" >&2
    exit 1
  fi
  printf 'guard-generated: self-test OK\n'
  exit 0
fi

INPUT=$(cat)
PATH_ARG=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // ""')

if [ -n "$PATH_ARG" ] && is_generated "$PATH_ARG"; then
  REASON="$PATH_ARG is generated — editing it by hand is destroyed by the next generator run, and CI fails on the drift. Instead: $(regenerator "$PATH_ARG"). Rule: docs/doctrine/GEN-generated-integrity.md. Hook: .claude/hooks/guard-generated.sh."
  jq -n --arg reason "$REASON" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: $reason
    }
  }'
fi

exit 0
