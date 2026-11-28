# Test Results

Recorded 2026-11-28 for v1.2.0. Only results that were actually executed are marked as passed.
Environment: Linux, OpenJDK 21.0.13, Gradle 8.14.3 (system install), Python 3.13; **no access to Maven Central, Fabric Maven, PaperMC or services.gradle.org**.

## Executed and passing

| Check | Command | Result |
|---|---|---|
| Agent Skills reference validator | `agentskills validate .claude/skills/<each>/` (skills-ref 0.1.1) | 51/51 valid |
| Project format validator (frontmatter, token budgets, links, agents) | `python3 scripts/validate_skills.py` | PASS — 51 skills, 9 agents |
| Orchestration rules + eval data | `python3 tests/test_orchestration.py` | PASS — 20 reference plans in 9 languages accepted, 10 bad plans rejected (incl. architect not first, reviewer not last) |
| Live-eval scoring | `python3 tests/test_eval_scoring.py` | PASS — 8 synthetic transcripts; plan-only and planned-but-not-spawned runs FAIL live scoring |
| Script permissions | `python3 scripts/check_permissions.py` | PASS — shebangs, LF endings, CI restores +x before `./gradlew` |
| Installer (Bash) | `bash tests/test_install.sh` | PASS — claude, codex, all modes; 5 link attacks refused (symlinked `.claude`, `.codex`, `.agents`, skill entry with `--force`, `CLAUDE.md`), nothing written outside; symlinked target resolved; HOME refused; global dirs unchanged |
| Negative tests (each checker rejects bad input) | `bash tests/test_validators.sh` | PASS — 12/12: bad skill, secret, risky sink, sided import, missing/short wrapper SHA, dynamic version, CRLF script, missing shebang, CI job without permission fix, 100644 Git index entry, plus repair by `fix_permissions.sh --git-index` |
| Codex agent export | `python3 scripts/export_codex_agents.py --check` + TOML parse | up to date; 9 files parse with `tomllib` |
| Skill overlap | `python3 scripts/check_overlap.py` | PASS — 1 275 pairs, max description similarity 0.03 |
| Build reproducibility lint | `python3 scripts/check_versions.py` | PASS — wrapper SHA-256 pinned and validated; 1 warning (Fabric Loom is -SNAPSHOT upstream) |
| Secrets / absolute paths | `python3 scripts/check_repo_hygiene.py` | PASS — 0 issues |
| Catalog drift | `python3 scripts/build_catalog.py --check` | up to date |
| Sample app compile | `javac --release 21 -Xlint:all -Werror` | PASS |
| Sample app self-check (no JUnit) | `java SelfCheck` | 6/6 PASS (incl. 1 000-task virtual-thread contention test) |
| Sample app Gradle compile | `gradle compileJava --offline` | PASS |

All of the above run via `bash scripts/run_all_checks.sh` → `ALL CHECKS PASSED`.

## Executed and failing (environment)

| Check | Result | Reason |
|---|---|---|
| Sample app `gradle test` | FAIL | `Could not resolve org.junit:junit-bom:6.1.2` — no repository access |
| Live routing evaluation `python3 scripts/eval_routing.py` | ERROR (not counted): `LIVE 0/0 passed; 1 errors` | Claude Code CLI 2.1.332 present but `Authentication error`; the desktop VM reports `claude is not enabled in this environment`. |

## Not executed

| Check | Where it will run |
|---|---|
| JUnit suites (Gradle + Maven, JDK 21/25) | CI job `sample-app` |
| Fabric mod build (Minecraft 26.3, Loom 1.19-SNAPSHOT) | CI job `minecraft` |
| Paper plugin build (`26.3.build.263-stable`) | CI job `minecraft` |
| Gradle 9.9.2 / 9.8.2 wrappers | CI (wrappers download the distribution) |
| Live skill/agent selection in Claude Code | `python3 scripts/eval_routing.py` locally, or CI `routing-eval` (manual, needs `ANTHROPIC_API_KEY`) |
| Codex end-to-end (skills discovered, agents spawned) | manual: `./install.sh <project> --tool codex` and run Codex there |
| `install.ps1` (incl. reparse-point checks) | Windows PowerShell; not executed — no PowerShell in the test environment |
| Minecraft reference code samples | compile in a real 26.3 workspace (`genSources`); not compiled here |

When these run, append the real output summary here; do not edit the rows above into passes without a log.
