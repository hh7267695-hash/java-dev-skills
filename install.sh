#!/usr/bin/env bash
# Install Java Dev Skills into ONE project (project scope only).
# Never touches ~/.claude, ~/.codex, ~/.agents or any global configuration.
#
# Usage: ./install.sh <target-project-dir> [--tool claude|codex|all] [--force] [--dry-run] [--with-instructions]
#   claude: .claude/skills + .claude/agents (+ CLAUDE.md section)
#   codex : .agents/skills + .codex/agents/*.toml (+ AGENTS.md section)
#   all   : both layouts (any Agent Skills tool reading .agents/skills or .claude/skills works)
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET=""; FORCE=0; DRY=0; INSTR=0; TOOL="claude"
while [ $# -gt 0 ]; do
  case "$1" in
    --force) FORCE=1 ;;
    --dry-run) DRY=1 ;;
    --with-instructions|--with-claude-md) INSTR=1 ;;
    --tool) shift; TOOL="${1:-}" ;;
    --tool=*) TOOL="${1#--tool=}" ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    -*) echo "error: unknown option $1" >&2; exit 2 ;;
    *) TARGET="$1" ;;
  esac
  shift
done
case "$TOOL" in claude|codex|all) ;; *) echo "error: --tool must be claude, codex or all" >&2; exit 2 ;; esac
[ -n "$TARGET" ] || { echo "error: target project directory required" >&2; exit 2; }
[ -d "$TARGET" ] || { echo "error: '$TARGET' is not a directory" >&2; exit 2; }
TARGET="$(cd "$TARGET" && pwd -P)"   # physical path: a symlinked target resolves to the real project dir
case "$TARGET" in
  "$HOME"|"$HOME/"|"$HOME/.claude"*|"$HOME/.codex"*|"$HOME/.agents"*|"/") echo "error: refusing to install into '$TARGET' (global scope)" >&2; exit 3 ;;
esac
[ "$TARGET" != "$SRC" ] || { echo "error: target is the package itself" >&2; exit 3; }

die() { echo "error: $*" >&2; exit 4; }

# Never copy links out of the package (they could point anywhere).
if [ -n "$(find "$SRC/.claude" "$SRC/codex" -type l 2>/dev/null | head -1)" ]; then
  die "package contains symbolic links; refusing to install"
fi

# Every existing path component between TARGET and a destination must be a real directory
# (no symlink / junction), and the physical location must stay inside TARGET.
assert_safe_dir() { # $1 = absolute destination directory under TARGET
  local rel="${1#"$TARGET"/}" cur="$TARGET" part
  [ "$rel" != "$1" ] || die "internal: '$1' is not under target"
  local IFS=/
  for part in $rel; do
    cur="$cur/$part"
    if [ -L "$cur" ]; then die "'$cur' is a symbolic link; refusing to write through it"; fi
    if [ -e "$cur" ] && [ ! -d "$cur" ]; then die "'$cur' exists and is not a directory"; fi
    if [ -d "$cur" ]; then
      case "$(cd "$cur" && pwd -P)/" in "$TARGET"/*) ;; *) die "'$cur' resolves outside the target project" ;; esac
    fi
  done
}

run() { if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else "$@"; fi; }
copied=0; skipped=0
install_dir() { # $1 = source dir, $2 = dest dir
  assert_safe_dir "$2"
  run mkdir -p "$2"
  [ "$DRY" = 1 ] || assert_safe_dir "$2"
  for item in "$1"/*; do
    local name; name="$(basename "$item")"
    if [ -L "$2/$name" ]; then die "'$2/$name' is a symbolic link; refusing to overwrite it"; fi
    if [ -e "$2/$name" ] && [ "$FORCE" != 1 ]; then
      echo "skip   ${2#"$TARGET"/}/$name (exists; use --force)"; skipped=$((skipped+1)); continue
    fi
    run rm -rf "$2/$name"; run cp -R "$item" "$2/$name"
    echo "copy   ${2#"$TARGET"/}/$name"; copied=$((copied+1))
  done
}
add_instructions() { # $1 = file name, $2 = snippet
  local f="$TARGET/$1"
  if [ -L "$f" ]; then die "'$f' is a symbolic link; refusing to append to it"; fi
  if [ -f "$f" ] && grep -q "java-dev-skills:begin" "$f"; then echo "skip   $1 (section present)"; return; fi
  if [ "$DRY" = 1 ]; then echo "[dry-run] append $2 to $1"; return; fi
  { [ -f "$f" ] && echo; cat "$SRC/templates/$2"; } >> "$f"; echo "append $1"
}

if [ "$TOOL" = claude ] || [ "$TOOL" = all ]; then
  install_dir "$SRC/.claude/skills" "$TARGET/.claude/skills"
  install_dir "$SRC/.claude/agents" "$TARGET/.claude/agents"
  [ "$INSTR" = 1 ] && add_instructions CLAUDE.md CLAUDE.md.snippet
fi
if [ "$TOOL" = codex ] || [ "$TOOL" = all ]; then
  install_dir "$SRC/.claude/skills" "$TARGET/.agents/skills"
  install_dir "$SRC/codex/agents" "$TARGET/.codex/agents"
  [ "$INSTR" = 1 ] && add_instructions AGENTS.md AGENTS.md.snippet
fi
echo "done ($TOOL): $copied copied, $skipped skipped -> $TARGET"
