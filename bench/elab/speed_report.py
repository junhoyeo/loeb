#!/usr/bin/env python3
"""Print the results of speed.py as Markdown tables, Loeb against Lean.

    python3 bench/elab/speed_report.py .build/r1/*.json
"""
import json
from math import exp, log
from pathlib import Path
import sys


def mean(values):
    """The geometric mean: a ratio and its inverse weigh the same."""
    return exp(sum(map(log, values)) / len(values))


def table(rows):
    print("| File | Löb wall, CPU | Lean wall, CPU | Lean reduced wall, CPU | Instructions Löb / Lean / reduced "
          "| Memory Löb / Lean | Wall | CPU | Instr. | Own instr. | `loeb check` |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        m, ratio = r["median"], r["ratio"]["lean_reduced"]
        time = lambda k: f"{m[k]['wall_s']:.3f} s, {m[k]['cpu_s']:.3f} s"
        own = (r.get("own") or {}).get("lean_reduced", {}).get("instructions")
        check = r["verdicts"].get("loeb")
        print(f"| {Path(r['file']).name} | {time('loeb_elab')} | {time('lean')} | {time('lean_reduced')} | "
              + " / ".join(f"{m[k]['instructions'] / 1e9:.2f}" for k in ("loeb_elab", "lean", "lean_reduced"))
              + f" G | {m['loeb_elab']['footprint'] / 1e6:.0f} / {m['lean']['footprint'] / 1e6:.0f} MB "
              f"| {ratio['wall_s']:.2f} | {ratio['cpu_s']:.2f} | {ratio['instructions']:.2f} "
              f"| {'' if own is None else f'{own:.2f}'} | {'not run' if check is None else check[0]} |")
    for other in ("lean", "lean_reduced"):
        cells = []
        for k in ("wall_s", "cpu_s", "instructions", "footprint"):
            values = [r["ratio"][other][k] for r in rows]
            cells.append(f"{k} {mean(values):.2f} ({min(values):.2f} to {max(values):.2f}, "
                         f"{sum(v < 1 for v in values)} of {len(values)} below 1)")
        print(f"\nLöb / {other}, geometric mean: " + "; ".join(cells) + ".")


def main():
    groups = {}
    for path in map(Path, sys.argv[1:]):
        for group, rows in json.loads(path.read_text()).items():
            groups.setdefault(group, []).extend(rows)
    for group, rows in groups.items():
        rows = sorted({r["file"]: r for r in rows}.values(), key=lambda r: r["file"])
        print(f"\n## {group}\n")
        good = [r for r in rows if "ratio" in r]
        table(good)
        for r in rows:
            if "ratio" not in r:
                print(f"\nNo ratio for {r['file']}: {r['verdicts']}")


if __name__ == "__main__":
    main()
