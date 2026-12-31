#!/usr/bin/env python3
"""Replay Mathlib modules with the runner of `bench/replay/run.py`.

The runner replays the installed library of Lean under one directory. This front end gives it the
modules of a plan of `mathlib_plan.py` and, as the search path, every root of the module path of
Mathlib: one process `BINARY MODULE ROOT:ROOT:...` per module, one checkpoint per module, the
time and memory limits of the runner.

    python3 bench/replay/mathlib_run.py PLAN --sample --binary .build/lean-probe --out .build/mathlib-sample
    python3 bench/replay/mathlib_run.py PLAN --limit 600 --binary .build/lean-probe --out .build/mathlib-order
    python3 bench/replay/mathlib_run.py PLAN --limit 600 --summary --out .build/mathlib-order

PATTERN selects modules by shell globs on the dotted name, after the sample or the limit.
"""

from __future__ import annotations

import argparse
import asyncio
from fnmatch import fnmatchcase
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402


def lean_prefix() -> Path:
    return Path(subprocess.check_output(
        ["elan", "run", run.TOOLCHAIN, "lean", "--print-prefix"], text=True).strip())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path, help="the JSON of mathlib_plan.py")
    parser.add_argument("pattern", nargs="*", default=["*"], help="shell globs on dotted module names")
    parser.add_argument("--sample", action="store_true", help="the sample of the plan, not its order")
    parser.add_argument("--limit", type=run.positive, help="at most this many modules, in the order of the plan")
    parser.add_argument("--jobs", type=int, choices=[1, 2], default=1)
    parser.add_argument("--timeout", type=run.positive, default=60, help="wall seconds per module")
    parser.add_argument("--mib", type=run.positive, default=2048, help="RSS limit per module")
    parser.add_argument("--out", type=Path, required=True, help="directory of the checkpoints")
    parser.add_argument("--summary", action="store_true", help="only summarize existing checkpoints")
    parser.add_argument("--list", action="store_true", help="print the selected modules")
    parser.add_argument("--binary", type=Path, default=Path(".build/lean-probe"))
    args = parser.parse_args(argv)

    plan = __import__("json").loads(args.plan.read_text())
    roots = [Path(r) for r in plan["roots"]]
    prefix = lean_prefix()
    lib = ":".join(str(r) for r in roots)
    os.environ.update(PATH=f"{prefix}/bin:{os.environ['PATH']}", LEAN_PATH=lib, LEAN_NUM_THREADS="1")
    names = plan["sample"] if args.sample else plan["order"]
    names = [n for n in names if any(fnmatchcase(n, p) for p in args.pattern)]
    if args.limit:
        names = names[:args.limit]
    if not names:
        sys.exit("error: no module selected")
    if args.list:
        print(*names, sep="\n")
        return 0
    binary = args.binary.resolve()
    if not args.summary and not (binary.is_file() and os.access(binary, os.X_OK)):
        sys.exit(f"error: not an executable: {binary}")
    runner = argparse.Namespace(out=args.out, summary=args.summary, jobs=args.jobs,
                                timeout=args.timeout, mib=args.mib, leanchecker=False)
    results = asyncio.run(run.replay(runner, names, binary, lib))
    run.summarize(results, False, None)
    print("Not run:", len(names) - len(results))
    return int(len(names) != len(results) or any(row["status"] != "complete" for row in results))


if __name__ == "__main__":
    sys.exit(main())
