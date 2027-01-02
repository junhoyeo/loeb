#!/usr/bin/env python3
"""The tables of bench/replay/all.md from the runs of all_run.py.

    python3 bench/replay/all_table.py PLAN --run DIR [--run DIR ...] [--leanchecker DIR] [--probe DIR]

The runs are passes over the same modules: the last one that has a module counts, and its CPU
time is the sum of its passes.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from all_run import is_core, load  # noqa: E402

STEPS = "kernel budget or depth exhausted"


def merge(passes: list[dict[str, dict]]) -> dict[str, dict]:
    rows: dict[str, dict] = {}
    for one in passes:
        for name, row in one.items():
            before = rows.get(name, {})
            rows[name] = {**row, "cpu_s": row["cpu_s"] + before.get("cpu_s", 0.0)}
    return rows


def table(header: list[str], rows: list[list]) -> str:
    line = lambda cells: "| " + " | ".join(str(c) for c in cells) + " |"  # noqa: E731
    return "\n".join([line(header), line(["---"] + ["---:"] * (len(header) - 1)), *map(line, rows)])


def number(n: float) -> str:
    return f"{n:,}" if isinstance(n, int) else f"{n:,.1f}"


def row_of(title: str, names: list[str], rows: dict[str, dict]) -> list:
    run = [rows[n] for n in names if n in rows]
    total = lambda key: sum(r.get(key, 0) for r in run)  # noqa: E731
    status = Counter(r["status"] for r in run)
    steps = sum(f["error"] == STEPS for r in run for f in r.get("failures", ()))
    accepted, cpu = total("accepted"), total("cpu_s")
    return [title, number(len(names)), number(len(run)), number(status["complete"]), number(accepted),
            number(total("rejected")), number(total("unsupported")), steps,
            f"{status['memory']} / {status['time']}", number(total("unsafe")), number(total("partial")),
            number(total("skipped_unsafe") + total("skipped_partial")),
            f"{cpu / 3600:.2f}", f"{1000 * cpu / accepted:.1f}" if accepted else "-"]


HEADER = ["Part", "Modules", "Run", "Complete", "Accepted", "Rejected", "Unsupported", "Out of steps",
          "Memory / time", "Unsafe accepted", "Partial accepted", "Unsafe and partial left out", "CPU h", "CPU s per 1,000"]


def part_of(name: str) -> str:
    top = name.split(".")[0]
    return top if is_core(name) and top in ("Init", "Std", "Lean", "Lake") else "other tools" if is_core(name) else top


def compare(title: str, other: dict[str, dict], rows: dict[str, dict]) -> str:
    both = [n for n, r in other.items() if n in rows and r["status"] == rows[n]["status"] == "complete"]
    if not both:
        return f"{title}: no module in common."
    a, b = (sum(x[n]["cpu_s"] for n in both) for x in (other, rows))
    ratio = statistics.median(other[n]["cpu_s"] / max(rows[n]["cpu_s"], 0.01) for n in both)
    memory = [max(x[n]["peak_mib"] for n in both) for x in (other, rows)]
    # The probe skips unsafe and partial declarations, and `leanchecker` counts nothing.
    safe = {n: rows[n]["accepted"] - rows[n].get("unsafe", 0) - rows[n].get("partial", 0) for n in both}
    different = [n for n in both if other[n].get("accepted", safe[n]) != safe[n]]
    return (f"{title}: {len(both)} modules complete in both of {len(other)} tried, {number(sum(rows[n]['accepted'] for n in both))} "
            f"declarations. CPU {a:.1f} s against {b:.1f} s for Löb's run ({a / b:.1f} times, median {ratio:.1f}). "
            f"Largest process {number(memory[0])} MiB against {number(memory[1])} MiB. "
            f"Modules with another number of accepted safe declarations: {len(different)}.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--leanchecker", type=Path)
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args(argv)
    modules = json.loads(args.plan.read_text())["modules"]
    passes = [load(d / "results.jsonl") for d in args.run]
    rows = merge(passes)
    parts: dict[str, list[str]] = {}
    for name in sorted(modules):
        parts.setdefault(part_of(name), []).append(name)
    lean = [n for n in modules if is_core(n)]
    rest = [n for n in modules if not is_core(n)]
    out = [table(HEADER, [row_of("Lean", lean, rows), row_of("Mathlib and packages", rest, rows)]
                 + [row_of(p, parts[p], rows) for p in sorted(parts, key=lambda p: (not is_core(p), p))])]
    engines = [Counter(r["run"]["engine"] for r in one.values()) for one in passes]
    out.append("Passes: " + "; ".join(f"{dict(e)}, {Counter(r['status'] for r in one.values())['complete']} complete"
                                      for e, one in zip(engines, passes)))
    stamps = {(r["run"]["commit"], r["run"]["sha256"]) for r in rows.values()}
    out.append("Binaries: " + "; ".join(f"commit {c}, SHA-256 {s}" for c, s in sorted(stamps)))
    axioms = Counter(a for r in rows.values() for a in r.get("axioms", ()))
    out.append("Axioms, by modules of the full pass that use them: " + ", ".join(f"{a} {n}" for a, n in axioms.most_common()))
    bad = [(n, r) for n, r in rows.items() if r["status"] != "complete"]
    if bad:
        listed = []
        for name, row in bad:
            first = [f for f in row.get("failures", ()) if "blocked_by" not in f] or row.get("failures", ())[:1]
            listed += [[name, row["status"], f["name"], f["error"][:120]] for f in first] or \
                      [[name, row["status"], "", row.get("error", "")[:120].replace("\n", " ")]]
        out.append("Not complete:\n\n" + table(["Module", "Status", "Declaration", "Cause"], listed))
    if args.leanchecker:
        out.append(compare("`leanchecker`", load(args.leanchecker / "results.jsonl"), rows))
    if args.probe:
        out.append(compare("`lean_probe`", load(args.probe / "results.jsonl"), rows))
    print("\n\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
