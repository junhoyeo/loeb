#!/usr/bin/env python3
"""Compare an independent Löb parse with Lean 4.35.0, then isolate any mismatches.

Build the diagnostic executable once:
  blood build loeb.elab.parser_dump_cli.main -o /tmp/loeb-parser
  python3 bench/elab/parser_compare.py --parser /tmp/loeb-parser Init/Prelude.lean
Set LEAN_PATH as for DumpSyntax.lean when comparing Mathlib files.
"""
import argparse
import sys
from itertools import zip_longest
from pathlib import Path
import subprocess
import tempfile


def commands(dump):
    result, command = [], []
    for line in dump.split("\n"):
        if line == "command":
            if not command:
                raise ValueError("empty command in dump")
            result.append(command)
            command = []
        elif line:
            command.append(line)
    if command:
        raise ValueError(f"unterminated dump: {command[-1]}")
    return result


def run(argv, *, diagnostic=False):
    proc = subprocess.run(argv, capture_output=True, text=True, check=True)
    if proc.stderr:
        if not diagnostic:
            raise RuntimeError(proc.stderr)
        print(proc.stderr, file=sys.stderr, end="")
    return commands(proc.stdout)


def compare(source, parser, reference):
    if reference:
        expected = commands(reference.read_text())
    else:
        expected = run(["elan", "run", "leanprover/lean4:v4.35.0", "lean", "--run",
                        str(Path(__file__).with_name("DumpSyntax.lean")), str(source)])
    if expected and expected[-1][-1].endswith(" Lean.Parser.Command.eoi 1"):
        expected.pop()  # parse_command returns None for this synthetic sentinel.
    actual = run([parser, str(source)], diagnostic=True)
    if actual == expected:
        print(f"{source}: {len(expected)}/{len(expected)} equal (100%), contiguous")
        return True

    # Offsets are only used to diagnose failures, never to claim a contiguous pass.
    with tempfile.TemporaryDirectory() as tmp:
        offsets = Path(tmp, "offsets")
        offsets.write_text("".join(f"{cmd[-1].split()[1]}\n" for cmd in expected))
        isolated = run([parser, str(source), str(offsets)], diagnostic=True)
    equal = 0
    for i, (want, got) in enumerate(zip_longest(expected, isolated, fillvalue=[]), 1):
        difference = next(((a, b) for a, b in zip_longest(want, got)
                           if a != b), None)
        if not difference:
            equal += 1
        else:
            a, b = difference
            print(f"command {i} ({want[-1] if want else 'extra'}): Lean {a!r}; Löb {b!r}")
    print(f"{source}: contiguous mismatch ({len(actual)} groups); isolated: "
          f"{equal}/{len(expected)} equal ({equal / max(1, len(expected)):.1%})")
    return False


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--parser", required=True)
    ap.add_argument("--reference", type=Path, help="previous output from DumpSyntax.lean")
    args = ap.parse_args()
    raise SystemExit(0 if compare(args.source, args.parser, args.reference) else 1)
