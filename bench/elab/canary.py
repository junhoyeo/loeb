#!/usr/bin/env python3
"""Fast check of fourteen library files against a recorded result, by declaration name.

    canary.sh BASE.json                     prints lost names and newly wrong types
    canary.py --from-survey DIR OUT.json    make BASE.json from a library survey

Exit 0: nothing lost. Exit 1: a lost declaration or a newly wrong type. Exit 2: a file was not
measured (killed, timeout, no reference); this says nothing about the change, so run it again.
The present result is written to .build/canary.json and can serve as the next BASE.json.
A file that BASE.json does not have yet is measured and recorded, not compared.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from compare import CLASSES, HERE, LEAN, SAME_TERMS, audit_types, compare, frontend, lines, split_stream
from declarations import compare_module, describe, digest, unmatched
from library import Budget, reference, run_measured
from type_audit import ALARM

# Module, driver peak in MB on 86ec84a, CPU seconds. The area is what the file is here for.
# A file in which a survey finds a loss that the canary missed is added here.
FILES = {
    "Mathlib.Analysis.Calculus.TangentCone.Basic": (5150, 31),    # auxiliary _simp_ lemmas, compiled tactics
    "Std.Data.DHashMap.Internal.Model": (1250, 13),               # auxiliary proofs and equations, omega
    "Lean.Data.Lsp.LanguageFeatures": (290, 1),                   # deriving, structures
    "Mathlib.Logic.Equiv.Basic": (3100, 40),                      # terms, simps
    "Mathlib.Geometry.Convex.Cone.Pointed": (5150, 25),           # unification, instances
    "Init.Data.Nat.Control": (1070, 9),                           # local recursion
    "Lean.Attributes": (270, 4),                                  # do notation, attributes
    "Init.Data.Order.PackageFactories": (110, 4),                 # factories of the command driver
    "Init.Data.Array.MinMax": (100, 3),                           # native tactics
    "Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract": (140, 1),  # inductive headers
    "Mathlib.Probability.ConditionalProbability": (5450, 31),     # scoped macros, unexpanders
    "Mathlib.AlgebraicGeometry.EllipticCurve.Affine.AddSubMap": (6000, 40),  # numbering of the helper proofs
    "Mathlib.CategoryTheory.Abelian.Preradical.Radical": (2900, 13),  # Category*: universes that a compiled term adds
    "Mathlib.Tactic.DefEqAbuse": (310, 4),                        # syntax, elab and elab_rules commands
}
PYTHON_MB = 150
LIMIT = 300


def source(mod):
    if mod.startswith("Mathlib."):
        root = Path(os.environ["MATHLIB"])
        return root.joinpath(*mod.split(".")).with_suffix(".lean"), root
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    return (prefix/"src/lean").joinpath(*mod.split(".")).with_suffix(".lean"), None


def measure(mod, exe, cache, known):
    """Verdicts without Lean's kernel. It is asked only about types that differ now and did not before."""
    file, mathlib = source(mod)
    ref = [r for r in reference(file, mod, cache) if not r.get("origin")]
    with tempfile.TemporaryDirectory() as tmp:
        out, err = Path(tmp)/"out", Path(tmp)/"err"
        code, peak = run_measured(frontend(exe, file, mathlib), out, err)
        if code not in (0, 1):
            return dict(module=mod, status=f"driver exit {code}", peak_mb=peak)
        _, cmds = split_stream(list(lines(out.read_text())), file)
    rows, _, _ = compare(ref, cmds, lambda pending: [])
    different = {r["name"] for r in rows if r["result"] == "different type"}
    alarms = {}
    if different - set(known):
        alarms = {a["name"]: a["kernel"] for a in audit_types(file, mod, different, cmds, ref) if a["category"] == ALARM}
    counts = Counter(r["result"] for r in rows)
    return dict(module=mod, status="ok", source=digest(file), oracle=digest(HERE/"DumpEnv.lean"), total=len(rows),
                counts={k: counts[k] for k in CLASSES}, unmatched=unmatched(rows), different=sorted(different),
                alarms=alarms, peak_mb=peak)


def from_survey(directory):
    out = {}
    for mod in FILES:
        r = json.loads((directory/f"{mod}.json").read_text())
        out[mod] = dict({k: r[k] for k in ("module", "status", "source", "oracle", "total", "counts", "unmatched")},
                        different=sorted(r["wrong_types"]))
    return out


