#!/usr/bin/env python3
"""Check a single feature or the full suite. The first line records real Lean's verdict."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from compare import EXACT, HERE, LEAN, absolute, frontend, lean, lines, module_name, report, split_stream

ROOT = HERE / "features"


def exercise(file, exe, mathlib, out):
    expected = {"-- lean: accept": True, "-- lean: reject": False}[file.read_text().splitlines()[0]]
    cmd = [*LEAN, "-R", str(ROOT), "--json"]
    if out and expected:
        rel = file.relative_to(ROOT).with_suffix(".olean")
        target = out / ".lake/build/lib/lean" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        cmd += ["-o", str(target)]
    result = subprocess.run([*cmd, str(file)], text=True, capture_output=True)
    accepted = result.returncode == 0
    errors = []
    for line in (result.stdout + "\n" + result.stderr).splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and row.get("severity") == "error":
            errors.append(row)
    state = ("accept" if accepted else "reject") if (accepted or (result.returncode == 1 and errors)) else "tool error"
    row = dict(file=str(file.relative_to(ROOT)), lean=state, expected="accept" if expected else "reject")
    if state != row["expected"]:
        row["diagnostic"] = (result.stdout + result.stderr)[-1200:]
    if exe:
        ref = lean([file, module_name(file, mathlib)]) if accepted else None
        for recovery in (False, True):
            key = "recovery" if recovery else "loeb"
            if accepted:
                r = report(file, exe, mathlib, trust_olean=recovery, reference=ref)
                row[key] = (("exact" if r["counts"][EXACT] == r["total"] else "same up to names and flags")
                               if r["all_same"] else "incomplete")
                row["recovery_counts" if recovery else "counts"] = r["counts"]
            else:
                p = subprocess.run(frontend(exe, file, mathlib) + (["--trust-olean"] if recovery else []),
                                   text=True, capture_output=True)
                _, rows = split_stream(list(lines(p.stdout)), file)
                # A crash, unsupported feature or missing stream is not agreement.
                # Match the location of an actual Lean error. An import failure on
                # a file with an unrelated type error is not agreement.
                source_lines = file.read_text().splitlines(keepends=True)
                offsets = []
                for err in errors:
                    pos = err.get("pos", {})
                    ln, col = pos.get("line", 0), pos.get("column", 0)
                    if 1 <= ln <= len(source_lines):
                        offsets.append(len(("".join(source_lines[:ln-1]) + source_lines[ln-1][:col]).encode()))
                def at_error(r):
                    start, end = r.get("start"), r.get("end")
                    return (type(start) is int and type(end) is int and
                            any(start <= i <= end for i in offsets))
                statuses = {r["status"].partition(":")[0] for r in rows if at_error(r)}
                row[key] = ("reject" if p.returncode in (0, 1) and "error" in statuses and
                               statuses <= {"ok", "accepted", "success", "error"} else "incomplete")
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("filter", nargs="?", default="", help="substring of relative path")
    ap.add_argument("--loeb-elab", help="also exercise this source elaborator")
    ap.add_argument("--mathlib", type=absolute)
    ap.add_argument("--replay", action="store_true", help="second-check the accepted named theorem fixtures")
    args = ap.parse_args()
    counts = Counter()
    modules = []
    bad = False
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        (project/"lean-toolchain").write_text("leanprover/lean4:v4.35.0\n")
        for file in sorted(ROOT.rglob("*.lean")):
            if args.filter not in str(file.relative_to(ROOT)):
                continue
            row = exercise(file, args.loeb_elab, args.mathlib, project if args.replay else None)
            if row["lean"] == "accept" and re.search(r"\btheorem\b", file.read_text()):
                modules.append(".".join(file.relative_to(ROOT).with_suffix("").parts))
            counts[row["lean"]] += 1
            bad |= row["lean"] != row["expected"] or row.get("loeb") == "incomplete"
            print(json.dumps(row, ensure_ascii=False), flush=True)
        if args.replay and modules:
            tool = Path.home()/".local/bin/loeb-replay"
            p = subprocess.run([tool, *modules, "--project", tmp, "--json"], text=True, capture_output=True)
            print(p.stdout or p.stderr, file=sys.stderr)
            if p.returncode not in (0, 2):
                bad = True
            elif p.returncode == 2 and not bad:
                return 2
    print(dict(counts), file=sys.stderr)
    return int(bad or not counts)


if __name__ == "__main__":
    raise SystemExit(main())
