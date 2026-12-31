#!/usr/bin/env python3
"""Export the literal/quotient fixtures, then check positive and negative replays."""

import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path


TOOLCHAIN = ("elan", "run", "leanprover/lean4:v4.35.0")
SOURCE = Path(__file__).with_name("LiteralRules.lean")


def export(binary, work, declarations):
    return subprocess.check_output(
        [*TOOLCHAIN, binary, "LiteralRules", "--", *declarations],
        env={**os.environ, "LEAN_PATH": str(work)},
    )


def change_equality_rhs(data, negative):
    rows = [json.loads(line) for line in data.splitlines()]
    last = rows[-1]
    # A single-declaration closure ends at the target theorem. Add a fresh right
    # operand and equality term instead of changing a literal shared with its proof.
    ty = last["thm"]["type"]
    table = {row["ie"]: row for row in rows if "ie" in row}
    eq = table[ty]["app"]
    fresh = max(table) + 1
    rows[-1:] = [
        {**negative, "ie": fresh},
        {"app": {**eq, "arg": fresh}, "ie": fresh + 1},
        {"thm": {**last["thm"], "type": fresh + 1}},
    ]
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()


def replay(loeb, path, expected):
    run = subprocess.run([loeb, "import", path], capture_output=True, text=True)
    if expected is None:
        if run.returncode == 0:
            print(f"{path.stem}: accepted")
            return
    elif run.returncode == 1 and expected in run.stderr:
        print(f"{path.stem}: rejected ({expected})")
        return
    raise SystemExit(f"{path.stem}: unexpected exit {run.returncode}\n{run.stdout}{run.stderr}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exporter", type=Path)
    parser.add_argument("loeb", type=Path)
    args = parser.parse_args()
    names = ["LoebLiterals." + n for n in re.findall(r"^theorem (\w+)", SOURCE.read_text(), re.M)]
    with tempfile.TemporaryDirectory(prefix="loeb-literals-") as temp:
        work = Path(temp)
        subprocess.run([*TOOLCHAIN, "lean", "-o", work / "LiteralRules.olean", SOURCE], check=True)
        positive = work / "literal-rules.ndjson"
        positive.write_bytes(export(args.exporter.resolve(), work, names))
        print(f"Lean and lean4export: {len(names)} theorems")
        replay(args.loeb.resolve(), positive, None)
        for name, wrong in (
            ("natAdd", {"natVal": "18446744078004518943"}),
            ("stringConstructor", {"strVal": "Bé🙂"}),
            ("quotLift", {"natVal": "436"}),
        ):
            path = work / f"wrong-{name}.ndjson"
            data = export(args.exporter.resolve(), work, [f"LoebLiterals.{name}"])
            path.write_bytes(change_equality_rhs(data, wrong))
            replay(args.loeb.resolve(), path, "Error.TypeMismatch")


if __name__ == "__main__":
    main()
