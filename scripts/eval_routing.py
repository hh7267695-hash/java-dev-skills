#!/usr/bin/env python3
"""Measure real skill/agent selection with the Claude Code CLI.

For every case in tests/routing-eval/cases.json this script:
  1. creates a throw-away project and installs the package into it (install.sh --tool claude),
  2. runs `claude -p` in plan permission mode (no file edits) with the case prompt plus a request
     to end with a JSON plan, streaming JSON events,
  3. scores LIVE behaviour (Skill tool calls and subagent spawns that were actually executed)
     separately from the PLAN (JSON stated in the final answer). Only live behaviour can make a
     case PASS; the plan is reported for diagnosis.

Usage:  python3 scripts/eval_routing.py [--cases ID,ID] [--model sonnet] [--max-turns 6] [--out report.json]
Needs:  an authenticated `claude` CLI on PATH. Costs model tokens (one short session per case).
Results are written as JSON; nothing is reported as passed unless the CLI actually ran.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude/skills/java-team-orchestrator/scripts"))
from plan_check import check as plan_check  # noqa: E402
SUFFIX = ("\n\n[Evaluation run. Do not modify files and do not run builds. Actually load each skill you "
          "would use with the Skill tool. If you would delegate, actually start each subagent with a one-line "
          "brief that tells it to reply only READY. Finally end your answer with one line of JSON: "
          '{"tier": "simple|standard|complex", "skills": [...], "agents": [...]}]')


def parse_events(stdout: str):
    """Return (live_skills, live_agents, plan, is_error, error_text) from a stream-json transcript.

    live_* come ONLY from tool_use events the model really executed; the JSON plan is parsed
    separately from the final result text and never counts as a live call.
    """
    skills, agents, final, is_error = [], [], "", False
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for part in ev.get("message", {}).get("content", []) or []:
                if part.get("type") == "tool_use":
                    inp = part.get("input", {}) or {}
                    if part.get("name") == "Skill":
                        skills.append(str(inp.get("skill") or inp.get("command") or "").lstrip("/"))
                    elif part.get("name") in ("Task", "Agent"):
                        agents.append(str(inp.get("subagent_type", "")))
        elif ev.get("type") == "result":
            final = ev.get("result") or ""
            is_error = bool(ev.get("is_error"))
    plan = None
    for m in reversed(list(re.finditer(r"\{[^{}]*\"tier\"[^{}]*\}", final))):
        try:
            plan = json.loads(m.group(0)); break
        except json.JSONDecodeError:
            continue
    return skills, agents, plan, is_error, final


def score_live(case, loaded, spawned):
    """Criteria evaluated on executed tool calls only. A case can only PASS through these."""
    problems = []
    if not loaded:
        problems.append("no Skill tool call executed")
    elif not set(loaded) & set(case.get("any_skills", [])):
        problems.append(f"loaded {sorted(set(loaded))}, none of {case['any_skills']}")
    for a in case.get("must_agents", []):
        if a not in spawned:
            problems.append(f"agent {a} not actually spawned")
    for a in case.get("forbid_agents", []):
        if a in spawned:
            problems.append(f"forbidden agent {a} spawned")
    limit = 0 if case["plan"]["tier"] == "simple" else case.get("max_agents")
    if limit is not None and len(spawned) > limit:
        problems.append(f"{len(spawned)} agents spawned > {limit}")
    return problems


def score_plan(case, plan):
    """Criteria on the stated plan. Reported separately; never sufficient to pass."""
    if plan is None:
        return ["no JSON plan in final answer"]
    problems = []
    if plan.get("tier") != case["plan"]["tier"]:
        problems.append(f"tier {plan.get('tier')} (expected {case['plan']['tier']})")
    if not set(plan.get("skills", [])) & set(case.get("any_skills", [])):
        problems.append(f"plan skills miss {case['any_skills']}")
    for a in case.get("must_agents", []):
        if a not in plan.get("agents", []):
            problems.append(f"plan lacks agent {a}")
    for a in case.get("forbid_agents", []):
        if a in plan.get("agents", []):
            problems.append(f"plan has forbidden agent {a}")
    problems += [f"plan_check: {e}" for e in plan_check(plan)]
    return problems


def evaluate(case, stdout):
    loaded, spawned, plan, is_error, final = parse_events(stdout)
    if is_error and not loaded and not spawned:
        return {"id": case["id"], "status": "ERROR", "live_problems": [final or "CLI error"], "plan_problems": []}
    live = score_live(case, loaded, spawned)
    planned = score_plan(case, plan)
    return {"id": case["id"], "lang": case.get("lang"), "status": "PASS" if not live else "FAIL",
            "plan_status": "PASS" if not planned else "FAIL", "loaded_skills": loaded, "spawned_agents": spawned,
            "plan": plan, "live_problems": live, "plan_problems": planned}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases"); ap.add_argument("--model"); ap.add_argument("--max-turns", default="6")
    ap.add_argument("--out", default="routing-eval-report.json"); ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()
    if not shutil.which("claude"):
        print("claude CLI not found on PATH — evaluation NOT run."); return 2
    cases = json.loads((ROOT / "tests/routing-eval/cases.json").read_text(encoding="utf-8"))
    if args.cases:
        wanted = set(args.cases.split(",")); cases = [c for c in cases if c["id"] in wanted]
    results, passed = [], 0
    for c in cases:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["bash", str(ROOT / "install.sh"), tmp, "--tool", "claude", "--with-instructions"],
                           check=True, capture_output=True)
            cmd = ["claude", "-p", c["prompt"] + SUFFIX, "--output-format", "stream-json", "--verbose",
                   "--permission-mode", "plan", "--max-turns", args.max_turns]
            if args.model:
                cmd += ["--model", args.model]
            try:
                proc = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=args.timeout,
                                      stdin=subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                results.append({"id": c["id"], "status": "ERROR", "live_problems": ["timeout"], "plan_problems": []}); print(f"ERROR {c['id']}: timeout"); continue
        r = evaluate(c, proc.stdout)
        results.append(r)
        passed += r["status"] == "PASS"
        print(f"{r['status']:<5} live | plan {r.get('plan_status', '-'):<4} {c['id']:<22} "
              f"skills={r.get('loaded_skills')} agents={r.get('spawned_agents')} {r['live_problems'] or ''}")
    Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    ran = sum(r["status"] != "ERROR" for r in results)
    plan_ok = sum(r.get("plan_status") == "PASS" for r in results)
    print(f"\nLIVE (executed Skill/Agent calls): {passed}/{ran} passed; {len(results) - ran} errors")
    print(f"PLAN (stated JSON, informational): {plan_ok}/{ran} matched. Report: {args.out}")
    return 0 if ran and passed == ran else 1


if __name__ == "__main__":
    sys.exit(main())
