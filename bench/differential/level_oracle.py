#!/usr/bin/env python3
"""Write kernel/levels_oracle_tests.blood: universe levels with the verdicts of the real Lean kernel.

    python3 bench/differential/level_oracle.py [--seed 9] [--pairs 2400] [--insts 800] [--out FILE]

The questions depend only on the seed and the two counts. LevelOracle.lean, next to this file,
puts them to the kernel of Lean 4.35.0 and documents the notation. The script prints how many
Lean accepted, and how many pairs have equal values for all parameters in 0..5.
"""
import argparse
import itertools
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean", "--run", str(HERE / "LevelOracle.lean")]
PARAMS = "abcd"
DEPTH = 4
CHUNK = 100  # lines per test, so that each test stays within the step budget of the VM

# The pairs of issue #9; one pair in both orders of its parameters, of which Lean accepts only the
# first; and two pairs for steps of `normalize` that random levels miss.
FIXED_PAIRS = ["IaS0 MaS0", "IcIac IaIac", "MMabSc IMabSc", "MaSb IaSb", "MbSa IbSa",
               "MSIaSbMaSb SIaSb", "MMabMSbc MaMSbc"]

# A level is "0", a parameter, ("S", x), ("M", x, y) or ("I", x, y).
ENVS = [dict(zip(PARAMS, vs), **{"0": 0}) for vs in itertools.product(range(6), repeat=len(PARAMS))]


def show(l):
    return l if isinstance(l, str) else l[0] + "".join(map(show, l[1:]))


def parse(text):
    def go(i):
        if text[i] not in "SMI":
            return text[i], i + 1
        kids, j = [], i + 1
        for _ in range(1 if text[i] == "S" else 2):
            kid, j = go(j)
            kids.append(kid)
        return (text[i], *kids), j
    return go(0)[0]


def depth(l):
    return 0 if isinstance(l, str) else 1 + max(map(depth, l[1:]))


def value(l, env):
    if isinstance(l, str):
        return env[l]
    if l[0] == "S":
        return value(l[1], env) + 1
    a, b = value(l[1], env), value(l[2], env)
    return 0 if l[0] == "I" and b == 0 else max(a, b)


def rename(l, names):
    return names.get(l, l) if isinstance(l, str) else (l[0], *(rename(x, names) for x in l[1:]))


def gen(rng, d):
    if d == 0 or rng.random() < 0.15:
        return rng.choice("0" + PARAMS * 2)
    op = rng.choice("SMMIII")
    return (op, *(gen(rng, d - 1) for _ in range(1 if op == "S" else 2)))


def rewrites(l):
    """Levels with the value of `l` for all parameters, by one law at the root."""
    out = [("M", l, l), ("I", l, l), ("M", l, "0"), ("M", "0", l), ("I", "0", l), ("I", ("S", "0"), l)]
    if isinstance(l, str):
        return out
    op, a, b = l[0], l[1], l[-1]
    if op == "S":
        out += [("M", l, a), ("M", l, ("S", "0")), ("I", a, l)]
        if a[0] == "M":
            out.append(("M", ("S", a[1]), ("S", a[2])))
    if op == "M":
        out += [("M", b, a), ("M", a, l), ("M", l, b)]
        if a == b:
            out.append(a)
        if a[0] == "M":
            out.append(("M", a[1], ("M", a[2], b)))
        if b[0] == "M":
            out.append(("M", ("M", a, b[1]), b[2]))
        if a[0] == b[0] == "S":
            out.append(("S", ("M", a[1], b[1])))
        if b[0] == "S":
            out.append(("I", a, b))
    if op == "I":
        out += [("I", a, l), ("I", b, l), ("M", l, b)]
        if a == b or b == "0":
            out.append(b)
        if b[0] == "S":
            out.append(("M", a, b))
        if b[0] == "M":
            out.append(("M", ("I", a, b[1]), ("I", a, b[2])))
        if b[0] == "I":
            out += [("I", b[1], ("I", a, b[2])), ("I", ("M", a, b[1]), b[2])]
        if a[0] == "M":
            out.append(("M", ("I", a[1], b), ("I", a[2], b)))
    return out


def rewrite(rng, l):
    """One law at a random place in `l`."""
    if isinstance(l, str) or rng.random() < 0.4:
        return rng.choice(rewrites(l))
    i = rng.randrange(1, len(l))
    return (*l[:i], rewrite(rng, l[i]), *l[i + 1:])


def pairs(rng, count):
    """A third random, a third equal by laws, a third earlier pairs with permuted parameters."""
    seen = dict.fromkeys(FIXED_PAIRS)
    made = [tuple(map(parse, p.split(" "))) for p in FIXED_PAIRS]
    while len(seen) < count:
        kind = len(seen) % 3
        if kind == 0:
            a, b = gen(rng, rng.randint(1, DEPTH)), gen(rng, rng.randint(1, DEPTH))
        elif kind == 1:
            a = b = gen(rng, rng.randint(1, DEPTH))
            for _ in range(rng.randint(1, 4)):
                a, b = rewrite(rng, a), rewrite(rng, b)
        else:
            names = dict(zip(PARAMS, rng.sample(PARAMS, len(PARAMS))))
            a, b = (rename(l, names) for l in rng.choice(made))
        if a != b and max(depth(a), depth(b)) <= DEPTH:
            made.append((a, b))
            seen[f"{show(a)} {show(b)}"] = None
    return list(seen)


