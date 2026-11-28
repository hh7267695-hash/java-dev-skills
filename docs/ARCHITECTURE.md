# Architecture

## Layers

```mermaid
flowchart TD
    U[Request in any language] --> M[Main agent session]
    M -->|always in context: ~2.7k tokens| D[(51 skill names + descriptions)]
    M -->|non-trivial task| O[java-team-orchestrator]
    O -->|semantic classification: intent × domains × size| T{Tier}
    T -->|simple| M
    T -->|standard| S[≤ 1 specialist]
    T -->|complex| A[java-architect] --> P[1–3 domain agents] --> R[code-reviewer]
    O -.optional.-> C[plan_check.py]
    M -->|on demand| B[SKILL.md body → references/ → scripts/]
```

1. **Discovery** — tools load only `name` + `description` for every skill. Descriptions are ≤ 320 characters (CI-enforced), lead with *what* and *when*, and avoid terms owned by neighbouring skills.
2. **Activation** — the SKILL.md body (≈ 600 tokens on average, ≤ 5 000 enforced) loads only when relevant. Each body opens with a **Scope** line pointing to neighbouring skills, which keeps selection unambiguous.
3. **Deep material** — `references/*.md` (GC flag table, secure review checklist, routing pipelines) loads only when the body points to it.
4. **Executable helpers** — `scripts/*.py` run without entering the context (plan checker, sided-import checker, risky-sink scanner).

## Routing: semantic, not keyword-based

Version 1.0 used an English keyword table. It failed on paraphrases and on every non-English request, so 1.1 removes it:

- The orchestrator asks the model to classify by **meaning** — intent (explain, implement, fix, test, review, optimize, secure, design/migrate, research), domains (matched against the skill descriptions already in context) and size — independent of the user's language.
- Tier rules: `simple` → no subagents, ≤ 2 skills; `standard` → ≤ 1 specialist (explicit reviews always get `code-reviewer`); `complex` → architect, ≤ 3 domain agents, reviewer; max 5 agents.
- `plan_check.py` turns those rules into a deterministic check that the model (or CI) can run on a JSON plan.
- `plan_check.py` treats `agents` as the execution order: complex plans must start with `java-architect` and end with `code-reviewer`.
- Quality is measured with real model runs: `scripts/eval_routing.py` installs the package into a temp project and runs `claude -p` (plan permission mode) for 20 cases in 9 languages. **Live** scoring uses only `Skill` and `Agent`/`Task` tool calls that were actually executed; the JSON plan in the final answer is scored **separately** and can never make a case pass. No authenticated run has been recorded yet.

## Agents

Claude Code agents (`.claude/agents/*.md`) declare a minimal `tools` allowlist (reviewer and researcher cannot edit) and preload at most two core skills; further skills are listed under "Skills on demand". Codex agents (`codex/agents/*.toml`) are generated from the same sources with `name`, `description` and `developer_instructions`; because Codex agent files cannot override sandbox settings, read-only roles carry the rule in their instructions.

## Token budget

| Item | v1.0 | v1.1 |
|---|---|---|
| Always-on skill metadata | ~4 700 tokens | ~2 700 tokens |
| Preloaded skills per subagent spawn (avg) | ~2 200 tokens | ~820 tokens |
| Router output per task | JSON from keyword script | none required (optional plan check) |

Numbers are character counts ÷ 4, measured by the validation scripts.

## Portability

- Frontmatter uses only `name`, `description`, `license`, `compatibility` — valid for the Agent Skills spec, Claude Code, claude.ai uploads, the Skills API and Codex.
- Scripts use the Python standard library and resolve paths relative to themselves, so they work from `.claude/skills/` and `.agents/skills/`.
- No absolute paths or secrets (CI-enforced).
