#!/usr/bin/env python3
"""Write kernel/level_order_tests.blood: the order of universe levels according to the real Lean kernel.

    python3 bench/inductive/geq_oracle.py [--seed 11] [--pairs 1500] [--out FILE]

The questions depend only on the seed and the count. GeqOracle.lean, next to this file, puts them
to the kernel of Lean 4.35.0. The levels and their notation are those of
bench/differential/level_oracle.py.
"""
import argparse
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "differential"))
from level_oracle import CHUNK, DEPTH, ENVS, PARAMS, depth, gen, parse, rewrite, show, value  # noqa: E402

LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean", "--run", str(HERE / "GeqOracle.lean")]

# One pair for each line of `is_geq_core` that decides, both ways where it can.
FIXED = ["Sa 0", "Mab a", "Mab Mba", "MSab MSaSb", "a Iba", "Mab Iba", "MSaSb IaSb", "Iab b",
         "Iab a", "SSa Sa", "Sa SSa", "S0 S0", "S0 SS0", "SIab Sb", "SIab SSb", "Sa Sb", "SMab Sa",
         "SSIab SSb"]


def is_prop(l):
    """Lean's `normalizes_to_zero`: the kernel accepts every field then."""
    if isinstance(l, str):
        return l == "0"
    return {"S": False, "M": is_prop(l[1]) and is_prop(l[-1]), "I": is_prop(l[-1])}[l[0]]


def larger(rng, l):
    """A level that is at least `l` for all parameters, by one law at the root."""
    other = gen(rng, rng.randint(0, 1))
    return rng.choice([("S", l), ("M", l, other), ("M", other, l), ("I", other, l)])


def pairs(rng, count):
    """A third random, two thirds provable by laws, of which one half with the sides swapped."""
    seen = dict.fromkeys(FIXED)
    while len(seen) < count:
        b = gen(rng, rng.randint(1, DEPTH - 1))
        if len(seen) % 3 == 0:
            a = gen(rng, rng.randint(1, DEPTH))
        else:
            a = b
            for _ in range(rng.randint(1, 2)):
                a = larger(rng, a)
            for _ in range(rng.randint(0, 2)):
                a, b = rewrite(rng, a), rewrite(rng, b)
            if len(seen) % 3 == 2 and rng.random() < 0.5:
                a, b = b, a
        if a != b and not is_prop(a) and max(depth(a), depth(b)) <= DEPTH + 1:
            seen[f"{show(a)} {show(b)}"] = None
    return list(seen)


def ask(questions):
    run = subprocess.run(LEAN, input="\n".join(questions), capture_output=True, text=True)
    lines = run.stdout.splitlines()
    if run.returncode != 0 or [line[2:] for line in lines] != questions:
        raise SystemExit(f"Lean did not answer every question: {run.stderr}")
    return lines


HEADER = """namespace loeb

// Written by bench/inductive/geq_oracle.py with {command}. Do not edit.
//
// Each line has the verdict of the Lean 4.35.0 kernel, `+` or `-`, and then two levels in the
// notation of `level_from_text`.

/// `V L1 L2`: `V` is Lean's `is_geq(L1, L2)`.
priv fn oracle_geq(line: str) needs {{ std.test.Asserts }} {{
    let ls: Vec<Level> = []
    let room = full_room()
    let own = text_params(mut ls)
    let at: u64 = 2
    let a = level_from_text(mut ls, line, mut at, own)
    at += 1
    let b = level_from_text(mut ls, line, mut at, own)
    let before = ls.len()
    std.test.assert_eq(line, level_geq(mut ls, mut room, a, b), line.starts_with("+"))
    std.test.assert_eq("the arena is as before", ls.len(), before)
}}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--pairs", type=int, default=1500)
    ap.add_argument("--out", type=Path, default=HERE.parents[1] / "kernel" / "level_order_tests.blood")
    args = ap.parse_args()
    lines = ask(pairs(random.Random(args.seed), args.pairs))
    out = [HEADER.format(command=f"--seed {args.seed} --pairs {args.pairs}")]
    for i in range(0, len(lines), CHUNK):
        rows = "\n".join(lines[i:i + CHUNK])
        out.append(f'\ntest "Lean\'s verdict on the order of levels, part {i // CHUNK + 1}" {{\n'
                   f'    for line in r#"{rows}"#.lines() {{ oracle_geq(line) }}\n}}\n')
    args.out.write_text("".join(out))
    said = [line[0] == "+" for line in lines]
    holds = [all(value(a, env) >= value(b, env) for env in ENVS)
             for a, b in (map(parse, line[2:].split(" ")) for line in lines)]
    print(f"pairs: {len(lines)}, Lean accepts {sum(said)}, rejects {len(said) - sum(said)}")
    print(f"pairs that hold for all parameters in 0..5: {sum(holds)}, Lean rejects "
          f"{sum(h and not s for h, s in zip(holds, said))} of them")
    print(f"pairs that do not hold and that Lean accepts: {sum(s and not h for h, s in zip(holds, said))}")


if __name__ == "__main__":
    main()
