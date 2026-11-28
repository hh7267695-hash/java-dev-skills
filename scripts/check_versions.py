#!/usr/bin/env python3
"""Reproducibility lint for the example builds (offline; does not contact repositories).

Fails on: dynamic versions (+, latest.*, open ranges), unpinned Maven plugins, mismatched
Minecraft/Paper versions between build files and metadata, missing wrapper version.
Warns on: -SNAPSHOT build plugins and missing wrapper checksums (cannot be added offline).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
EX = ROOT / "examples"
errors, warnings = [], []

DYNAMIC = re.compile(r"""["'][\w.\-]+:[\w.\-]+:[^"']*(\+|latest\.|\[|\()[^"']*["']""")
for f in list(EX.rglob("*.gradle")) + list(EX.rglob("*.gradle.kts")):
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if DYNAMIC.search(line):
            errors.append(f"dynamic version: {f.relative_to(ROOT)}:{n}: {line.strip()}")

for pom in EX.rglob("pom.xml"):
    t = pom.read_text(encoding="utf-8")
    for m in re.finditer(r"<plugin>(.*?)</plugin>", t, re.S):
        if "<version>" not in m.group(1):
            errors.append(f"unpinned Maven plugin in {pom.relative_to(ROOT)}")
    if "project.build.outputTimestamp" not in t:
        errors.append(f"{pom.relative_to(ROOT)}: missing project.build.outputTimestamp")

for props in EX.rglob("gradle/wrapper/gradle-wrapper.properties"):
    t = props.read_text(encoding="utf-8")
    if not re.search(r"gradle-\d+\.\d+(\.\d+)?-bin\.zip", t):
        errors.append(f"{props.relative_to(ROOT)}: wrapper version not pinned")
    m = re.search(r"^distributionSha256Sum=([0-9a-f]+)\s*$", t, re.M)
    if not m:
        errors.append(f"{props.relative_to(ROOT)}: no distributionSha256Sum (./gradlew wrapper --gradle-distribution-sha256-sum <sha>)")
    elif len(m.group(1)) != 64:
        errors.append(f"{props.relative_to(ROOT)}: distributionSha256Sum is not a 64-char SHA-256")
    if "validateDistributionUrl=true" not in t:
        errors.append(f"{props.relative_to(ROOT)}: validateDistributionUrl=true missing")

fab = EX / "fabric-example-mod"
if fab.is_dir():
    gp = dict(l.split("=", 1) for l in (fab / "gradle.properties").read_text().splitlines() if "=" in l and not l.startswith("#"))
    mod = json.loads((fab / "src/main/resources/fabric.mod.json").read_text(encoding="utf-8"))
    if mod["depends"]["minecraft"].lstrip("~>=") != gp["minecraft_version"]:
        errors.append("fabric.mod.json minecraft dependency != gradle.properties minecraft_version")
    if mod["depends"]["fabricloader"].lstrip(">=") != gp["loader_version"]:
        errors.append("fabric.mod.json fabricloader != gradle.properties loader_version")
    if not gp["fabric_api_version"].endswith("+" + gp["minecraft_version"]):
        errors.append("fabric_api_version is not built for minecraft_version")
    if gp["loom_version"].endswith("-SNAPSHOT"):
        warnings.append("Fabric Loom is a -SNAPSHOT (only form published for 26.x); record resolved version for releases")

pap = EX / "paper-example-plugin"
if pap.is_dir():
    api = re.search(r'paper-api:([\w.\-]+)"', (pap / "build.gradle.kts").read_text()).group(1)
    yml = re.search(r"api-version:\s*'([^']+)'", (pap / "src/main/resources/plugin.yml").read_text()).group(1)
    if not api.startswith(yml + ".build."):
        errors.append(f"plugin.yml api-version {yml} does not match paper-api {api}")

for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("RESULT:", "FAIL" if errors else "PASS", f"({len(errors)} error(s), {len(warnings)} warning(s))")
sys.exit(1 if errors else 0)
