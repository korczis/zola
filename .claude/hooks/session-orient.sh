#!/usr/bin/env bash
# SessionStart hook: print where the repository currently stands.
#
# `.claude/README.md` says this directory exists so that a session starts
# oriented instead of guessing. This is the cheapest possible version of that:
# branch, cleanliness, whether the hooks are on, what the ratchets are
# tolerating, and what performance work is open.
#
# Everything here is read-only and degrades to silence. A session must never
# fail to start because an orientation script did.
set -uo pipefail

cd "$(git rev-parse --show-toplevel 2>/dev/null || echo .)" || exit 0

echo "## Repository state"
echo
printf 'branch    %s\n' "$(git branch --show-current 2>/dev/null || echo '(detached)')"
printf 'worktree  %s\n' \
  "$(if [ -n "$(git status --porcelain 2>/dev/null)" ]; then echo dirty; else echo clean; fi)"
printf 'hooks     %s\n' \
  "$(if [ "$(git config core.hooksPath 2>/dev/null)" = ".githooks" ]; then
       echo "enabled"
     else
       echo "not enabled (scripts/dev.sh hooks install)"
     fi)"

if python3 -c 'import sys, tomllib' >/dev/null 2>&1; then
  echo
  echo "### Doctrine"
  echo
  echo '```'
  scripts/dev.sh doctrine check --tier pre-commit 2>&1 | sed '/^$/d' || true
  echo '```'

  debt="$(scripts/dev.sh doctrine debt 2>/dev/null | tail -3)"
  if [ -n "$debt" ]; then
    echo
    printf '%s\n' "$debt"
  fi

  echo
  echo "### Open PERF items"
  echo
  python3 scripts/dev/perf_index.py open 2>/dev/null | head -12 || echo "(unavailable)"
fi

echo
echo "Rules: AGENTS.md · layout: CLAUDE.md · procedures: .claude/workflows/"
exit 0
