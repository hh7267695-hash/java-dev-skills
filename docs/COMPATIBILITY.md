# Compatibility

## Agent tools

| Tool | Skills location (project) | Agents | Instructions file | Status |
|---|---|---|---|---|
| Claude Code | `.claude/skills/` | `.claude/agents/*.md` (tools allowlist, preloaded skills) | `CLAUDE.md` | Format follows the official docs; installer tested. Live selection not yet measured (see TESTING.md). |
| Codex | `.agents/skills/` | `.codex/agents/*.toml` (`name`, `description`, `developer_instructions`) | `AGENTS.md` | Layout follows OpenAI's Codex docs; files generated and TOML-parsed in tests. Not run inside Codex yet. |
| Other Agent Skills clients | wherever the client reads skills (often `.agents/skills/` or `.claude/skills/`) | not portable — use the skills only | — | Frontmatter limited to spec keys (`name`, `description`, `license`, `compatibility`). |

Differences to keep in mind:
- Claude Code can restrict an agent's tools; Codex custom agents inherit sandbox/approval from the parent session, so read-only roles are enforced by instructions only.
- Codex agent names use underscores (`code_reviewer`); the plan checker accepts both spellings.

## Technology versions referenced (checked 2026-11-28)

| Component | Version used | Source |
|---|---|---|
| Java LTS | 17, 21, 25 (non-LTS 26, 27 exist) | openjdk.org |
| Minecraft Java Edition | 26.3 (Java 25) | Fabric example mod |
| Fabric Loader / API / Loom | 0.20.1 / 0.165.2+26.3 / 1.19-SNAPSHOT | FabricMC/fabric-example-mod |
| Paper API | `26.3.build.263-stable` | PaperMC repository metadata |
| Gradle | 9.9.2 (Fabric example: 9.8.2, as upstream) | docs.gradle.org release notes |
| JUnit | 6.1.2 (BOM) | Maven Central |
| maven-compiler / surefire | 3.15.0 / 3.5.5 | Maven Central |
| GitHub Actions | checkout v6, setup-java v5, setup-python v6, gradle/actions v6 | action repositories |

## Known reproducibility gaps
- Fabric Loom is published only as `-SNAPSHOT` for 26.x (upstream choice).
- Gradle wrapper SHA-256 pinned (`distributionSha256Sum`, values from gradle.org/release-checksums) and `validateDistributionUrl=true`; enforced by `check_versions.py`.
- `install.ps1` link/junction protection is implemented but has not been executed (no PowerShell available in the test environment).
- The wrapper JAR and scripts were generated with Gradle 8.14.3; they download the pinned 9.x distribution. Regenerate with `./gradlew wrapper` once online if you prefer matching scripts.
- No dependency lock files yet (require network to generate).
