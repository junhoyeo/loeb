#!/usr/bin/env python3
"""Check that Löb gives the recorded verdict of Lean's kernel on every bundle in cases/.

    python3 bench/differential/check_cases.py [--loeb .build/loeb]

A case with the key `open_issue` in cases.json records a known difference. The script fails when
such a case agrees with Lean, so that the key is removed with the fix.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--loeb", type=Path, default=Path(".build/loeb"))
    loeb = parser.parse_args().loeb.resolve()
    cases = json.loads((CASES / "cases.json").read_text())
    failures = 0
    for case in cases:
        run = subprocess.run([loeb, "import", CASES / case["file"]], capture_output=True, text=True)
        verdict = {0: "accepted", 1: "rejected"}.get(run.returncode, "crashed")
        if verdict == "crashed" or (verdict == case["lean"]) == ("open_issue" in case):
            failures += 1
            print(f"{case['file']}: Lean {case['lean']}, Löb {verdict} {run.stdout}{run.stderr}".rstrip())
    known = sum("open_issue" in case for case in cases)
    print(f"{len(cases)} cases, {known} known differences, {failures} unexpected")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
