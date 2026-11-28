# Java Dev Skills — repository instructions (Codex and other AGENTS.md tools)

This repository is an Agent Skills package. Canonical sources:
- Skills: `.claude/skills/<name>/SKILL.md` (Agent Skills format, portable frontmatter only).
- Agents: `.claude/agents/*.md` (Claude Code). `codex/agents/*.toml` is generated from them — never edit by hand.

Rules:
- After changing skills, agents or docs run `bash scripts/run_all_checks.sh` and fix failures.
- Regenerate derived files with `python3 scripts/build_catalog.py` and `python3 scripts/export_codex_agents.py`.
- Never invent APIs or versions; never report build/test results that were not produced by a real run.
- Communicate in the user's language; write repository content in English.
