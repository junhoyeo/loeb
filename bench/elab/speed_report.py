#!/usr/bin/env python3
"""Print the results of speed.py as Markdown tables, Loeb against Lean.

    python3 bench/elab/speed_report.py .build/r1/*.json
    python3 bench/elab/speed_report.py --before .build/r1/*.json --after .build/r2/*.json

The second form puts two bases side by side, for the files that both have.
"""
import argparse
import json
from math import exp, log
from pathlib import Path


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


def change(rows, before):
    """The same files on two bases. Ratios are against Lean as users run it, measured with each base."""
    print("| File | Löb wall | Lean wall | Wall, ratio | CPU, ratio | Instructions, ratio | Löb footprint "
          "| Lean footprint | Löb resident | Lean resident |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    pairs = [(before[r["file"]], r) for r in rows]
    for old, new in pairs:
        both = lambda f: f"{f(old)} → {f(new)}"
        ratio = lambda k: both(lambda r: f"{r['ratio']['lean'][k]:.2f}")
        memory = lambda k: both(lambda r: f"{r['median']['loeb_elab'][k] / 1e6:.0f}") + " MB"
        lean = new["median"]["lean"]
        print(f"| {Path(new['file']).name} | {both(lambda r: format(r['median']['loeb_elab']['wall_s'], '.3f'))} s "
              f"| {lean['wall_s']:.3f} s | {ratio('wall_s')} | {ratio('cpu_s')} | {ratio('instructions')} "
              f"| {memory('footprint')} | {lean['footprint'] / 1e6:.0f} MB "
              f"| {memory('resident')} | {lean['resident'] / 1e6:.0f} MB |")
    for other in ("lean", "lean_reduced"):
        cells = []
        for k in ("wall_s", "cpu_s", "instructions", "footprint", "resident"):
            old, new = ([r["ratio"][other][k] for r in rs] for rs in zip(*pairs))
            cells.append(f"{k} {mean(old):.2f} → {mean(new):.2f} ({sum(v < 1 for v in old)} → "
                         f"{sum(v < 1 for v in new)} of {len(new)} below 1)")
        print(f"\nLöb / {other}, geometric mean: " + "; ".join(cells) + ".")


def load(paths):
    groups = {}
    for path in paths:
        for group, rows in json.loads(path.read_text()).items():
            groups.setdefault(group, {}).update((r["file"], r) for r in rows)
    return {g: [rows[f] for f in sorted(rows)] for g, rows in groups.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="*", type=Path)
    ap.add_argument("--before", nargs="+", type=Path, default=[])
    ap.add_argument("--after", nargs="+", type=Path, default=[])
    args = ap.parse_args()
    old = {r["file"]: r for rows in load(args.before).values() for r in rows if "ratio" in r}
    for group, rows in load([*args.results, *args.after]).items():
        print(f"\n## {group}\n")
        good = [r for r in rows if "ratio" in r]
        if args.before:
            change([r for r in good if r["file"] in old], old)
        else:
            table(good)
        for r in rows:
            if "ratio" not in r:
                print(f"\nNo ratio for {r['file']}: {r['verdicts']}")
            elif args.before and r["file"] not in old:
                print(f"\nOnly on the new base: {r['file']}")


if __name__ == "__main__":
    main()
