<div align="center">

# Java Dev Skills

**A senior Java team for your AI coding agent — 50 engineering skills, 9 specialist subagents and a multilingual orchestrator, packaged in the open Agent Skills format.**

[![Validate](https://github.com/hh7267695-hash/java-dev-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/hh7267695-hash/java-dev-skills/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Skills](https://img.shields.io/badge/skills-51-informational)
![Agents](https://img.shields.io/badge/subagents-9-informational)
![Java](https://img.shields.io/badge/Java-17%E2%80%9325-orange)
![Minecraft](https://img.shields.io/badge/Minecraft-26.3-green)

[Quick start](#quick-start) · [Skill catalog](docs/SKILL_CATALOG.md) · [Architecture](docs/ARCHITECTURE.md) · [Compatibility](docs/COMPATIBILITY.md) · [Testing](docs/TESTING.md) · [Contributing](CONTRIBUTING.md)

</div>

---

## Why

General-purpose agents write plausible Java. Production Java needs more: the right GC for the workload, JPA without N+1 queries, virtual threads without pinning, Mixins that don't break other mods, and builds that reproduce. **Java Dev Skills** gives the agent that knowledge as on-demand, verifiable playbooks — decision tables, working code, common mistakes, checklists and verification commands — instead of "you are an expert" prompts.

## Highlights

- **50 domain skills + 1 orchestrator** covering modern Java (17 → 25), JVM/GC/JIT, concurrency and virtual threads, Spring Boot 3/4, SQL/JPA, Gradle/Maven, testing, profiling, security, architecture, CI/CD — and Minecraft Java Edition with Fabric, Mixin and Paper (26.x).
- **Non-overlapping by design**: every skill states its scope and names its neighbour ("Not here → `skill`"); an automated overlap check runs in CI.
- **Multilingual, semantic routing (design)**: the orchestrator instructs the agent to classify requests by meaning in any language and to pick the *smallest* team; a plan checker enforces the tier rules. ⚠️ How accurately agents follow this in live sessions has **not been measured yet** — see [Verification status](#verification-status).
- **Token-lean**: ~2.7k tokens of always-on metadata for 51 skills; bodies, references and scripts load only when needed; agents preload at most two skills.
- **Portable**: Agent Skills–compliant frontmatter, installers for **Claude Code** and **Codex** (`.agents/skills`, `.codex/agents/*.toml`), project scope only.
- **Honest by default**: skills and agents must verify versions against official sources and never report builds or tests that did not run.

## Quick start

```bash
git clone https://github.com/hh7267695-hash/java-dev-skills.git
cd java-dev-skills

# Claude Code (default)                 → .claude/skills, .claude/agents, CLAUDE.md section
./install.sh /path/to/your-project --with-instructions

# Codex                                 → .agents/skills, .codex/agents/*.toml, AGENTS.md section
./install.sh /path/to/your-project --tool codex --with-instructions

# Both layouts
./install.sh /path/to/your-project --tool all
```

Windows PowerShell:

```powershell
.\install.ps1 -Target C:\path\to\your-project -Tool all -WithInstructions
```

The installer only writes inside the target project. It refuses your home directory and never touches `~/.claude`, `~/.codex` or `~/.agents`. Use `--dry-run` to preview and `--force` to overwrite skills with the same name. Restart the agent if the project had no agents directory before.

## Usage

Describe the task in your own language. Claude Code and Codex decide from the skill descriptions which skills to load; this package is written to make that choice easy, but its live selection accuracy is not yet measured (see below). If a skill is not picked up, invoke it explicitly.

```text
> Our checkout endpoint has p99 latency of 2 s under load. Find out why.
> Schreibe JUnit-Tests mit Mockito für PaymentService.
> Paper sunucumda MSPT çok yüksek; hangi plugin lag yapıyor, bul.
> Create a Fabric mod for Minecraft 26.3 that syncs a mana value to the client.
> このプルリクエストの並行処理のバグをレビューしてください。
```

Explicit invocation in Claude Code: `/java-team-orchestrator`, `/code-review`, … or name an agent: `@"code-reviewer (agent)"`. In Codex, ask for a skill or custom agent by name (for example "use the code_reviewer agent").

| Request type | Intended behaviour (rules in the orchestrator; not yet measured live) |
|---|---|
| Question or small fix | main session + 1–2 skills, **no subagents** |
| Feature, tests, review, profiling | main session + at most one specialist |
| New service, migration, full audit | architect → domain agents → code-reviewer |

More examples with expected routing: [docs/EXAMPLE_PROMPTS.md](docs/EXAMPLE_PROMPTS.md).

## What's inside

| Area | Skills |
|---|---|
| Language & core APIs | java-core-language · modern-java-features · oop-design · generics-collections · stream-api-functional · exception-handling · reflection-annotations · io-nio-files · datetime-i18n · serialization-json |
| Design & architecture | clean-code-principles · design-patterns · data-structures-algorithms · software-architecture · api-design · refactoring |
| JVM & performance | jvm-internals-jit · garbage-collection-tuning · memory-management-leaks · profiling-benchmarking · debugging-diagnostics |
| Concurrency | concurrency-multithreading · virtual-threads-structured-concurrency |
| Backend & data | spring-boot-rest-api · database-jdbc-sql · jpa-hibernate · networking-websocket · logging-observability |
| Build & delivery | gradle-build · maven-build · dependency-management · modules-packaging · git-workflow · ci-cd-pipelines · code-review · technical-documentation |
| Testing | junit-testing · mockito-mocking · integration-testing |
| Security | java-security · reverse-engineering-analysis |
| Minecraft | minecraft-java-fundamentals · fabric-mod-development · paper-bukkit-plugins · mixin-development · minecraft-networking · minecraft-client-server · minecraft-rendering · minecraft-performance · mod-compatibility |
| Orchestration | java-team-orchestrator |

**Subagents:** `java-architect`, `java-developer`, `java-researcher`, `performance-engineer`, `security-engineer`, `testing-engineer`, `minecraft-mod-developer`, `minecraft-plugin-developer`, `code-reviewer`.

Full generated table with scopes: **[docs/SKILL_CATALOG.md](docs/SKILL_CATALOG.md)**.

## Verification status

| Claim | Status |
|---|---|
| Skills conform to the Agent Skills spec | ✅ verified — official `skills-ref` validator, 51/51 |
| Installer writes only inside the target project (Bash) | ✅ verified — tests incl. 5 symlink attacks |
| Installer link/junction protection (PowerShell) | ⚠️ implemented, **not executed** (no PowerShell in the test environment) |
| Orchestration rules (tiers, architect-first / reviewer-last) | ✅ verified offline — `plan_check.py` negative tests |
| Agents automatically select the right skills/subagents | ❌ **not verified** — `scripts/eval_routing.py` exists and only counts executed Skill/Agent calls, but no authenticated run has happened yet |
| Codex discovers skills and custom agents | ❌ **not verified** in Codex itself; files follow the documented layout |
| JUnit suites, Fabric mod and Paper plugin build | ⏳ run in CI on first push; not executed locally (no repository access) |

Full log: [docs/TESTING.md](docs/TESTING.md).

## Repository layout

```
.claude/skills/<name>/SKILL.md   canonical skills (+ references/, scripts/ where useful)
.claude/agents/*.md              Claude Code subagents (canonical)
codex/agents/*.toml              Codex custom agents (generated)
examples/                        sample-java-app · fabric-example-mod · paper-example-plugin
scripts/                         validators, generators, routing evaluation
tests/                           install, orchestration and negative tests; multilingual eval cases
templates/                       CLAUDE.md / AGENTS.md snippets
install.sh · install.ps1         project-scoped installers
```

## Quality gates

```bash
bash scripts/run_all_checks.sh      # everything that runs offline
python3 scripts/eval_routing.py     # real skill/agent selection with an authenticated Claude Code CLI
```

`run_all_checks.sh` covers: Agent Skills format (official `skills-ref` + project rules) and token budgets · orchestration rules incl. architect-first/reviewer-last order · live-eval scoring (plan-only runs must fail) · Codex export drift · build reproducibility (pinned versions, wrapper SHA-256) · script permissions and line endings · installer in all modes incl. symlink attacks · negative tests for every checker · skill overlap · secret/absolute-path scan · catalog drift · sided-import and risky-sink scans · sample app compile (`-Werror`) and self-check.
CI additionally runs the JUnit suites (Gradle and Maven, JDK 21/25) and builds the Fabric mod and Paper plugin. See [docs/TESTING.md](docs/TESTING.md) for the latest recorded results, including what has **not** been verified yet.

## Versions

Version-specific guidance was checked against official sources in November 2026 — e.g. Minecraft 26.3 with Fabric Loader 0.20.1, Fabric API 0.165.2+26.3 and Java 25; Paper API `26.3.build.263-stable`; Gradle 9.9.2; JUnit 6.1.2. Skills instruct the agent to re-verify rather than trust these numbers. Details: [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Publishing your fork

Windows checkouts lose executable bits, and CI restores them (`scripts/fix_permissions.sh`). To record them in Git too, run once before the first commit:

```bash
git init && git add -A
bash scripts/fix_permissions.sh --git-index   # marks install.sh, gradlew, scripts as 100755
python3 scripts/check_permissions.py          # verifies index modes, shebangs, LF endings
```

## Contributing

Contributions that raise quality are welcome; new skills must not duplicate existing scopes. See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE). Minecraft is a trademark of Mojang Studios. This project is not affiliated with Mojang, Microsoft, Anthropic, OpenAI, Oracle, FabricMC or PaperMC.