def insts(rng, count):
    seen = {}
    while len(seen) < count:
        l = gen(rng, rng.randint(2, DEPTH))
        if any(p in show(l) for p in PARAMS):
            seen[" ".join([show(l), *(show(gen(rng, rng.randint(0, 2))) for _ in PARAMS)])] = None
    return list(seen)


def ask(questions):
    """Lean's verdict for each question: `+` or `-`."""
    run = subprocess.run(LEAN, input="\n".join(questions), capture_output=True, text=True)
    lines = run.stdout.splitlines()
    if run.returncode != 0 or [line[2:] for line in lines] != questions:
        raise SystemExit(f"Lean did not answer every question: {run.stderr}")
    return [line[0] for line in lines]


def same_values(pair):
    a, b = map(parse, pair.split(" "))
    return all(value(a, env) == value(b, env) for env in ENVS)


HEADER = '''namespace loeb

// Written by bench/differential/level_oracle.py with {command}. Do not edit.
//
// Each line has the verdict of the Lean 4.35.0 kernel, `+` or `-`, and then levels in the
// notation of `level_from_text`.

/// `V L1 L2`: `V` is Lean's `is_equivalent(L1, L2)`.
priv fn oracle_pair(line: str) needs {{ std.test.Asserts }} {{
    let ls: Vec<Level> = []
    let room = full_room()
    let own = text_params(mut ls)
    let at: u64 = 2
    let a = level_from_text(mut ls, line, mut at, own)
    at += 1
    let b = level_from_text(mut ls, line, mut at, own)
    std.test.assert_eq(line, level_eq(mut ls, mut room, a, b), line.starts_with("+"))
}}

/// `V L A0 A1 A2 A3`: `V` is Lean's `is_equivalent(succ (instantiate L A), succ M)`, where `M`
/// is `L` with the arguments in place of the parameters, as written.
priv fn oracle_inst(line: str) needs {{ std.test.Asserts }} {{
    let ls: Vec<Level> = []
    let room = full_room()
    let own = text_params(mut ls)
    let at: u64 = 2
    let l = level_from_text(mut ls, line, mut at, own)
    let us: Vec<u64> = []
    for _ in 0..4 {{
        at += 1
        us.push(level_from_text(mut ls, line, mut at, own))
    }}
    at = 2
    let m = level_from_text(mut ls, line, mut at, us)
    let i = level_instantiate(mut ls, mut room, l, us)
    let x = succ(mut ls, i)
    let y = succ(mut ls, m)
    std.test.assert_eq(line, level_eq(mut ls, mut room, x, y), line.starts_with("+"))
}}
'''


def tests(title, check, lines):
    out = []
    for i in range(0, len(lines), CHUNK):
        rows = "\n".join(lines[i:i + CHUNK])
        out.append(f'\ntest "{title}, part {i // CHUNK + 1}" {{\n'
                   f'    for line in r#"{rows}"#.lines() {{ {check}(line) }}\n}}\n')
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=9)
    ap.add_argument("--pairs", type=int, default=2400)
    ap.add_argument("--insts", type=int, default=800)
    ap.add_argument("--out", type=Path, default=HERE.parents[1] / "kernel" / "levels_oracle_tests.blood")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    ps, ins = pairs(rng, args.pairs), insts(rng, args.insts)
    said = ask([f"eq {p}" for p in ps] + [f"inst {i}" for i in ins])
    pair_said, inst_said = said[:len(ps)], said[len(ps):]
    command = f"--seed {args.seed} --pairs {args.pairs} --insts {args.insts}"
    args.out.write_text(
        HEADER.format(command=command)
        + tests("Lean's verdict on pairs of levels", "oracle_pair", [f"{v} {p}" for v, p in zip(pair_said, ps)])
        + tests("Lean's verdict on instantiated levels", "oracle_inst", [f"{v} {i}" for v, i in zip(inst_said, ins)]))
    equal = [same_values(p) for p in ps]
    print(f"pairs: {len(ps)}, Lean accepts {pair_said.count('+')}, rejects {pair_said.count('-')}")
    print(f"pairs with equal values: {sum(equal)}, Lean rejects "
          f"{sum(e and v == '-' for e, v in zip(equal, pair_said))} of them")
    print(f"pairs with different values that Lean accepts: {sum(not e and v == '+' for e, v in zip(equal, pair_said))}")
    print(f"instantiations: {len(ins)}, Lean accepts {inst_said.count('+')}, rejects {inst_said.count('-')}")


if __name__ == "__main__":
    main()
