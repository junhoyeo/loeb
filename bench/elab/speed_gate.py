#!/usr/bin/env python3
"""Fail when loeb-elab needs too many more instructions than recorded on one of the six target files.

    python3 bench/elab/speed_gate.py --mathlib MATHLIB --loeb-elab .build/loeb-elab
    python3 bench/elab/speed_gate.py ... --update    # record the present numbers

Instructions, not time: they hardly change with the load of the machine. A file that finishes more
commands than before can cost more for a good reason. The report shows both numbers, and only a
person decides to record new ones.

The limit is 5%, or 8% for a file whose runs differed by more than 2% when they were recorded.

The files that start the VM of the compiled tactics are a group of their own: its start costs more
than all the rest, and would hide a change of the elaborator.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from compare import HERE, LEAN, absolute, frontend
from measure import MODULES
from speed import measure

BUDGETS = HERE / "speed-budgets.json"
GROWTH, NOISY_GROWTH, NOISE = 1.05, 1.08, 1.02
VM = ("Mathlib.Basic.Logic.Basic", "Mathlib.Logic.Function.Basic", "Mathlib.Data.List.Basic", "Mathlib.Logic.Relation")
GROUPS = {"native": [m for m in MODULES if m not in VM], "vm": list(VM)}


def count(exe, module, src, mathlib, env, repeats):
    in_mathlib = module.startswith("Mathlib.")
    file = (mathlib if in_mathlib else src) / (module.replace(".", "/") + ".lean")
    command = frontend(exe, file, mathlib if in_mathlib else None)
    instructions, done = [], set()
    for _ in range(repeats):
        output, usage = measure(command, env)
        rows = [json.loads(line) for line in output.splitlines() if line.startswith("{")]
        rows = [r for r in rows if "status" in r]
        if usage["exit"] not in (0, 1) or not rows:
            raise SystemExit(f"{module}: loeb-elab stopped with exit code {usage['exit']}")
        instructions.append(usage["instructions"])
        done.add(sum(r["status"] == "ok" for r in rows))
    if len(done) != 1:
        raise SystemExit(f"{module}: the finished commands change between runs: {sorted(done)}")
    return {"instructions": min(instructions), "spread": round(max(instructions) / min(instructions), 4),
            "finished": done.pop()}


def judge(budget, now):
    """The verdict on one file: `ok`, or why it fails."""
    if now["finished"] < budget["finished"]:
        return f"finishes {budget['finished'] - now['finished']} commands less"
    growth = NOISY_GROWTH if budget["spread"] > NOISE else GROWTH
    if now["instructions"] > growth * budget["instructions"]:
        more = now["finished"] - budget["finished"]
        return "over the budget" + (f", but finishes {more} commands more" if more else "")
    return "ok"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb-elab", required=True, type=lambda s: str(Path(s).resolve()))
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--update", action="store_true")
    args = ap.parse_args()
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    packages = sorted(args.mathlib.parent.glob("*/.lake/build/lib/lean"))
    env = {**os.environ, "LEAN_PATH": ":".join(map(str, packages))}
    if not args.update and not BUDGETS.exists():
        raise SystemExit(f"no recorded budgets: run with --update to write {BUDGETS.name}")
    budgets = {} if args.update else json.loads(BUDGETS.read_text())
    if not args.update and {g: set(b) for g, b in budgets.items()} != {g: set(ms) for g, ms in GROUPS.items()}:
        raise SystemExit(f"{BUDGETS.name} does not have the six target files in their groups")
    now, failed = {g: {} for g in GROUPS}, False
    for group, modules in GROUPS.items():
        for module in modules:
            found = count(args.loeb_elab, module, prefix / "src/lean", args.mathlib, env, args.repeats)
            now[group][module] = found
            line = f"{group:6} {module:30} {found['instructions']/1e9:7.3f} G, {found['finished']} commands, runs differ by {100*(found['spread']-1):.1f}%"
            if not args.update:
                old = budgets[group][module]
                verdict = judge(old, found)
                failed |= verdict != "ok"
                growth = 100 * (found["instructions"] / old["instructions"] - 1)
                line += f" ({growth:+.1f}%, recorded {old['finished']} commands): {verdict}"
            print(line, flush=True)
    if args.update:
        BUDGETS.write_text(json.dumps(now, indent=1) + "\n")
    sys.exit(failed)


if __name__ == "__main__":
    main()
