#!/usr/bin/env python3
"""The import alone, Loeb against Lean: CPU, memory and instructions of files without a command.

    python3 bench/elab/speed_imports.py --mathlib MATHLIB --loeb-elab .build/loeb-elab [--before OLD] --out imports.json

A `module` file is the header of the Mathlib file with that name, so it imports what that file does.
A plain file has only `import NAME`, or no line at all, and then gets `Init`. A plain file sees the
private parts of all modules, so it loads more. The programs run in turns, after a run that is not
counted; the medians count. A program that does not accept a file ends the measurement.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

from compare import MATHLIB_OPTIONS, absolute, frontend
from speed import TOOLCHAIN, absolute_or_here, alternate, environment, medians

MODULES = ["Mathlib.Analysis.Calculus.TangentCone.Basic", "Mathlib.RingTheory.MvPolynomial.Symmetric.Defs",
           "Mathlib.Topology.Algebra.Order.Field", "Mathlib.Logic.Relation"]
PLAIN = [MODULES[0], MODULES[3], None]


def header(command, source, env):
    """The source up to its first command. The driver stops there, the rest can take minutes."""
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env) as p:
        for row in map(json.loads, p.stdout):
            if "status" in row:
                p.kill()
                return source[:row["start"]]
    raise ValueError("no command")


def table(rows):
    print("| Header | CPU | Wall | Instructions | Footprint | Resident |\n| --- | --- | --- | --- | --- | --- |")
    for r in rows:
        cell = lambda k, unit, digits: " / ".join(f"{m[k] / unit:.{digits}f}" for m in r["median"].values())
        print(f"| {r['file']} | {cell('cpu_s', 1, 2)} s | {cell('wall_s', 1, 2)} s | {cell('instructions', 1e9, 2)} G "
              f"| {cell('footprint', 1e6, 0)} MB | {cell('resident', 1e6, 0)} MB |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--loeb-elab", required=True, type=absolute_or_here)
    ap.add_argument("--before", type=absolute_or_here, help="loeb-elab of an older base")
    ap.add_argument("--repeats", type=int, default=9)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    lean = subprocess.check_output([*TOOLCHAIN, "--print-prefix"], text=True).strip() + "/bin/lean"
    env, rows = environment(args.mathlib), []
    with tempfile.TemporaryDirectory() as tmp:
        for kind, module in [*(("module", m) for m in MODULES), *(("plain", m) for m in PLAIN)]:
            file = args.mathlib / ((module or MODULES[0]).replace(".", "/") + ".lean")
            elab = frontend(args.loeb_elab, file, args.mathlib)
            source = header(elab, file.read_bytes(), env) if kind == "module" else \
                f"import {module}\n".encode() if module else b""
            head = Path(tmp) / "Header.lean"
            head.write_bytes(source)
            programs = {"loeb_elab": [args.loeb_elab, str(head), *elab[2:]],
                        "lean": [lean, *MATHLIB_OPTIONS, str(head)]}
            if args.before:
                programs = {"before": [args.before, str(head), *elab[2:]], **programs}
            load = os.getloadavg()
            samples, outputs = alternate(programs, env, args.repeats)
            if any(runs[0]["exit"] for runs in samples.values()):
                raise SystemExit(f"{kind} {module}: {outputs}")
            rows.append({"file": f"{kind}, {module or 'no import'}", "source": source.decode(), "load": [load, os.getloadavg()], "finished": time.time(),
                         "median": medians(samples), "samples": samples})
            args.out.write_text(json.dumps(rows, indent=1) + "\n")
    print("Every cell: " + " / ".join(rows[0]["median"]) + "\n")
    table(rows)


if __name__ == "__main__":
    main()
