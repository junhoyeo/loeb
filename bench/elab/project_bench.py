#!/usr/bin/env python3
"""Throughput of `loeb check -j N` on many files, against one `lean` per file with N at a time.

    python3 bench/elab/project_bench.py --loeb .build/loeb --mathlib MATHLIB --out .build/project.json \\
        [--sample 300] [--survey] [--jobs 1 8 24]

A first run of all files finds those that Loeb accepts. Only these are timed: a file that Loeb does not
finish stops early, and that is no speed. Both programs start a file after the files of the list that it
imports, also through other modules. The .olean files are those of Lean.
"""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from functools import cache
import json
import os
from pathlib import Path
import random
import re
import resource
import subprocess
import sys
import time

from compare import HERE, MATHLIB_OPTIONS

IMPORT = re.compile(r"^(?:public )?(?:meta )?import (?:all )?([^\s]+)", re.M)


def timed(run):
    before, start = resource.getrusage(resource.RUSAGE_CHILDREN), time.perf_counter()
    result = run()
    wall, after = time.perf_counter() - start, resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return result, {"wall_s": round(wall, 2), "cpu_s": round(cpu, 2), "load": os.getloadavg()[0]}


def loeb(args, files, jobs):
    p = subprocess.run([args.loeb, "check", *map(str, files), "--old", "-j", str(jobs)], capture_output=True, text=True,
                       cwd=HERE.parent.parent)
    return p.returncode, p.stdout, p.stderr


def order(files, roots):
    """For each file the files of the list that it needs."""
    module = {f: next(".".join(f.relative_to(r).with_suffix("").parts) for r in roots if f.is_relative_to(r)) for f in files}
    chosen = {m: f for f, m in module.items()}

    @cache
    def direct(m):
        source = next((p for r in roots if (p := r.joinpath(*m.split(".")).with_suffix(".lean")).is_file()), None)
        return IMPORT.findall(source.read_text().split("\n/-!")[0]) if source else []

    needs = {}
    for f, m in module.items():
        seen, todo = set(), direct(m)[:]
        while todo:
            d = todo.pop()
            if d not in seen:
                seen.add(d)
                todo += direct(d)
        needs[f] = {chosen[d] for d in seen if d in chosen}
    return needs


def lean(files, needs, jobs, mathlib):
    """Like `lake`: a process per file, after its imports."""
    def one(f):
        options = MATHLIB_OPTIONS if f.is_relative_to(mathlib) else []
        return f, subprocess.run(["lean", *options, str(f)], capture_output=True).returncode
    done, left, failed = set(), list(files), []
    with ThreadPoolExecutor(jobs) as pool:
        running = set()
        while left or running:
            for f in [f for f in left if needs[f] <= done]:
                left.remove(f)
                running.add(pool.submit(one, f))
            finished, running = wait(running, return_when=FIRST_COMPLETED)
            for r in finished:
                f, code = r.result()
                done.add(f)
                if code:
                    failed.append(str(f))
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", required=True, type=os.path.abspath)
    ap.add_argument("--mathlib", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--sample", type=int, default=0, help="files of Mathlib, drawn with a fixed seed")
    ap.add_argument("--survey", action="store_true", help="the files of library-sample.json")
    ap.add_argument("--jobs", type=int, nargs="+", default=[1, 8, 24])
    args = ap.parse_args()
    mathlib = args.mathlib.resolve()
    source = Path(subprocess.check_output(["lean", "--print-prefix"], text=True).strip()).resolve() / "src/lean"
    roots = [mathlib, source]
    files = []
    if args.survey:
        data = json.loads((HERE / "library-sample.json").read_text())
        for m in re.findall(r'"((?:Init|Std|Lean|Mathlib)(?:\.[^"\s]+)+)"', json.dumps(data, ensure_ascii=False)):
            files += [p for r in roots if (p := r.joinpath(*m.split(".")).with_suffix(".lean")).is_file()][:1]
    if args.sample:
        files += random.Random(270127).sample(sorted((mathlib / "Mathlib").rglob("*.lean")), args.sample)
    files = list(dict.fromkeys(files))
    (code, out, err), first = timed(lambda: loeb(args, files, max(args.jobs)))
    accepted = [f for f in files if f"checked: {f}\n" in out]
    blocked = err.count("not checked: ")
    print(f"{len(files)} files: {len(accepted)} accepted, {blocked} blocked by an import, "
          f"{len(files)-len(accepted)-blocked} not finished; exit {code}", first, flush=True)
    if not accepted:
        sys.exit(err[-2000:])
    needs = order(accepted, roots)
    rows, outputs = [], []
    for jobs in args.jobs:
        (code, out, err), a = timed(lambda: loeb(args, accepted, jobs))
        outputs.append((code, out, err))
        failed, b = timed(lambda: lean(accepted, needs, jobs, mathlib))
        rows.append({"jobs": jobs, "loeb": a, "lean": b, "loeb_exit": code, "lean_failed": failed})
        print(rows[-1], flush=True)
    same = all(o == outputs[0] for o in outputs)
    print("output of Loeb is the same for every -j:", same)
    args.out.write_text(json.dumps({"files": [str(f) for f in files], "accepted": [str(f) for f in accepted], "first": first,
                                    "rows": rows, "same_output": same, "stderr": err}, indent=1) + "\n")


if __name__ == "__main__":
    main()
