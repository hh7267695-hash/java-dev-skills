#!/usr/bin/env bash
# End-to-end test of install.sh (all --tool modes) in throw-away project directories.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
fail() { echo "FAIL: $*"; exit 1; }
count() { find "$1" -mindepth 1 -maxdepth 1 | wc -l | tr -d ' '; }
N_SKILLS=$(count "$ROOT/.claude/skills"); N_AGENTS=$(count "$ROOT/.claude/agents")
snapshot() { for d in .claude .codex .agents; do (ls -A "$HOME/$d" 2>/dev/null || true) | wc -l; done | tr '\n' ' '; }
BEFORE="$(snapshot)"

# claude mode
mkdir -p "$TMP/c"; echo "# My project" > "$TMP/c/CLAUDE.md"
bash "$ROOT/install.sh" "$TMP/c" --dry-run >/dev/null; [ ! -d "$TMP/c/.claude" ] || fail "dry-run wrote files"
bash "$ROOT/install.sh" "$TMP/c" --with-instructions >/dev/null
[ "$(count "$TMP/c/.claude/skills")" = "$N_SKILLS" ] || fail "claude skills count"
[ "$(count "$TMP/c/.claude/agents")" = "$N_AGENTS" ] || fail "claude agents count"
[ ! -e "$TMP/c/.agents" ] && [ ! -e "$TMP/c/.codex" ] || fail "claude mode created codex dirs"
grep -q "# My project" "$TMP/c/CLAUDE.md" && grep -q java-dev-skills:begin "$TMP/c/CLAUDE.md" || fail "CLAUDE.md merge"
echo local > "$TMP/c/.claude/skills/code-review/LOCAL"
out="$(bash "$ROOT/install.sh" "$TMP/c" --with-instructions)"; grep -q skip <<<"$out" || fail "second run should skip"
[ -f "$TMP/c/.claude/skills/code-review/LOCAL" ] || fail "overwrote without --force"
[ "$(grep -c java-dev-skills:begin "$TMP/c/CLAUDE.md")" = 1 ] || fail "snippet duplicated"
bash "$ROOT/install.sh" "$TMP/c" --force >/dev/null; [ ! -f "$TMP/c/.claude/skills/code-review/LOCAL" ] || fail "--force"

# codex mode
mkdir -p "$TMP/x"; bash "$ROOT/install.sh" "$TMP/x" --tool codex --with-instructions >/dev/null
[ "$(count "$TMP/x/.agents/skills")" = "$N_SKILLS" ] || fail "codex skills count"
[ "$(ls "$TMP/x/.codex/agents"/*.toml | wc -l | tr -d ' ')" = "$N_AGENTS" ] || fail "codex agents count"
[ ! -e "$TMP/x/.claude" ] || fail "codex mode created .claude"
grep -q java-dev-skills:begin "$TMP/x/AGENTS.md" || fail "AGENTS.md snippet"
r="$(echo '{"tier":"standard","skills":["junit-testing"],"agents":["testing-engineer"]}' | python3 "$TMP/x/.agents/skills/java-team-orchestrator/scripts/plan_check.py")"; grep -q OK <<<"$r" || fail "plan_check in codex layout: $r"

# all mode
mkdir -p "$TMP/a"; bash "$ROOT/install.sh" "$TMP/a" --tool all >/dev/null
[ -d "$TMP/a/.claude/skills" ] && [ -d "$TMP/a/.agents/skills" ] && [ -d "$TMP/a/.codex/agents" ] || fail "all mode"
r="$(echo '{"tier":"standard","skills":["junit-testing"],"agents":["testing-engineer"]}' | python3 "$TMP/a/.claude/skills/java-team-orchestrator/scripts/plan_check.py")"; grep -q OK <<<"$r" || fail "plan_check in claude layout: $r"

# symlink / out-of-project protection (negative tests)
OUT="$TMP/outside"; mkdir -p "$OUT"
mkdir -p "$TMP/s1"; ln -s "$OUT" "$TMP/s1/.claude"
if bash "$ROOT/install.sh" "$TMP/s1" >/dev/null 2>&1; then fail "symlinked .claude accepted"; fi
mkdir -p "$TMP/s2/.claude/skills"; ln -s "$OUT" "$TMP/s2/.claude/skills/code-review"
if bash "$ROOT/install.sh" "$TMP/s2" --force >/dev/null 2>&1; then fail "symlinked skill dir accepted with --force"; fi
mkdir -p "$TMP/s3"; echo keep > "$OUT/notes.md"; ln -s "$OUT/notes.md" "$TMP/s3/CLAUDE.md"
if bash "$ROOT/install.sh" "$TMP/s3" --with-instructions >/dev/null 2>&1; then fail "symlinked CLAUDE.md accepted"; fi
[ "$(cat "$OUT/notes.md")" = keep ] || fail "file outside project modified through CLAUDE.md link"
mkdir -p "$TMP/s4"; ln -s "$OUT" "$TMP/s4/.codex"
if bash "$ROOT/install.sh" "$TMP/s4" --tool codex >/dev/null 2>&1; then fail "symlinked .codex accepted"; fi
mkdir -p "$TMP/s5"; ln -s "$OUT" "$TMP/s5/.agents"
if bash "$ROOT/install.sh" "$TMP/s5" --tool all >/dev/null 2>&1; then fail "symlinked .agents accepted"; fi
[ "$(ls -A "$OUT")" = notes.md ] || fail "something was written outside the project: $(ls -A "$OUT")"
mkdir -p "$TMP/real"; ln -s "$TMP/real" "$TMP/link-to-real"
bash "$ROOT/install.sh" "$TMP/link-to-real" >/dev/null || fail "symlinked target dir should resolve to the real project"
[ -d "$TMP/real/.claude/skills" ] || fail "resolved target not used"

# safety
if bash "$ROOT/install.sh" "$HOME" >/dev/null 2>&1; then fail "HOME must be refused"; fi
if bash "$ROOT/install.sh" "$TMP/a" --tool bogus >/dev/null 2>&1; then fail "bad --tool accepted"; fi
[ "$BEFORE" = "$(snapshot)" ] || fail "global ~/.claude ~/.codex ~/.agents changed"
echo "install test: PASS (claude, codex, all modes; 5 link attacks refused, symlinked target resolved; $N_SKILLS skills, $N_AGENTS agents)"
