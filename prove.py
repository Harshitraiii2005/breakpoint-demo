"""Run breakpoint on this repo and check that every bug in planted-bugs.json was caught.

Usage: python prove.py          (needs `breakpoint` on PATH: pipx install breakpoint-scan; network for CVEs)
"""
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
exe = shutil.which("breakpoint")
if not exe:
    sys.exit("breakpoint is not installed: pipx install breakpoint-scan")

scan = subprocess.run([exe, "scan", str(HERE), "--deps", "--format", "json"], capture_output=True, text=True)
found = Counter((f["rule"], f["file"]) for f in json.loads(scan.stdout)["findings"])
planted = json.loads((HERE / "planted-bugs.json").read_text())

out = sys.stdout.write
caught = missed = 0
for bug in planted:
    key, need = (bug["rule"], bug["file"]), bug["count"]
    got = min(found[key], need)
    found[key] -= got
    caught += got
    missed += need - got
    if got < need:
        out(f"  MISSED  {bug['rule']:<24} {bug['file']}  ({bug['bug']})\n")

extra = sorted(k for k, n in found.items() for _ in range(n))
out(f"\nplanted bugs caught: {caught}/{caught + missed}\n")
out(f"findings not in the planted list: {len(extra)}\n")
for rule, file in extra:
    out(f"  extra   {rule:<24} {file}\n")
sys.exit(1 if missed else 0)
