#!/usr/bin/env python3
"""Time `loeb import -j N` on files, one process at a time, and compare every output with `-j 1`.

    python3 bench/parallel/scale.py --loeb .build/loeb [--workers 1,2,4,8] [--runs 5] [--list FILE] FILE...

For each number of threads the report has the sum over the files of the best wall time. Exit
status 1 when an output or an exit status differs from the one with `-j 1`.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loeb", default=".build/loeb")
    ap.add_argument("--workers", default="1,2,4,8,16,32")
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--corpus", type=Path, help="all *.ndjson files of a directory")
    ap.add_argument("--together", action="store_true", help="all files in one process")
    ap.add_argument("files", nargs="*", type=Path)
    args = ap.parse_args()
    files = args.files + (sorted(args.corpus.glob("*.ndjson")) if args.corpus else [])
    counts = [int(n) for n in args.workers.split(",")]
    best = {n: 0.0 for n in counts}
    different = 0
    for group in [files] if args.together else [[f] for f in files]:
        path = group[0]
        want = None
        times = {n: [] for n in counts}
        # The runs of the different numbers take turns, so that they see the same machine.
        for _ in range(args.runs):
            for n in [1] * (1 not in counts) + counts:
                start = time.perf_counter()
                run = subprocess.run([args.loeb, "import", *map(str, group), "-j", str(n)], capture_output=True)
                took = time.perf_counter() - start
                got = (run.returncode, run.stdout, run.stderr)
                want = want or got
                if got != want:
                    different += 1
                    print(f"{path} -j {n}: {str(got)[:500]}, with -j 1: {str(want)[:500]}")
                if n in times:
                    times[n].append(took)
        for n in counts:
            best[n] += min(times[n])
    first = best[counts[0]]
    print(f"{len(files)} files, best of {args.runs} runs, {different} different outputs")
    for n in counts:
        print(f"  -j {n:<3} {best[n] * 1000:10.1f} ms   x{first / best[n]:.2f}")
    return 1 if different else 0


if __name__ == "__main__":
    sys.exit(main())
