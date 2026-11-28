# Contributing to Java Dev Skills

Quality bar: every skill teaches something a senior engineer would actually apply, backed by official sources, without duplicating another skill's scope.

## Changing or adding a skill
1. Prefer improving an existing skill. A new skill needs a scope no current skill covers (`python3 scripts/check_overlap.py` must stay green).
2. Location: `.claude/skills/<kebab-name>/SKILL.md`; folder name = `name`.
3. Frontmatter: `name`, `description` (≤ 320 chars here; what + when; avoid neighbours' terms), optional `license`, `compatibility` (≤ 500). No other keys.
4. Body: start with `> **Scope:** … Not here → \`neighbour\``, then method, concrete code, common mistakes, a **Checklist**, verification. ≤ 5 000 tokens; move long tables to `references/`.
5. Version claims: cite the official source and the date checked; update `docs/COMPATIBILITY.md`.
6. If routing expectations change, add or edit a case in `tests/routing-eval/cases.json` (any language).
7. Regenerate derived files: `python3 scripts/build_catalog.py` and `python3 scripts/export_codex_agents.py`.
8. Run `bash scripts/run_all_checks.sh`; if you have an authenticated Claude Code CLI, also `python3 scripts/eval_routing.py` and attach the summary.

## Agents
Edit `.claude/agents/*.md` only; `codex/agents/*.toml` is generated. Preload at most two skills.

## Rules
- No invented APIs, libraries or versions; no fabricated build/test results.
- No secrets, personal data or machine-specific absolute paths (CI enforces this).
- English for repository content; Conventional Commits (`feat(skills): …`, `fix(orchestrator): …`).

## Reporting issues
Include the prompt, the agent tool and version, which skills/agents were selected, and what you expected.
