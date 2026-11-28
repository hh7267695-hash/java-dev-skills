#!/usr/bin/env python3
"""Detect overlapping skills: word-shingle Jaccard similarity of descriptions and bodies.

Fails if any pair exceeds the thresholds (descriptions 0.30, bodies 0.20) and prints the top pairs.
"""
import itertools
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_skills import SKILLS, split_frontmatter  # noqa: E402

STOP = set("a an the and or of to in for with on by is are be as at it this that use when from not into vs".split())


def shingles(text, n):
    words = [w for w in re.findall(r"[a-z0-9]+", re.sub(r"```.*?```", " ", text.lower(), flags=re.S)) if w not in STOP]
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def main():
    data = {}
    for d in sorted(SKILLS.iterdir()):
        fm, body = split_frontmatter(d / "SKILL.md")
        data[d.name] = (shingles(fm["description"], 2), shingles(body, 3))
    pairs = []
    for (a, (da, ba)), (b, (db, bb)) in itertools.combinations(data.items(), 2):
        pairs.append((jaccard(da, db), jaccard(ba, bb), a, b))
    bad = [p for p in pairs if p[0] > 0.30 or p[1] > 0.20]
    print("top description overlaps:")
    for p in sorted(pairs, reverse=True)[:5]:
        print(f"  desc={p[0]:.2f} body={p[1]:.2f}  {p[2]} <> {p[3]}")
    print("top body overlaps:")
    for p in sorted(pairs, key=lambda x: -x[1])[:5]:
        print(f"  desc={p[0]:.2f} body={p[1]:.2f}  {p[2]} <> {p[3]}")
    print("RESULT:", "FAIL" if bad else "PASS", f"({len(pairs)} pairs, {len(bad)} above threshold)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
