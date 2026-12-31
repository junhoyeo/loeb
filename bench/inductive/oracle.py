#!/usr/bin/env python3
"""Write kernel/inductive_oracle_tests.blood: inductive declarations with what the real Lean kernel makes of them.

    python3 bench/inductive/oracle.py [--out FILE]
    python3 bench/inductive/oracle.py --fuzz COUNT [--seed 1] --out FILE

Oracle.lean, next to this file, has the cases, asks the kernel of Lean 4.35.0 and documents the
notation. The script prints one line for each case.

With --fuzz the cases are random changes of the fixed ones, and only the verdict of a rejection
counts, not its reason. Write that file next to the other one, run `blood test --engine native
inductive_fuzz_tests.blood`, and delete it:

    python3 bench/inductive/oracle.py --fuzz 3000 --out kernel/inductive_fuzz_tests.blood
"""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]

# The error of Löb for each message of Lean, by a part of the message.
ERRORS = {
    "non positive occurrence": "NonPositive",
    "contains a non valid occurrence": "NonPositive",
    "universe level of type_of": "UniverseTooSmall",
    "already declared": "BadDeclaration",
    "duplicate constructor name": "BadDeclaration",
    "undefined universe level parameter": "BadLevel",
    "application type mismatch": "TypeMismatch",
    "function expected": "ExpectedFunction",
    "type expected": "ExpectedType",
    "invalid": "BadInductive",
    "must": "BadInductive",
}

HEADER = """namespace loeb

// Written by bench/inductive/oracle.py. Do not edit. Oracle.lean next to it describes the notation.
"""


def ask(args):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([*LEAN, "-o", f"{tmp}/Oracle.olean", str(HERE / "Oracle.lean")], check=True)
        run = subprocess.run([*LEAN, "--run", str(HERE / "Oracle.lean"), *args], env={**os.environ, "LEAN_PATH": tmp},
                             capture_output=True, text=True)
    if run.returncode != 0:
        raise SystemExit(run.stderr)
    return run.stdout.splitlines()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE.parents[1] / "kernel" / "inductive_oracle_tests.blood")
    ap.add_argument("--fuzz", type=int, metavar="COUNT")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    cases = []
    for line in ask([str(args.fuzz), str(args.seed)] if args.fuzz else []):
        kind, rest = line.split(" ", 1)
        if kind == "case":
            cases.append((rest, []))
            continue
        if kind == "reject":
            print(f"{cases[-1][0]}: {rest}")
            line = "reject " + ("*" if args.fuzz else next(error for part, error in ERRORS.items() if part in rest))
        cases[-1][1].append(line)
    out = [HEADER]
    for name, lines in cases:
        rows = "\n".join(lines)
        if lines[-1].startswith("reject"):
            title = f"Lean rejects {name}"
        else:
            title = f"Lean's recursors for {name}"
            print(f"{name}: accepted, {sum(line.startswith('rec ') for line in lines)} recursors")
        out.append(f'\ntest "{title}" {{\n    oracle_case(r#"{rows}"#)?\n}}\n')
    args.out.write_text("".join(out))
    print(f"cases: {len(cases)}, rejected: {sum(lines[-1].startswith('reject') for _, lines in cases)}")


if __name__ == "__main__":
    main()
