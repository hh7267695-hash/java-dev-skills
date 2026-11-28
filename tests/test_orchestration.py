#!/usr/bin/env python3
"""Offline checks for the orchestration layer (no model involved).

1. plan_check accepts every reference plan in tests/routing-eval/cases.json.
2. plan_check rejects known-bad plans.
3. Case data is consistent (names exist, >= 6 languages, every tier covered).
This verifies the rules and the evaluation data, NOT the model's routing quality;
that is measured by scripts/eval_routing.py against a real Claude Code CLI.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude/skills/java-team-orchestrator/scripts"))
from plan_check import check  # noqa: E402

SKILLS = {p.name for p in (ROOT / ".claude/skills").iterdir() if (p / "SKILL.md").is_file()}
AGENTS = {p.stem for p in (ROOT / ".claude/agents").glob("*.md")}
BAD = [
    ({"tier": "simple", "skills": ["java-core-language"], "agents": ["code-reviewer"]}, "agents on simple"),
    ({"tier": "standard", "skills": ["junit-testing"], "agents": ["testing-engineer", "code-reviewer"]}, "two agents on standard"),
    ({"tier": "standard", "skills": ["gradle-build"], "agents": ["minecraft-plugin-developer"]}, "mc agent without mc skill"),
    ({"tier": "complex", "skills": ["software-architecture"], "agents": ["java-architect", "java-developer"]}, "complex without reviewer"),
    ({"tier": "complex", "skills": ["software-architecture"], "agents": ["java-developer", "java-architect", "code-reviewer"]}, "architect not first"),
    ({"tier": "complex", "skills": ["software-architecture"], "agents": ["java-architect", "code-reviewer", "java-developer"]}, "reviewer not last"),
    ({"tier": "complex", "skills": ["software-architecture"], "agents": ["java-architect", "code-reviewer"]}, "no domain agent"),
    ({"tier": "complex", "skills": ["software-architecture"], "agents": ["java-architect", "java-developer", "java-architect", "code-reviewer"]}, "architect twice"),
    ({"tier": "standard", "skills": ["made-up-skill"], "agents": []}, "unknown skill"),
    ({"tier": "huge", "skills": [], "agents": []}, "bad tier"),
]


def main():
    failures = 0
    cases = json.loads((ROOT / "tests/routing-eval/cases.json").read_text(encoding="utf-8"))
    for c in cases:
        errs = check(c["plan"], SKILLS, AGENTS)
        names = set(c.get("any_skills", [])) | set(c.get("must_agents", [])) | set(c.get("forbid_agents", []))
        unknown = names - SKILLS - AGENTS
        if errs or unknown:
            failures += 1
            print(f"FAIL reference plan {c['id']}: {errs} unknown={sorted(unknown)}")
    for plan, why in BAD:
        if not check(plan, SKILLS, AGENTS):
            failures += 1
            print(f"FAIL bad plan accepted: {why}")
    langs = {c["lang"] for c in cases}
    tiers = {c["plan"]["tier"] for c in cases}
    if len(langs) < 6 or tiers != {"simple", "standard", "complex"}:
        failures += 1
        print(f"FAIL coverage langs={sorted(langs)} tiers={sorted(tiers)}")
    if len({c['id'] for c in cases}) != len(cases):
        failures += 1
        print("FAIL duplicate case ids")
    print(f"cases={len(cases)} languages={len(langs)} ({', '.join(sorted(langs))}) bad-plans-rejected={len(BAD)}")
    print("RESULT:", "FAIL" if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
