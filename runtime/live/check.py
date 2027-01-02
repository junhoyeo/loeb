#!/usr/bin/env python3
"""Run compiled Lean tactics inside real file runs.

usage: python3 runtime/live/check.py LOEB_ELAB [failed | effects], from the root of the repository, with Lean's
library in LEAN_PATH. Accept.lean, Module.lean and Clash.lean must pass as a whole; the false goal
must stay unproved.
SetTerms.lean, TermElabs.lean and Irreducible.lean need Mathlib: compare them with bench/elab/compare.py --strict.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def run(binary, name):
    p = subprocess.run([binary, str(HERE / name)], text=True, capture_output=True)
    return [json.loads(line) for line in p.stdout.splitlines()][1:]


def check_failed(binary):
    """A failed command leaves no trace: later tactics run, and miss only what they need."""
    rows = {c["name"].split(".")[0]: c["status"] for c in run(binary, "Failed.lean") if c["name"]}
    expected = {"failedTheorem": "`grind` failed", "afterTheorem": "ok", "needsTheorem": "`grind` failed",
                "usesTheorem": "depends on failed failedTheorem", "failedSimp": "`grind` failed", "afterSimp": "ok",
                "needsSimp": "`grind` failed", "failedInstance": "`grind` failed", "afterInstance": "ok",
                "needsInstance": "`grind` failed", "afterNotation": "ok"}
    wrong = {n: rows.get(n) for n, s in expected.items() if s not in (rows.get(n) or "")}
    if wrong:
        sys.exit(f"Failed.lean: {wrong}")
    print("ok: failed commands leave no trace")


def check_logged(binary):
    """An error that a tactic logs makes the command fail, unless Lean went back behind the tactic."""
    lean = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
    cases = {"a": ("logs", False), "b": ("first | logs | trivial", False), "c": ("first | logs_and_throws | trivial", True), "d": ("trivial", True)}
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([*lean, "-o", f"{d}/Logged.olean", str(HERE/"Logged.lean")], check=True)
        file = Path(d, "Case.lean")
        file.write_text("import Logged\n" + "".join(f"theorem {n} : True := by {t}\n" for n, (t, _) in cases.items()))
        path = [d, *os.environ["LEAN_PATH"].split(":")]
        p = subprocess.run([binary, str(file), *(a for x in path if x for a in ("--search", x))], text=True, capture_output=True)
        rows = {c["name"]: c["status"] for c in map(json.loads, p.stdout.splitlines()[1:])}
        q = subprocess.run([*lean, str(file)], env={**os.environ, "LEAN_PATH": ":".join(path)}, text=True, capture_output=True)
        refused = {int(line.split(":")[1]) for line in q.stdout.splitlines() if ": error: " in line}
    for i, (n, (_, good)) in enumerate(cases.items()):
        if (i + 2 in refused) == good or (rows.get(n) == "ok") != good or (not good and "logged" not in rows[n]):
            sys.exit(f"Logged.lean: {n}: {rows.get(n)}, Lean: {q.stdout}")
    print("ok: a logged error makes the command fail")


def check_effects(binary):
    """Lean's code changes nothing outside of the check, and the program finds its own runtime from any folder."""
    pure_vm = os.environ.get("LOEB_WORKER") == "0"
    refused = "a check does not let Lean's code" if pure_vm else None
    cases = {"write_module": refused, "write_text": refused, "spawn": refused, "leave": refused, "catches": "ok", "prints": "ok",
             "wrong_type": "unsupported: compiled result has wrong type",
             "add_axiom evil.plain": "adds the axiom", "add_axiom evil._arg_pusher": "adds the axiom"}
    lean = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
    env = {k: v for k, v in os.environ.items() if k != "LOEB_RUNTIME_DIR"}
    search = [a for p in os.environ["LEAN_PATH"].split(":") if p for a in ("--search", p)]
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([*lean, "-o", f"{d}/Effects.olean", "-i", f"{d}/Effects.ilean", "-c", f"{d}/Effects.c", str(HERE/"Effects.lean")], check=True)
        # A runtime in the folder of the project is not ours.
        Path(d, "runtime/compiled").mkdir(parents=True)
        Path(d, "runtime/compiled/FileRuntime.olean").write_text("not a module")
        before = sorted(p.name for p in Path(d).iterdir())
        for tactic, expected in cases.items():
            Path(d, "Case.lean").write_text(f"import Effects\ntheorem t : True := by {tactic}\n")
            p = subprocess.run([str(Path(binary).resolve()), "Case.lean", "--search", d, *search],
                               cwd=d, env=env, text=True, capture_output=True)
            status = [json.loads(line)["status"] for line in p.stdout.splitlines()[1:]]
            ok = len(status) == 1 and (
                not status[0].startswith("ok") if expected is None else expected in status[0]
            )
            if not ok:
                sys.exit(f"{tactic}: {p.stdout[-400:]} {p.stderr[-400:]}")
        new = sorted({p.name for p in Path(d).iterdir()} - {*before, "Case.lean"})
        if new:
            sys.exit(f"a check wrote {new}")
    print("ok: a check has no effects")


def main():
    if sys.argv[2:] == ["effects"]:
        return check_effects(sys.argv[1])
    if sys.argv[2:] == ["failed"]:
        return check_failed(sys.argv[1])
    accept = run(sys.argv[1], "Accept.lean")
    bad = [(c["name"], c["status"]) for c in accept if c["status"] != "ok"]
    broken = run(sys.argv[1], "Reject.lean")[1]
    if len(accept) != 5 or bad:
        sys.exit(f"Accept.lean: {len(accept)} commands, {bad}")
    if broken["declarations"] or "omega could not prove the goal" not in broken["status"]:
        sys.exit(f"Reject.lean: {broken['status']}")
    module = [(c["name"], c["status"]) for c in run(sys.argv[1], "Module.lean")]
    if len(module) != 5 or any(status != "ok" for _, status in module):
        sys.exit(f"Module.lean: {module}")
    clash = [(c["name"], c["status"]) for c in run(sys.argv[1], "Clash.lean")]
    if len(clash) != 7 or any(status != "ok" for _, status in clash):
        sys.exit(f"Clash.lean: {clash}")
    suggestions = [(c["name"], c["status"]) for c in run(sys.argv[1], "Suggestions.lean") if c["status"] != "ok"]
    if suggestions:
        sys.exit(f"Suggestions.lean: {suggestions}")
    for name, count in (("Simprocs.lean", None), ("Auxiliaries.lean", 13)):
        rows = run(sys.argv[1], name)
        failed = [(c["name"], c["status"]) for c in rows if c["status"] != "ok"]
        if failed or not rows or (count and len(rows) != count):
            sys.exit(f"{name}: {len(rows)} commands, {failed}")
    for name in ["Options.lean", "Namespaces.lean", "CongrNames.lean", "Definitions.lean", "Instances.lean", "Statement.lean",
                 "Variables.lean", "Retry.lean"]:
        odd = [(c["name"], c["status"]) for c in run(sys.argv[1], name) if c["status"] != "ok"]
        if odd:
            sys.exit(f"{name}: {odd}")
    print("ok: five declarations accepted, the false goal refused, modules, simprocs and auxiliaries accepted")
    check_logged(sys.argv[1])
    check_effects(sys.argv[1])


if __name__ == "__main__":
    main()
