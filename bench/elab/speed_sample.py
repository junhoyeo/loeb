#!/usr/bin/env python3
"""Find the files on which a comparison of the speed with Lean is fair.

    python3 bench/elab/speed_sample.py --mathlib MATHLIB --loeb-elab .build/loeb-elab --out .build/speed-sample

The candidates are the 80 files of library-sample.json and the 100 files of speed-sample.json (25 of
Lean, 25 of Std, 50 of Mathlib, drawn once with a fixed seed). A file qualifies when loeb-elab
finishes every command and compare.py finds only Lean's own terms. `vm` tells whether the file starts
the machine for Lean's compiled tactics: such a file does not finish without the runtime bundle.

--out keeps one result per file, so an interrupted run continues. Use a new directory per binary.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import time

from compare import HERE, LEAN, SAME_TERMS, absolute, frontend, report
from measure import MODULES
from parser_holdout_sample import stratified

SEED = 270127
SIZES = {"Lean": 25, "Std": 25, "Mathlib": 50}
LIMIT = 120  # seconds


def select(roots, excluded):
    rng, result = random.Random(SEED), []
    for group, size in SIZES.items():
        source, objects = roots[group]
        pool = []
        for p in (source / group).rglob("*.lean"):
            rel = p.relative_to(source)
            name = ".".join(rel.with_suffix("").parts)
            if name not in excluded and (objects / rel.with_suffix(".olean")).is_file():
                pool.append(name)
        result += stratified(pool, size, rng, lambda n: n.split(".")[1])
    return sorted(result)


def finishes(exe, file, mathlib, runtime=None):
    env = {**os.environ, **({"LOEB_RUNTIME_DIR": runtime} if runtime else {})}
    start = time.monotonic()
    p = subprocess.run(frontend(exe, file, mathlib), capture_output=True, text=True, env=env, timeout=LIMIT)
    return p, round(time.monotonic() - start, 2)


def examine(module, exe, roots, mathlib, out):
    saved = out / f"{module}.json"
    if saved.exists():
        return json.loads(saved.read_text())
    group = module.split(".")[0]
    package = mathlib if group == "Mathlib" else None
    file = roots[group][0] / (module.replace(".", "/") + ".lean")
    row = {"module": module, "qualifies": False}
    try:
        p, row["seconds"] = finishes(exe, file, package)
        commands = [c for c in map(json.loads, p.stdout.splitlines()) if "status" in c]
        row.update(exit=p.returncode, commands=len(commands), ok=sum(c["status"] == "ok" for c in commands))
        if p.returncode == 0:
            r = report(file, exe, package)
            row.update(total=r["total"], same=sum(r["counts"][k] for k in SAME_TERMS), qualifies=r["all_same"])
        if row["qualifies"]:
            with tempfile.TemporaryDirectory() as empty:
                row["vm"] = finishes(exe, file, package, empty)[0].returncode != 0
    except subprocess.TimeoutExpired:
        row["exit"] = "timeout"
    except ValueError as e:
        row["harness_error"] = str(e)[-300:]
    saved.write_text(json.dumps(row) + "\n")
    print(row, flush=True)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--loeb-elab", required=True, type=lambda s: str(Path(s).resolve()))
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args()
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    core = (prefix / "src/lean", prefix / "lib/lean")
    roots = {"Init": core, "Std": core, "Lean": core,
             "Mathlib": (args.mathlib, args.mathlib / ".lake/build/lib/lean")}
    survey = json.loads((HERE / "library-sample.json").read_text())["modules"]
    manifest = HERE / "speed-sample.json"
    if not manifest.exists():
        partial = json.loads((HERE / "speed.json").read_text())["partial"]
        manifest.write_text(json.dumps(
            {"seed": SEED, "modules": select(roots, {*survey, *MODULES, *partial})}, indent=1) + "\n")
    modules = survey + json.loads(manifest.read_text())["modules"]
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(lambda m: examine(m, args.loeb_elab, roots, args.mathlib, args.out), modules))
    good = [r for r in rows if r["qualifies"]]
    result = {"complete": sorted(r["module"] for r in good if not r["vm"]),
              "tactics": sorted(r["module"] for r in good if r["vm"])}
    (args.out / "qualified.json").write_text(json.dumps(result, indent=1) + "\n")
    print(f"{len(good)} of {len(rows)} files qualify, {len(result['tactics'])} of them start the VM")


if __name__ == "__main__":
    main()
