#!/usr/bin/env python3
"""Time `loeb check` against `lean` on files that match completely, in alternating order."""
import argparse
import json
import os
from pathlib import Path
from statistics import median
import subprocess

from compare import LEAN, MATHLIB_OPTIONS, absolute, lean_lib, report
from declarations import digest
from measure import run


def summary(samples):
    """Medians, ranges, and the ratio of each adjacent pair (Löb / Lean)."""
    out = {}
    for unit in ("wall_ms", "cpu_ms"):
        a, b = ([s[unit] for s in samples[k]] for k in ("lean", "loeb"))
        ratios = [y/x for x, y in zip(a, b, strict=True)]
        out[unit] = dict(lean=median(a), loeb=median(b), lean_range=[min(a), max(a)],
                         loeb_range=[min(b), max(b)], ratio_range=[min(ratios), max(ratios)],
                         separated=max(a) < min(b) or max(b) < min(a))
    return out


def faster(row):
    if not row["separated"]:
        return "ranges overlap: no claim"
    low, high = row["ratio_range"]
    return (f"Löb takes {low:.1f}-{high:.1f} times as long" if low > 1
            else f"Löb takes {low:.2f}-{high:.2f} of Lean's time")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--loeb", required=True, type=absolute, help="release build of loeb.main")
    ap.add_argument("--loeb-elab", required=True, type=absolute, help="same revision, for the match check")
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("modules", nargs="+")
    args = ap.parse_args()
    if args.runs < 5:
        ap.error("at least five runs required")
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    # The elan wrapper would add its own start time to Lean's.
    lean = str(prefix/"bin/lean")
    rows = []
    for mod in args.modules:
        math = args.mathlib if mod.startswith("Mathlib.") else None
        root = math or prefix/"src/lean"
        file = root.joinpath(*mod.split(".")).with_suffix(".lean")
        if not report(file, str(args.loeb_elab), math)["all_same"]:
            print(f"{mod}: skipped, not a complete match", flush=True)
            continue
        programs = {"lean": [lean, "-R", str(root), *(MATHLIB_OPTIONS if math else []), str(file)],
                    "loeb": [str(args.loeb), "check", str(file), "--search", str(root), "--search", lean_lib(),
                             *(["--search", str(math/".lake/build/lib/lean")] if math else [])]}
        samples = {k: [] for k in programs}
        load = [os.getloadavg()]
        failure = None
        for i in range(args.runs + 1):
            for which in list(programs)[::1 if i % 2 else -1]:
                p, m = run(programs[which])
                if p.returncode:
                    failure = f"{which} exit {p.returncode}: {(p.stdout+p.stderr).strip()[-300:]}"
                    break
                if i:  # The first pair only fills the file cache.
                    samples[which].append(m)
            load.append(os.getloadavg())
            if failure:
                break
        if failure:
            print(f"{mod}: not timed, {failure}", flush=True)
            rows.append(dict(module=mod, failure=failure))
            continue
        s = summary(samples)
        rows.append(dict(module=mod, samples=samples, summary=s, load=load))
        for unit, r in s.items():
            print(f"{mod} {unit}: lean {r['lean']:.0f} {r['lean_range']}, loeb {r['loeb']:.0f} {r['loeb_range']}; "
                  f"{faster(r)}", flush=True)
        print(f"{mod} load: {min(x[0] for x in load):.0f}-{max(x[0] for x in load):.0f}", flush=True)
    args.out.write_text(json.dumps(dict(binary=digest(args.loeb), cpus=os.cpu_count(), runs=args.runs, rows=rows),
                                   indent=1)+"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
