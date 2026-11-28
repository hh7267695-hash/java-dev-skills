#!/usr/bin/env python3
"""Validate skills and agents against the Agent Skills spec and Claude Code conventions.

Checks per skill: SKILL.md exists, frontmatter starts on line 1, YAML parses, `name` matches
folder and spec (lowercase a-z0-9 and single hyphens, <=64 chars, no reserved words),
`description` present and <= 1024 chars, only portable frontmatter keys, body has content,
body <= 500 lines, relative links resolve, code fences balanced.
Checks per agent: frontmatter with name/description, preloaded skills exist.
Requires PyYAML only if available; falls back to a minimal parser otherwise.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".claude" / "skills"
AGENTS = ROOT / ".claude" / "agents"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
AGENT_KEYS = {"name", "description", "tools", "disallowedTools", "model", "permissionMode", "skills", "mcpServers",
              "hooks", "maxTurns", "memory", "effort", "isolation", "background", "omitClaudeMd", "color",
              "autoCompactWindow", "initialPrompt"}

try:
    import yaml  # type: ignore

    def parse_yaml(text):
        return yaml.safe_load(text) or {}
except ImportError:  # minimal fallback: key: value and simple lists
    def parse_yaml(text):
        data, key = {}, None
        for line in text.splitlines():
            if not line.strip():
                continue
            if line.startswith("  - ") and key:
                data.setdefault(key, []).append(line[4:].strip())
            elif ":" in line and not line.startswith(" "):
                key, _, val = line.partition(":")
                key, val = key.strip(), val.strip()
                data[key] = val if val else []
        return data


def split_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("frontmatter must start with '---' on line 1")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("unterminated frontmatter")
    return parse_yaml(text[4:end]), text[end + 5:]


def check_skill(d, errors):
    f = d / "SKILL.md"
    if not f.is_file():
        errors.append(f"{d.name}: missing SKILL.md"); return
    try:
        fm, body = split_frontmatter(f)
    except Exception as e:  # noqa: BLE001
        errors.append(f"{d.name}: {e}"); return
    name = fm.get("name")
    if name != d.name:
        errors.append(f"{d.name}: name '{name}' must equal folder name")
    if not isinstance(name, str) or not NAME_RE.match(name or "") or len(name) > 64:
        errors.append(f"{d.name}: invalid name format")
    if name and ("anthropic" in name or "claude" in name):
        errors.append(f"{d.name}: reserved word in name")
    desc = fm.get("description")
    if not isinstance(desc, str) or len(desc.strip()) < 40:
        errors.append(f"{d.name}: description missing or too short")
    elif len(desc) > 1024:
        errors.append(f"{d.name}: description > 1024 chars ({len(desc)})")
    elif not re.search(r"\buse (first |only )?(when|at|for|before|to)\b", desc.lower()):
        errors.append(f"{d.name}: description should say when to use the skill")
    extra = set(fm) - PORTABLE_KEYS
    if extra:
        errors.append(f"{d.name}: non-portable frontmatter keys {sorted(extra)}")
    comp = fm.get("compatibility")
    if comp is not None and len(str(comp)) > 500:
        errors.append(f"{d.name}: compatibility > 500 chars")
    lines = body.strip().splitlines()
    if len(lines) < 20:
        errors.append(f"{d.name}: body too thin ({len(lines)} lines)")
    if len(lines) > 500:
        errors.append(f"{d.name}: body > 500 lines; move detail to references/")
    if len(body) > 20000:  # ~5000 tokens, the Agent Skills recommendation for SKILL.md bodies
        errors.append(f"{d.name}: body ~{len(body)//4} tokens > 5000; move detail to references/")
    if len(desc or "") > 320:
        errors.append(f"{d.name}: description {len(desc)} chars; keep <= 320 to limit always-on context")
    if body.count("```") % 2:
        errors.append(f"{d.name}: unbalanced code fences")
    if "checklist" not in body.lower():
        errors.append(f"{d.name}: missing checklist section")
    for link in re.findall(r"\]\(((?!https?://|#)[^)]+)\)", body):
        if not (d / link).exists():
            errors.append(f"{d.name}: broken relative link {link}")


def check_agent(f, skill_names, errors):
    try:
        fm, body = split_frontmatter(f)
    except Exception as e:  # noqa: BLE001
        errors.append(f"agent {f.name}: {e}"); return
    for k in ("name", "description"):
        if not fm.get(k):
            errors.append(f"agent {f.name}: missing {k}")
    if ":" in str(fm.get("name", "")):
        errors.append(f"agent {f.name}: ':' not allowed in name")
    unknown = set(fm) - AGENT_KEYS
    if unknown:
        errors.append(f"agent {f.name}: unknown keys {sorted(unknown)}")
    if len(fm.get("skills") or []) > 2:
        errors.append(f"agent {f.name}: preloads > 2 skills (each costs context on every spawn)")
    for s in fm.get("skills") or []:
        if s not in skill_names:
            errors.append(f"agent {f.name}: preloads unknown skill '{s}'")
    if len(body.strip().splitlines()) < 10:
        errors.append(f"agent {f.name}: body too thin")


def main():
    errors = []
    dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for d in dirs:
        check_skill(d, errors)
    names = {d.name for d in dirs}
    agents = sorted(AGENTS.glob("*.md"))
    for a in agents:
        check_agent(a, names, errors)
    seen = {}
    for a in agents:
        n = split_frontmatter(a)[0].get("name")
        if n in seen:
            errors.append(f"duplicate agent name {n}")
        seen[n] = a
    print(f"skills checked: {len(dirs)}  agents checked: {len(agents)}")
    for e in errors:
        print("ERROR", e)
    print("RESULT:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
