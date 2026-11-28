#!/usr/bin/env bash
# Restore executable bits on every script that must run on Linux/macOS.
# Windows checkouts and archive transfers often drop them; Git for Windows commits files as 100644.
# Usage: bash scripts/fix_permissions.sh            (working tree)
#        bash scripts/fix_permissions.sh --git-index (also record +x in the Git index before committing)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
list_executables() {
  { find . -path ./_to_delete -prune -o -path ./.git -prune -o -type f \( -name '*.sh' -o -name gradlew \) -print
    find scripts tests .claude/skills -type f -name '*.py' -path '*scripts*' -print 2>/dev/null || true
    find tests -type f -name 'test_*.py' -print 2>/dev/null || true; } | sed 's|^\./||' | sort -u
}
n=0
while IFS= read -r f; do
  chmod +x "$f"; n=$((n+1))
  if [ "${1:-}" = "--git-index" ] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    git ls-files --error-unmatch "$f" >/dev/null 2>&1 && git update-index --chmod=+x "$f"
  fi
done < <(list_executables)
echo "executable bit set on $n file(s)"
