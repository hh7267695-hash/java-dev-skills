#!/usr/bin/env bash
# Negative tests: each checker must FAIL on deliberately broken input.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cp -R "$ROOT/.claude" "$ROOT/scripts" "$TMP/"
fails=0
expect_fail() { if "$@" >/dev/null 2>&1; then echo "FAIL: expected failure: $*"; fails=$((fails+1)); else echo "ok   rejected: ${*: -1}"; fi; }

mkdir "$TMP/.claude/skills/Bad_Skill"
printf -- "---\nname: other\ndescription: short\nfoo: bar\n---\nbody\n" > "$TMP/.claude/skills/Bad_Skill/SKILL.md"
expect_fail python3 "$TMP/scripts/validate_skills.py"

mkdir -p "$TMP/leak"; printf 'k = "%s"\n' "gh""p_abcdefghijklmnopqrstuvwxyz0123456789AB" > "$TMP/leak/a.txt"
expect_fail python3 "$ROOT/scripts/check_repo_hygiene.py" "$TMP/leak"

mkdir -p "$TMP/sec"
echo 'class A { Object f(java.io.InputStream in) throws Exception { return new java.io.ObjectInputStream(in).readObject(); } }' > "$TMP/sec/A.java"
expect_fail python3 "$ROOT/.claude/skills/java-security/scripts/scan_risky_sinks.py" "$TMP/sec"

mkdir -p "$TMP/side"; echo 'import net.minecraft.client.Minecraft;' > "$TMP/side/B.java"
expect_fail python3 "$ROOT/.claude/skills/minecraft-client-server/scripts/check_sided_imports.py" "$TMP/side"

# --- build reproducibility: missing / malformed wrapper checksum
mkdir -p "$TMP/v1"; cp -R "$ROOT/examples" "$TMP/v1/"
W="$TMP/v1/examples/sample-java-app/gradle/wrapper/gradle-wrapper.properties"
grep -v distributionSha256Sum "$W" > "$W.tmp" && mv "$W.tmp" "$W"
expect_fail python3 "$ROOT/scripts/check_versions.py" "$TMP/v1"
echo "distributionSha256Sum=abc123" >> "$W"
expect_fail python3 "$ROOT/scripts/check_versions.py" "$TMP/v1"
mkdir -p "$TMP/v2"; cp -R "$ROOT/examples" "$TMP/v2/"
sed -i.bak 's/paper-api:26.3.build.263-stable/paper-api:26.3.build.+/' "$TMP/v2/examples/paper-example-plugin/build.gradle.kts"
expect_fail python3 "$ROOT/scripts/check_versions.py" "$TMP/v2"

# --- permissions: CRLF script, missing shebang, CI job without fix step, non-executable in Git index
mkdir -p "$TMP/p1"; cp -R "$ROOT/.github" "$ROOT/.gitattributes" "$TMP/p1/"; mkdir -p "$TMP/p1/examples/x"
printf '#!/bin/sh\r\necho hi\r\n' > "$TMP/p1/examples/x/gradlew"
expect_fail python3 "$ROOT/scripts/check_permissions.py" "$TMP/p1"
printf 'echo no shebang\n' > "$TMP/p1/examples/x/gradlew"
expect_fail python3 "$ROOT/scripts/check_permissions.py" "$TMP/p1"
mkdir -p "$TMP/p2/.github/workflows"; cp "$ROOT/.gitattributes" "$TMP/p2/"
printf 'jobs:\n  build:\n    steps:\n      - uses: actions/checkout@v6\n      - run: ./gradlew build\n' > "$TMP/p2/.github/workflows/ci.yml"
expect_fail python3 "$ROOT/scripts/check_permissions.py" "$TMP/p2"
if command -v git >/dev/null; then
  mkdir -p "$TMP/p3"; cp -R "$ROOT/.github" "$ROOT/.gitattributes" "$ROOT/scripts" "$TMP/p3/"
  printf '#!/bin/sh\necho hi\n' > "$TMP/p3/run.sh"; chmod -x "$TMP/p3/run.sh"
  ( cd "$TMP/p3" && git init -q && git -c core.fileMode=false add -A && git update-index --chmod=-x run.sh )
  expect_fail python3 "$ROOT/scripts/check_permissions.py" "$TMP/p3"
  ( cd "$TMP/p3" && bash scripts/fix_permissions.sh --git-index >/dev/null )
  if python3 "$ROOT/scripts/check_permissions.py" "$TMP/p3" >/dev/null; then echo "ok   fix_permissions --git-index repairs index modes"
  else echo "FAIL: fix_permissions --git-index did not repair"; fails=$((fails+1)); fi
fi

# --- orchestration and live-eval rules have their own negative suites

[ $fails = 0 ] && echo "validator negative tests: PASS" || { echo "validator negative tests: FAIL"; exit 1; }
