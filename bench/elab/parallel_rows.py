#!/usr/bin/env python3
"""Compare the rows of `parallel_proofs_cli` with those of the sequential `loeb-elab`, for one or more files.

A comparison counts only when the sequential run went through the whole file. Two runs that stop at the
imports print the same two rows, and that says nothing about the proofs."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

TIMES = re.compile(r'"(parse|elab|kernel|import)_ms":[0-9.eE+-]+')
COMMENT = re.compile(rb"--[^\n]*|/-")
MARK = re.compile(rb"/-|-/")


class Refused(Exception):
    """The run cannot be compared."""


def blank(text):
    """Whether only space and comments are left. A block comment can have others inside."""
    at = 0
    while True:
        m = COMMENT.search(text, at)
        if text[at:m.start() if m else None].strip():
            return False
        if not m:
            return True
        at, depth = m.end(), m.group() == b"/-"
        while depth:
            m = MARK.search(text, at)
            if not m:
                return False
            at, depth = m.end(), depth + (1 if m.group() == b"/-" else -1)


def check(rows, code, errors, source):
    """The commands of a complete run, or `Refused`."""
    if code not in (0, 1):
        raise Refused(f"the program ended with {code}: {errors.strip()[-300:]}")
    try:
        header, *commands = map(json.loads, rows)
    except ValueError as e:
        raise Refused(f"no rows, or a row that is no JSON: {e}")
    if "import_ms" not in header:
        raise Refused("no row for the file")
    if not commands:
        raise Refused("no commands")
    # A failed import is one row from the start of the file, and a failed parser an empty row. A file
    # without imports has its first command at the start too.
    first, last = commands[0], commands[-1]
    for c, stopped in (first, len(commands) == 1 and first["start"] == 0), (last, last["start"] == last["end"]):
        if stopped and c["status"] != "ok":
            raise Refused(f"stopped at {c['name']}: {c['status']}")
    # Exit status 1 means that a command failed, and its row has to say so.
    if code != any(c["status"] != "ok" for c in commands):
        raise Refused(f"exit status {code} does not agree with the rows")
    for a, b in zip(commands, commands[1:] + [{"start": len(source)}]):
        if b["start"] < a["end"] or not blank(source[a["end"]:b["start"]]):
            raise Refused(f"no row for the source after byte {a['end']}")
    return commands


def declarations(commands):
    return sum(len(c["declarations"]) for c in commands)


def compare(one, other, source):
    """(commands, declarations, places of different rows). Each run is (rows, exit status, errors)."""
    commands = check(*one, source)
    plain = [TIMES.sub("", r) for r in one[0]], [TIMES.sub("", r) for r in other[0]]
    if len(plain[0]) != len(plain[1]):
        raise Refused(f"{len(plain[0])} sequential rows and {len(plain[1])} with workers: {other[2].strip()[-300:]}")
    different = [i for i, (a, b) in enumerate(zip(*plain)) if a != b]
    if not different:
        check(*other, source)
    return len(commands), declarations(commands), different


def run(command, limit):
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=limit)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Refused(f"{type(e).__name__}: {command[0]}")
    return p.stdout.splitlines(), p.returncode, p.stderr


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--jobs", default="1,2,8,32")
    p.add_argument("--rounds", type=int, default=1)
    p.add_argument("--mathlib", default=os.environ.get("MATHLIB", "."))
    p.add_argument("--sequential", default=".build/loeb-elab")
    p.add_argument("--parallel", default=".build/proofs")
    p.add_argument("--limit", type=float, default=900)
    args = p.parse_args()
    bad = 0
    # The programs take their options from the place of the file, which they only see in absolute paths.
    args.mathlib = os.path.abspath(args.mathlib)
    for file in map(Path.absolute, args.files):
        try:
            source = file.read_bytes()
            inside = Path(args.mathlib) in file.parents
            one = run([args.sequential, str(file), *(["--mathlib", args.mathlib] if inside else [])], args.limit)
        except (OSError, Refused) as e:
            print(f"REFUSED {file}: sequential: {e}", flush=True)
            bad += 1
            continue
        for jobs in args.jobs.split(",") * args.rounds:
            try:
                other = run([args.parallel, jobs, args.mathlib, str(file)], args.limit)
                commands, made, different = compare(one, other, source)
            except Refused as e:
                print(f"REFUSED {file}, {jobs} jobs: {e}", flush=True)
                bad += 1
                continue
            notes = [x for x in other[2].splitlines() if x.startswith("parallel:")]
            print(f"{'DIFFERENT' if different else 'equal'} {file}, {jobs} jobs: {commands} commands, {made} declarations, "
                  f"{len(different)} different rows {different[:5]}, notes {len(notes)}", flush=True)
            for note in notes[:5]:
                print("   ", note[:250], flush=True)
            bad += bool(different)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
