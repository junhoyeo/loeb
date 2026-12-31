#!/usr/bin/env python3
"""The slow declarations: the time of Lean's kernel for each declaration, then the time of Löb.

Step 1 runs `mathlib_kernel_time.lean` on each module and keeps its lines. Step 2 takes the
declarations with the longest kernel time and runs the replay binary on each one alone
(`BINARY MODULE LIB DECLARATION`), with the wall time. What is slow in Löb is read from the two
times and the verdict.

    python3 bench/replay/mathlib_slow.py PLAN --out DIR --modules A B C [--binary .build/lean-probe]
    python3 bench/replay/mathlib_slow.py PLAN --out DIR [--top 30] [--timeout 600]
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "mathlib_kernel_time.lean"


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def lean_times(module: str, lib: str, out: Path, timeout: float | None) -> list[dict] | None:
    """The lines of the Lean script for `module`; None when there are none and `timeout` is too."""
    path = out / "lean" / f"{module}.jsonl"
    if not path.is_file():
        if timeout is None:
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        env = {**os.environ, "LEAN_PATH": lib, "LEAN_NUM_THREADS": "1"}
        with tmp.open("w") as sink:
            try:
                subprocess.run(["nice", "elan", "run", "leanprover/lean4:v4.35.0", "lean", "--run",
                                str(SCRIPT), module], stdout=sink, stderr=subprocess.DEVNULL,
                               env=env, timeout=timeout, check=False)
            except subprocess.TimeoutExpired:
                return None
        if not any('"summary"' in line for line in tmp.read_text().splitlines()):
            tmp.unlink()
            return None
        tmp.replace(path)
    rows = load_jsonl(path)
    return [r for r in rows if "summary" not in r]


def loeb_time(binary: Path, module: str, lib: str, name: str, out: Path, timeout: float) -> dict | None:
    path = out / "loeb" / module / f"{name}.json"
    if path.is_file():
        return json.loads(path.read_text())
    path.parent.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    try:
        proc = subprocess.run(["nice", str(binary), module, lib, name], capture_output=True,
                              text=True, timeout=timeout)
        seconds = round(time.monotonic() - start, 3)
        try:
            report = json.loads(proc.stdout)
        except ValueError:
            report = {"cause": proc.stderr[-300:] or proc.stdout[-300:], "rejected": 0, "unsupported": 0,
                      "accepted": 0, "complete": False, "phase": "crash", "target": name}
        row = {"module": module, "name": name, "seconds": seconds, "exit": proc.returncode, "report": report}
    except subprocess.TimeoutExpired:
        row = {"module": module, "name": name, "seconds": timeout, "exit": None,
               "report": {"cause": f"timeout after {timeout:g}s", "phase": "timeout", "target": name}}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, sort_keys=True) + "\n")
    tmp.replace(path)
    return row


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="directory of the measurements")
    parser.add_argument("--modules", nargs="*", help="modules to measure; default: the modules of the plan's sample")
    parser.add_argument("--lib", help="the module path ROOT:ROOT:...; default: the roots of the plan")
    parser.add_argument("--binary", type=Path, default=Path(".build/lean-probe"))
    parser.add_argument("--top", type=int, default=30, help="declarations to time in Löb (default: %(default)s)")
    parser.add_argument("--lean-timeout", type=float, default=900.0)
    parser.add_argument("--timeout", type=float, default=600.0, help="wall seconds per Löb run")
    parser.add_argument("--lean-only", action="store_true", help="only step 1")
    parser.add_argument("--loeb-only", action="store_true", help="only step 2, from the lines kept")
    args = parser.parse_args(argv)

    plan = json.loads(args.plan.read_text())
    lib = args.lib or ":".join(plan["roots"])
    modules = args.modules or plan["sample"]
    args.out.mkdir(parents=True, exist_ok=True)
    if not args.loeb_only:
        for module in modules:
            rows = lean_times(module, lib, args.out, args.lean_timeout)
            print(module, "lean", "failed" if rows is None else f"{len(rows)} declarations", file=sys.stderr, flush=True)
    if args.lean_only:
        return 0
    rows = [row for module in modules for row in (lean_times(module, lib, args.out, None) or [])]
    rows.sort(key=lambda r: -r["ns"])
    table = []
    for row in rows[:args.top]:
        result = loeb_time(args.binary.resolve(), row["module"], lib, row["name"], args.out, args.timeout)
        table.append((row, result))
        print(f"{row['ns'] / 1e6:9.1f} ms Lean  {result['seconds']:8.3f} s Löb  {row['kind']:6} "
              f"{result['report'].get('cause') or 'accepted':40} {row['module']}.{row['name']}",
              file=sys.stderr, flush=True)
    (args.out / "slow.json").write_text(json.dumps(
        [{"module": r["module"], "name": r["name"], "kind": r["kind"], "lean_ns": r["ns"], **l}
         for r, l in table], indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
