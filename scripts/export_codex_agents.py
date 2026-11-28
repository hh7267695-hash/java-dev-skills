#!/usr/bin/env python3
"""Generate Codex custom-agent TOML files (codex/agents/*.toml) from .claude/agents/*.md.

Codex agent fields used: name, description, developer_instructions (required by Codex).
Tool allowlists cannot be expressed in Codex agent files (sandbox/approval are inherited
from the parent session), so read-only agents get that rule in their instructions.
Usage: python3 scripts/export_codex_agents.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_skills import AGENTS, split_frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "codex" / "agents"
READ_ONLY = {"code-reviewer", "java-researcher", "security-engineer"}


def toml_basic(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(md: Path) -> tuple[str, str]:
    fm, body = split_frontmatter(md)
    name = fm["name"]
    instructions = body.strip().replace(".claude/skills/<name>/SKILL.md` (Codex: `.agents/skills/`)", ".agents/skills/<name>/SKILL.md`")
    preload = fm.get("skills") or []
    if preload:
        instructions = ("Before starting, read these skills: " + ", ".join(f"`.agents/skills/{s}/SKILL.md`" for s in preload)
                        + ".\n\n" + instructions)
    if name in READ_ONLY:
        instructions = "Read-only role: do not create, edit or delete files.\n\n" + instructions
    if "'''" in instructions:
        raise ValueError(f"{md.name}: body contains ''' which cannot be a TOML literal string")
    text = (f"# Generated from .claude/agents/{md.name} by scripts/export_codex_agents.py. Do not edit.\n"
            f"name = {toml_basic(name.replace('-', '_'))}\n"
            f"description = {toml_basic(' '.join(str(fm['description']).split()))}\n"
            f"developer_instructions = '''\n{instructions}\n'''\n")
    return name.replace("-", "_") + ".toml", text


def main():
    check = "--check" in sys.argv
    files = dict(render(p) for p in sorted(AGENTS.glob("*.md")))
    if check:
        existing = {p.name: p.read_text(encoding="utf-8") for p in OUT.glob("*.toml")} if OUT.is_dir() else {}
        ok = existing == files
        print("codex agents up to date" if ok else "codex agents outdated: run python3 scripts/export_codex_agents.py")
        return 0 if ok else 1
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in set(p.name for p in OUT.glob("*.toml")) - set(files):
        (OUT / stale).unlink()
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
