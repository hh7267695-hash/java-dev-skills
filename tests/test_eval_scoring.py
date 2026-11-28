#!/usr/bin/env python3
"""Offline tests for scripts/eval_routing.py scoring, using synthetic stream-json transcripts.

Key property: a transcript that only *states* a correct JSON plan, without executing Skill/Agent
tool calls, must FAIL the live evaluation.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_routing import evaluate  # noqa: E402


def stream(tool_uses=(), result="", is_error=False):
    lines = []
    for name, inp in tool_uses:
        lines.append(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": inp}]}}))
    lines.append(json.dumps({"type": "result", "result": result, "is_error": is_error}))
    return "\n".join(lines)


CASE_STD = {"id": "t-std", "plan": {"tier": "standard"}, "any_skills": ["junit-testing"], "must_agents": ["testing-engineer"],
            "forbid_agents": ["minecraft-mod-developer"], "max_agents": 1}
CASE_SIMPLE = {"id": "t-simple", "plan": {"tier": "simple"}, "any_skills": ["java-core-language"]}
GOOD_PLAN = '{"tier": "standard", "skills": ["junit-testing"], "agents": ["testing-engineer"]}'

TESTS = [
    ("plan only, no tool calls -> live FAIL, plan PASS",
     CASE_STD, stream(result="Plan: " + GOOD_PLAN), "FAIL", "PASS"),
    ("skills loaded but required agent only planned -> live FAIL",
     CASE_STD, stream([("Skill", {"skill": "junit-testing"})], GOOD_PLAN), "FAIL", "PASS"),
    ("skill + agent executed -> live PASS",
     CASE_STD, stream([("Skill", {"skill": "junit-testing"}), ("Agent", {"subagent_type": "testing-engineer"})], GOOD_PLAN), "PASS", "PASS"),
    ("forbidden agent spawned -> live FAIL",
     CASE_STD, stream([("Skill", {"skill": "junit-testing"}), ("Task", {"subagent_type": "testing-engineer"}),
                       ("Task", {"subagent_type": "minecraft-mod-developer"})], GOOD_PLAN), "FAIL", "PASS"),
    ("wrong skill loaded -> live FAIL",
     CASE_STD, stream([("Skill", {"skill": "gradle-build"}), ("Agent", {"subagent_type": "testing-engineer"})], GOOD_PLAN), "FAIL", "PASS"),
    ("simple task spawning an agent -> live FAIL",
     CASE_SIMPLE, stream([("Skill", {"skill": "java-core-language"}), ("Agent", {"subagent_type": "java-developer"})],
                         '{"tier": "simple", "skills": ["java-core-language"], "agents": []}'), "FAIL", "PASS"),
    ("simple done right, no plan JSON -> live PASS, plan FAIL",
     CASE_SIMPLE, stream([("Skill", {"skill": "java-core-language"})], "Sealed interfaces restrict..."), "PASS", "FAIL"),
    ("CLI auth error -> ERROR (never PASS)",
     CASE_SIMPLE, stream(result="Authentication error", is_error=True), "ERROR", None),
]


def main():
    failures = 0
    for name, case, transcript, want_live, want_plan in TESTS:
        r = evaluate(case, transcript)
        ok = r["status"] == want_live and (want_plan is None or r.get("plan_status") == want_plan)
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: live={r['status']} plan={r.get('plan_status')}")
    print("RESULT:", "FAIL" if failures else "PASS", f"({len(TESTS)} scenarios)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