def judge(old, new):
    lost, wrong, unmeasured = [], [], []
    for mod in FILES:
        a, b = old.get(mod), new[mod]
        if b["status"] != "ok":
            unmeasured.append((mod, b["status"]))
            continue
        if a is None:
            continue
        lost += [(mod, n, describe(after)) for n, _, after in compare_module(a, b)[0]]
        wrong += [(mod, n, k) for n, k in b["alarms"].items() if n not in a["different"]]
    return lost, wrong, unmeasured


def child(mod, args, known, extra=()):
    try:
        p = subprocess.run([sys.executable, __file__, "--one", mod, "--driver", args.driver, "--cache", args.cache, *extra],
                           input=json.dumps(known), text=True, capture_output=True, timeout=LIMIT)
    except subprocess.TimeoutExpired:
        return dict(module=mod, status=f"no result in {LIMIT} s")
    if p.returncode:
        return dict(module=mod, status=f"exit {p.returncode}: {p.stderr.strip()[-200:]}")
    return json.loads(p.stdout)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", nargs="?", type=Path)
    ap.add_argument("--from-survey", nargs=2, type=Path, metavar=("DIR", "OUT"))
    ap.add_argument("--driver", default=".build/loeb-elab")
    ap.add_argument("--cache", default=".build/reference")
    ap.add_argument("--memory", type=float, default=13, help="GB for the drivers that run at the same time; the merge train reserves 14")
    ap.add_argument("--out", type=Path, default=Path(".build/canary.json"))
    ap.add_argument("--one", help=argparse.SUPPRESS)
    ap.add_argument("--reference-only", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.from_survey:
        args.from_survey[1].write_text(json.dumps(from_survey(args.from_survey[0]), ensure_ascii=False, indent=1)+"\n")
        return 0
    if args.one:
        known = json.load(sys.stdin)
        if args.reference_only:
            reference(source(args.one)[0], args.one, args.cache)
            print("{}")
        else:
            print(json.dumps(measure(args.one, str(Path(args.driver).resolve()), args.cache, known), ensure_ascii=False))
        return 0
    if not args.base:
        ap.error("BASE.json required")
    if not Path(args.driver).is_file():
        raise SystemExit(f"no driver at {args.driver}")
    old, begin = json.loads(args.base.read_text()), time.monotonic()
    known = {m: old[m]["different"] if m in old else [] for m in FILES}
    for m in FILES.keys() - old.keys():
        print(f"NOT IN THE BASE {m}: recorded, not compared")
    # Lean needs more memory than most drivers, so the references come first. Later runs find them in the cache.
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda m: child(m, args, [], ["--reference-only"]), FILES))
    ready = time.monotonic()
    budget = Budget(args.memory*1024)
    with ThreadPoolExecutor(len(FILES)) as pool:
        runs = {m: pool.submit(budget, mb+PYTHON_MB, lambda m=m: child(m, args, known[m]))
                for m, (mb, _) in sorted(FILES.items(), key=lambda t: -t[1][1])}
        new = {m: runs[m].result() for m in FILES}
    # Whatever died beside the others gets one run alone.
    for m, r in new.items():
        if r["status"] != "ok":
            new[m] = child(m, args, known[m])
    lost, wrong, unmeasured = judge(old, new)
    for mod, n, why in lost:
        print(f"LOST {mod} {n} -> {why}")
    for mod, n, why in wrong:
        print(f"NEW WRONG TYPE {mod} {n}: {why}")
    for mod, why in unmeasured:
        print(f"NOT MEASURED {mod}: {why}")
    same = lambda rows: sum(sum(r["counts"][k] for k in SAME_TERMS) for m, r in rows.items() if m in old and m in FILES and r["status"] == "ok")
    print(f"canary: {same(old)} -> {same(new)} matched, {len(lost)} lost, {len(wrong)} newly wrong, {len(unmeasured)} not measured; "
          f"{time.monotonic()-begin:.0f} s ({ready-begin:.0f} s references)")
    if not unmeasured:
        args.out.parent.mkdir(exist_ok=True)
        args.out.write_text(json.dumps(new, ensure_ascii=False, indent=1)+"\n")
    return 1 if lost or wrong else 2 if unmeasured else 0


if __name__ == "__main__":
    raise SystemExit(main())
