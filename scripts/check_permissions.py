#!/usr/bin/env python3
"""Check that scripts will run on Linux CI regardless of how the repo was checked out.

Fails if: a shell script/gradlew lacks a shebang or has CRLF line endings; a CI job runs
./gradlew or ./install.sh without first running scripts/fix_permissions.sh; .gitattributes
does not force LF for *.sh and gradlew; inside a Git repo, an executable is not 100755 in the index.
Usage: python3 scripts/check_permissions.py [root]
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
errors = []
targets = [p for p in ROOT.rglob("*") if p.is_file() and "_to_delete" not in p.parts and ".git" not in p.parts
           and (p.suffix == ".sh" or p.name == "gradlew")]
for p in targets:
    data = p.read_bytes()
    rel = p.relative_to(ROOT)
    if not data.startswith(b"#!"):
        errors.append(f"{rel}: missing shebang")
    if b"\r\n" in data:
        errors.append(f"{rel}: CRLF line endings (breaks /usr/bin/env bash)")

ga = ROOT / ".gitattributes"
gat = ga.read_text(encoding="utf-8") if ga.exists() else ""
for pattern in ("*.sh text eol=lf", "gradlew text eol=lf"):
    if pattern not in gat:
        errors.append(f".gitattributes: missing '{pattern}'")

for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
    text = wf.read_text(encoding="utf-8")
    for job in re.split(r"\n  (?=[a-zA-Z0-9_-]+:\n)", text.split("\njobs:", 1)[-1]):
        uses = re.search(r"\./(gradlew|install\.sh)\b", job)
        fix = job.find("fix_permissions.sh")
        if uses and (fix == -1 or fix > uses.start()):
            name = job.strip().split(":", 1)[0]
            errors.append(f"{wf.name}: job '{name}' runs ./{uses.group(1)} before scripts/fix_permissions.sh")

try:
    inside = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--is-inside-work-tree"],
                            capture_output=True, text=True).stdout.strip() == "true"
except FileNotFoundError:
    inside = False
if inside:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-s"], capture_output=True, text=True).stdout
    modes = {line.split("\t", 1)[1]: line.split()[0] for line in out.splitlines() if "\t" in line}
    for p in targets:
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        if rel in modes and modes[rel] != "100755":
            errors.append(f"{rel}: Git index mode {modes[rel]} (run bash scripts/fix_permissions.sh --git-index)")

for e in errors:
    print("ERROR", e)
print("RESULT:", "FAIL" if errors else "PASS", f"({len(targets)} scripts checked{', git index checked' if inside else ''})")
sys.exit(1 if errors else 0)
