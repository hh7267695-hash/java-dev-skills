#!/usr/bin/env bash
# Run every offline check. Network-dependent builds (JUnit, Fabric, Paper) run in CI.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
status=0
step() { echo; echo "== $1"; shift; "$@" || status=1; }
step "Skill & agent format"   python3 scripts/validate_skills.py
if command -v agentskills >/dev/null; then
  step "Agent Skills reference validator (skills-ref)" bash -c 'f=0; for d in .claude/skills/*/; do agentskills validate "$d" >/dev/null || { echo "invalid: $d"; f=1; }; done; [ $f = 0 ] && echo "all skills valid"'
else
  echo; echo "== Agent Skills reference validator SKIPPED (pip install skills-ref)"
fi
step "Orchestration rules & eval data" python3 tests/test_orchestration.py
step "Codex agents up to date" python3 scripts/export_codex_agents.py --check
step "Build reproducibility lint" python3 scripts/check_versions.py
step "Script permissions & line endings" python3 scripts/check_permissions.py
step "Live-eval scoring (plan-only must fail)" python3 tests/test_eval_scoring.py
step "Install test (incl. symlink attacks)" bash tests/test_install.sh
step "Validator negative tests" bash tests/test_validators.sh
step "Skill overlap"          python3 scripts/check_overlap.py
step "Repository hygiene"     python3 scripts/check_repo_hygiene.py
step "Catalog up to date"     python3 scripts/build_catalog.py --check
step "Sided imports (Fabric)" python3 .claude/skills/minecraft-client-server/scripts/check_sided_imports.py examples/fabric-example-mod/src/main/java
step "Security sink scan"     python3 .claude/skills/java-security/scripts/scan_risky_sinks.py examples
if command -v javac >/dev/null; then
  out="$(mktemp -d)"
  step "Sample app compile (javac -Werror)" javac --release 21 -Xlint:all -Werror -d "$out" \
      examples/sample-java-app/src/main/java/io/github/javadevskills/sample/*.java examples/sample-java-app/selfcheck/SelfCheck.java
  step "Sample app self-check" java -cp "$out" SelfCheck
else
  echo "javac not found: sample app compile SKIPPED"
fi
echo; [ $status = 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
exit $status
