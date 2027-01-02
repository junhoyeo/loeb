#!/usr/bin/env python3
"""Run loeb-replay-olean on every compiled module below a directory, one at a time.

    python3 replay/sweep.py ROOT... [--prefix Init] [--deep] [--jobs-output FILE] [-- ARG...]

Each run's JSON lines go to the output file (JSONL, one run per line); the summary on stdout
counts modules by outcome and lists the reasons that were not accepted.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter


def modules(roots, prefix):
    names = []
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames.sort()
            for name in sorted(filenames):
                if name.endswith(".olean"):
                    rel = os.path.relpath(os.path.join(dirpath, name), root)[:-len(".olean")]
                    mod = rel.replace(os.sep, ".")
                    if mod.startswith(prefix):
                        names.append(mod)
    return sorted(set(names))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--binary", default=".build/loeb-replay-olean")
    ap.add_argument("--prefix", default="")
    ap.add_argument("--output", default=".build/replay-sweep.jsonl")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("rest", nargs="*", help="extra arguments for the binary")
    args = ap.parse_args()
    runs = modules(args.roots, args.prefix)
    if args.limit:
        runs = runs[: args.limit]
    outcomes = Counter()
    reasons = Counter()
    slow = []
    with open(args.output, "w") as out:
        for i, mod in enumerate(runs):
            before = time.time()
            cmd = ["nice", args.binary, mod] + sum([["--search", r] for r in args.roots], []) + args.rest
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
                rows = [json.loads(line) for line in p.stdout.splitlines() if line.startswith("{")]
            except subprocess.TimeoutExpired:
                p, rows = None, []
            totals = rows[-1]["totals"] if rows and "totals" in rows[-1] else None
            elapsed = time.time() - before
            if p is None:
                kind = "timeout"
            elif p.returncode == 2:
                kind = "import-error"
            elif p.returncode == 0:
                kind = "accepted"
            else:
                kind = "failed"
            outcomes[kind] += 1
            for row in rows:
                if "rejected" in row:
                    reasons["rejected " + row["rejected"] + " " + row["name"]] += 1
                elif "unsupported" in row:
                    reasons["unsupported " + row["unsupported"][:140]] += 1
            if totals:
                slow.append((totals.get("import_ms", 0) + totals.get("graph_ms", 0) + totals.get("check_ms", 0), mod, totals))
            out.write(json.dumps({"module": mod, "kind": kind, "code": p.returncode if p else None,
                                  "elapsed": elapsed, "rows": rows, "stderr": (p.stderr[-2000:] if p else "")}) + "\n")
            out.flush()
            if (i + 1) % 25 == 0:
                print(f"{i + 1}/{len(runs)} {dict(outcomes)}", flush=True)
    print(json.dumps({"modules": len(runs), "outcomes": dict(outcomes)}))
    for why, n in reasons.most_common(60):
        print(f"{n:6d} {why}")
    slow.sort(reverse=True)
    print("slowest:")
    for ms, mod, _ in slow[:10]:
        print(f"{ms:8d} ms {mod}")


if __name__ == "__main__":
    main()
