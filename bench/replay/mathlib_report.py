#!/usr/bin/env python3
"""The tables of bench/replay/mathlib.md from the plan and the checkpoints of the runs.

    python3 bench/replay/mathlib_report.py PLAN --run sample=DIR --run order=DIR [--slow DIR] [--out FILE]

Prints markdown: one row per run, one row per top folder for the first run, the causes grouped by
their number with the smallest module that has each, and the slow declarations when `--slow` has
the measurements of mathlib_slow.py.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathlib_olean import KINDS  # noqa: E402
from mathlib_plan import folder  # noqa: E402

STOPS = ("timeout", "memory", "output limit", "error")


def load_run(directory: Path) -> dict[str, dict]:
    rows = {}
    for path in sorted(directory.glob("*.json")):
        row = json.loads(path.read_text())
        if row.get("module"):
            rows[row["module"]] = row
    return rows


def status(row: dict) -> str:
    return row["status"] if row["status"] not in STOPS else "stopped"


def table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def run_row(name: str, rows: dict[str, dict], plan: dict) -> list:
    counts = Counter(status(r) for r in rows.values())
    sum_of = lambda key: sum(r.get(key, 0) for r in rows.values())  # noqa: E731
    stopped = {s: sum(1 for r in rows.values() if r["status"] == s) for s in STOPS}
    return [name, len(rows), counts["complete"], counts["rejected"], counts["unsupported"],
            " / ".join(str(stopped[s]) for s in STOPS[:2]) + f" / {stopped['output limit'] + stopped['error']}",
            sum_of("accepted"), sum_of("rejected"), sum_of("unsupported"),
            round(sum(r.get("seconds", 0) for r in rows.values()) / 60, 1)]


def folder_rows(rows: dict[str, dict], plan: dict) -> list[list]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for module, row in rows.items():
        groups[folder(module)].append(row)
    out = []
    for key in sorted(groups):
        members = groups[key]
        planned = [m for m in plan["order"] if folder(m) == key]
        counts = Counter(status(r) for r in members)
        out.append([key, len(planned), sum(sum(plan["modules"][m]["counts"].values()) for m in planned),
                    len(members), counts["complete"], sum(r.get("accepted", 0) for r in members),
                    counts["rejected"], counts["unsupported"],
                    sum(1 for r in members if status(r) == "stopped"),
                    sum(sum(plan["modules"][r["module"]]["counts"].values()) for r in members)])
    return out


def cause_rows(rows: dict[str, dict], plan: dict) -> list[list]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows.values():
        if row["status"] != "complete":
            groups[(row["status"], row.get("phase", ""), row.get("cause", row["status"]))].append(row)
    out = []
    for (state, phase, cause), members in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        smallest = min(members, key=lambda r: (sum(plan["modules"][r["module"]]["counts"].values()), r["module"]))
        target = smallest.get("target") or ""
        out.append([len(members), state, phase, cause[:90], smallest["module"], target[:60]])
    return out


def slow_rows(directory: Path) -> list[list]:
    rows = json.loads((directory / "slow.json").read_text())
    out = []
    for r in rows:
        report = r["report"]
        out.append([r["module"], r["name"], r["kind"], f"{r['lean_ns'] / 1e6:.1f}", f"{r['seconds']:.1f}",
                    report.get("cause") or "accepted"])
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--run", action="append", default=[], metavar="NAME=DIR",
                        help="a run and its directory of checkpoints; repeatable")
    parser.add_argument("--slow", type=Path, help="the measurements of mathlib_slow.py")
    parser.add_argument("--out", type=Path, help="write here instead of stdout")
    args = parser.parse_args(argv)
    plan = json.loads(args.plan.read_text())
    totals = plan["totals"]

    parts = [f"Plan: {plan['scope']} modules, {sum(totals.values())} declarations from the `.olean` headers "
             + "({}). ".format(", ".join(f"{totals[k]} {k}" for k in KINDS))
             + f"Sample of {len(plan['sample'])} with seed {plan['seed']}.\n"]
    runs = []
    for spec in args.run:
        name, directory = spec.split("=", 1)
        runs.append((name, load_run(Path(directory))))
    header = ["Run", "Attempted", "Complete", "Rejected", "Unsupported", "Timeout / memory / other stops",
              "Accepted declarations", "Rejected", "Unsupported", "Minutes"]
    parts.append(table(header, [run_row(name, rows, plan) for name, rows in runs]) + "\n")
    first_name, first_rows = runs[0]
    parts.append(f"By top folder, run `{first_name}`:\n")
    parts.append(table(["Folder", "Modules", "Declarations", "Attempted", "Complete", "Accepted", "Rejected",
                        "Unsupported", "Stopped", "Declarations attempted"],
                       folder_rows(first_rows, plan)) + "\n")
    parts.append("Causes, by number of modules:\n")
    parts.append(table(["#", "Status", "Phase", "Cause", "Smallest module", "Target"],
                       cause_rows(first_rows, plan)) + "\n")
    if args.slow:
        parts.append("Slow declarations:\n")
        parts.append(table(["Module", "Declaration", "Kind", "Lean kernel ms", "Löb s", "Löb"],
                           slow_rows(args.slow)) + "\n")
    text = "\n".join(parts)
    if args.out:
        args.out.write_text(text)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
