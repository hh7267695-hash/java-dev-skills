# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning: [SemVer](https://semver.org/).

## [Unreleased]

## [1.2.0] - 2026-11-28

Fixes from the independent v1.1 quality audit. Skill count (51) and agent count (9) unchanged.

### Fixed
- **Live routing evaluation can no longer pass on a plan alone.** `eval_routing.py` scores executed `Skill` and `Agent`/`Task` tool calls (live) separately from the stated JSON plan (informational); required agents must actually be spawned. New offline suite `tests/test_eval_scoring.py` (8 synthetic transcripts, incl. plan-only → FAIL).
- **Installers cannot write outside the target project.** `install.sh` resolves the physical target path and refuses symlinked `.claude`/`.agents`/`.codex` directories, symlinked skill/agent entries (even with `--force`), symlinked `CLAUDE.md`/`AGENTS.md`, and packages containing links. `install.ps1` gets the equivalent reparse-point (symlink/junction) checks and full-path containment.
- **Executable bits on Linux.** New `scripts/fix_permissions.sh` (optionally `--git-index` to record 100755), CI restores bits before running `./gradlew`/`install.sh`, tests invoke scripts through `bash`. New `scripts/check_permissions.py` (shebang, LF endings, CI step order, Git index modes).
- **`plan_check.py` validates order**: complex plans must start with `java-architect`, end with `code-reviewer`, contain each once and include a domain agent.
- **Gradle wrapper verification**: `distributionSha256Sum` pinned for 9.9.2 and 9.8.2 (gradle.org release checksums) and enforced as an error.
- Minecraft networking used pre-26.3 registry names; now `PayloadTypeRegistry.clientboundPlay()`/`serverboundPlay()` with the old names noted.

### Added
- Minecraft references with worked examples grounded in docs.fabricmc.net (26.3): registry/items (`ResourceKey` + `Item.Properties#setId`, creative tab, assets), full payload round trip with server-side validation and rate limiting, HUD element and custom `Screen` (`GuiGraphicsExtractor`, `extractRenderState`, `gui.setScreen`), Mixin cookbook (cancel/return, `@ModifyExpressionValue`, `@WrapOperation`, `@Local`, accessors/invokers, conditional mixins), Paper inventory GUI with duplication pitfalls, and a 1.21.11 → 26.1 → 26.3 porting guide.
- Negative tests for every new check: wrapper checksum missing/malformed, dynamic version, CRLF/missing shebang, CI job without permission fix, non-executable Git index entry, 5 symlink attacks, 4 new bad orchestration plans.
- README "Verification status" table and "Publishing your fork" section.

### Changed
- README no longer implies that automatic skill/agent selection is verified; it is marked as not yet measured.

## [1.1.0] - 2026-11-28

### Changed
- **Routing is now semantic and language-independent.** Removed the English keyword router (`route.py`, `routing.json`); the orchestrator classifies by intent, domains and size in any language, with tier limits enforced by the new `plan_check.py`.
- All 51 descriptions rewritten to be shorter and non-overlapping (always-on metadata −43%); every skill body states its scope and neighbours.
- Agents preload at most two skills (average per-spawn preload −63%); other skills are listed as on-demand.
- Content updates: Minecraft 26.3 / Fabric Loader 0.20.1 / Fabric API 0.165.2+26.3 / Loom 1.19-SNAPSHOT; Paper `26.3.build.263-stable`; `Identifier` (Mojang names since 1.21.11); JUnit 6; Gradle 9.9.2 and reproducibility guidance; Maven plugin versions; JDK 25 compact headers and AOT ergonomics; Spring Boot 4 / Jackson 3 / Hibernate 7 notes; Testcontainers 2 naming; GitHub Actions versions; Mixin `overwrites.requireAnnotations`.
- Examples pinned to exact versions (no dynamic versions), reproducible archive settings, Maven `outputTimestamp`.
- README rewritten for publication; repository URL set to `hh7267695-hash/java-dev-skills`.

### Added
- Codex support: installer `--tool claude|codex|all`, generated `codex/agents/*.toml`, `AGENTS.md`.
- `scripts/eval_routing.py` (real Claude Code selection measurement) with 20 cases in 9 languages.
- Checks: orchestration rules, skill overlap, build reproducibility lint, Codex export drift, token budgets.
- Worked examples in refactoring, code-review, git-workflow and modules-packaging.

### Removed
- Keyword-based router and its English-only regression tests.

## [1.0.0] - 2026-11-27

### Added
- 50 Java engineering skills plus the `java-team-orchestrator` skill (51 total).
- 9 project subagents: java-architect, java-developer, java-researcher, performance-engineer, security-engineer, testing-engineer, minecraft-mod-developer, minecraft-plugin-developer, code-reviewer.
- Deterministic router (`route.py`) with 15 regression cases.
- Helper scripts: risky-sink scanner, sided-import checker.
- Validation: skill/agent format validator, negative tests proving each checker rejects bad input, repository hygiene scanner, catalog generator with drift check, install test.
- Project-scoped installers for Bash and PowerShell.
- Examples: Java 21 sample app (Gradle + Maven, JUnit tests and offline self-check), Fabric mod for Minecraft 26.1.2, Paper plugin for 26.1.2.
- GitHub Actions workflow and Dependabot configuration.
