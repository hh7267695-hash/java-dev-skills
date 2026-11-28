#!/usr/bin/env python3
"""Fail if the repository contains likely secrets, machine-specific absolute paths, or private files.

Usage: python3 scripts/check_repo_hygiene.py [root]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "_to_delete", "build", ".gradle", "target", "node_modules", "__pycache__", "run", ".idea"}
BINARY = {".jar", ".png", ".jpg", ".gif", ".zip", ".class"}
FORBIDDEN_FILES = {".env", "id_rsa", "id_ed25519", "credentials.json", "settings.local.json"}
PATTERNS = {
    "aws-access-key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github-token": re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    "anthropic-key": re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"),
    "openai-style-key": re.compile(r"\bsk-[A-Za-z0-9]{32,}"),
    "private-key": re.compile(r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----"),
    "slack-token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "windows-user-path": re.compile(r"[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9._-]+", re.I),
    "unix-home-path": re.compile(r"/(home|Users)/(?!runner\b|user\b|you\b|<)[a-z][a-z0-9._-]+/", re.I),
    "session-url": re.compile(r"claude\.ai/(code/)?session_[A-Za-z0-9]+"),
}
# Lines that intentionally document the patterns themselves
ALLOW = re.compile(r"re\.compile|PATTERNS|example:|e\.g\.")


def main():
    problems = 0
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        if p.is_file() and p.name in FORBIDDEN_FILES:
            print(f"FORBIDDEN FILE {p.relative_to(ROOT)}"); problems += 1
        if not p.is_file() or p.suffix in BINARY:
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if ALLOW.search(line):
                continue
            for name, rx in PATTERNS.items():
                if rx.search(line):
                    print(f"{name}: {p.relative_to(ROOT)}:{n}: {line.strip()[:120]}"); problems += 1
    print("RESULT:", "FAIL" if problems else "PASS", f"({problems} issue(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
