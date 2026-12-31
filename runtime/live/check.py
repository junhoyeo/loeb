#!/usr/bin/env python3
"""Run compiled Lean tactics inside real file runs.

usage: python3 runtime/live/check.py LOEB_ELAB [failed], from the root of the repository, with Lean's
library in LEAN_PATH. Accept.lean, Module.lean and Clash.lean must pass as a whole; the false goal
must stay unproved.
SetTerms.lean needs Mathlib: compare it with bench/elab/compare.py --strict.
"""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def run(binary, name):
    p = subprocess.run([binary, str(HERE / name)], text=True, capture_output=True)
    return [json.loads(line) for line in p.stdout.splitlines()][1:]


def check_failed(binary):
    """A failed command leaves no trace: later tactics run, and miss only what they need."""
    rows = {c["name"].split(".")[0]: c["status"] for c in run(binary, "Failed.lean") if c["name"]}
    expected = {"failedTheorem": "`grind` failed", "afterTheorem": "ok", "needsTheorem": "`grind` failed",
                "usesTheorem": "depends on failed failedTheorem", "failedSimp": "`grind` failed", "afterSimp": "ok",
                "needsSimp": "`grind` failed", "failedInstance": "`grind` failed", "afterInstance": "ok",
                "needsInstance": "`grind` failed", "afterNotation": "ok"}
    wrong = {n: rows.get(n) for n, s in expected.items() if s not in (rows.get(n) or "")}
    if wrong:
        sys.exit(f"Failed.lean: {wrong}")
    print("ok: failed commands leave no trace")


def main():
    if sys.argv[2:] == ["failed"]:
        return check_failed(sys.argv[1])
    accept = run(sys.argv[1], "Accept.lean")
    bad = [(c["name"], c["status"]) for c in accept if c["status"] != "ok"]
    broken = run(sys.argv[1], "Reject.lean")[1]
    if len(accept) != 5 or bad:
        sys.exit(f"Accept.lean: {len(accept)} commands, {bad}")
    if broken["declarations"] or "omega could not prove the goal" not in broken["status"]:
        sys.exit(f"Reject.lean: {broken['status']}")
    module = [(c["name"], c["status"]) for c in run(sys.argv[1], "Module.lean")]
    if len(module) != 5 or any(status != "ok" for _, status in module):
        sys.exit(f"Module.lean: {module}")
    clash = [(c["name"], c["status"]) for c in run(sys.argv[1], "Clash.lean")]
    if len(clash) != 5 or any(status != "ok" for _, status in clash):
        sys.exit(f"Clash.lean: {clash}")
    simprocs = [(c["name"], c["status"]) for c in run(sys.argv[1], "Simprocs.lean") if c["status"] != "ok"]
    if simprocs:
        sys.exit(f"Simprocs.lean: {simprocs}")
    print("ok: five declarations accepted, the false goal refused, modules and simprocs accepted")


if __name__ == "__main__":
    main()
