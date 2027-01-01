#!/usr/bin/env python3
"""Show Löb's type and Lean's type of declarations side by side, as a Markdown section per module.

    type_diff.py --loeb-elab EXE [--mathlib DIR] MODULE NAME...      MATHLIB and LEAN_PATH as for the surveys

"order of universe parameters" means: the two types are the same expression with the same universe
names, and only the list of parameters is ordered differently. Otherwise Löb's parameters take Lean's
names by position, as in the kernel audit, and the first subterms that still differ are shown; `…`
cuts deep terms.
"""
import argparse
import json
from pathlib import Path
import subprocess

from compare import LEAN, absolute, frontend, lean, lines, root_pair, split_stream


def level(rec, i):
    n = rec["nodes"][i]
    if n[0] == "zero":
        return "0"
    if n[0] == "param":
        return ".".join(map(str, n[1]))
    if n[0] == "succ":
        return f"{level(rec, n[1])}+1"
    return f"({n[0]} {level(rec, n[1])} {level(rec, n[2])})"


def show(rec, i, ctx=(), depth=0, limit=9):
    n = rec["nodes"][i]
    kind = n[0]
    if depth > limit:
        return "…"

    def sub(j, inner=ctx):
        return show(rec, j, inner, depth+1, limit)
    if kind == "bvar":
        return ctx[-1-n[1]] if n[1] < len(ctx) else f"#{n[1]}"
    if kind == "const":
        us = ", ".join(level(rec, j) for j in n[2])
        return ".".join(map(str, n[1]))+(f".{{{us}}}" if us else "")
    if kind == "sort":
        return f"Sort ({level(rec, n[1])})"
    if kind == "app":
        args = []
        while rec["nodes"][i][0] == "app":
            args.append(rec["nodes"][i][2])
            i = rec["nodes"][i][1]
        return "("+" ".join([sub(i), *(sub(a) for a in reversed(args))])+")"
    if kind in ("lam", "pi"):
        name = ".".join(map(str, n[1])) or "_"
        return f"({'fun' if kind == 'lam' else '∀'} ({name} : {sub(n[3])}), {sub(n[4], ctx+(name,))})"
    if kind == "proj":
        return f"{sub(n[3])}.{n[2]+1}"
    return json.dumps(n[1], ensure_ascii=False) if kind in ("nat", "str") else kind


def same(a, i, b, j, ctx=()):
    """The first pair of subterms that differ, with the names of the bound variables, or None."""
    x, y = a["nodes"][i], b["nodes"][j]
    if x[0] != y[0]:
        return i, j, ctx
    if x[0] == "app":
        found = same(a, x[1], b, y[1], ctx) or same(a, x[2], b, y[2], ctx)
        # A differing head or argument says little alone: show the application around it.
        return (i, j, ctx) if found and found[:2] in ((x[1], y[1]), (x[2], y[2])) else found
    if x[0] in ("lam", "pi"):
        if x[2] != y[2]:
            return i, j, ctx
        return same(a, x[3], b, y[3], ctx) or same(a, x[4], b, y[4], ctx+(".".join(map(str, x[1])) or "_",))
    if x[0] == "proj":
        return (i, j, ctx) if x[1:3] != y[1:3] else same(a, x[3], b, y[3], ctx)
    return None if show(a, i) == show(b, j) else (i, j, ctx)


def by_position(ref, got):
    """Löb's record with the universe parameters renamed to Lean's by their position."""
    if len(ref["params"]) != len(got["params"]):
        return got
    names = {json.dumps(g): r for g, r in zip(got["params"], ref["params"])}
    nodes = [["param", names.get(json.dumps(n[1]), n[1])] if n[0] == "param" else n for n in got["nodes"]]
    return dict(got, nodes=nodes, params=ref["params"])


def verdict(ref, got):
    a, b = root_pair(ref, got, ignore_binder_names=True, ignore_nondep=True)
    if a[1] != b[1]:
        a, b = root_pair(ref, by_position(ref, got), ignore_binder_names=True, ignore_nondep=True)
        return "another type" if a[1] != b[1] else "names of universe parameters"
    if a[0] == b[0]:
        return "equal"
    return "order of universe parameters" if sorted(map(str, ref["params"])) == sorted(map(str, got["params"])) else "other universe parameters"


def params(rec):
    return " ".join(".".join(map(str, p)) for p in rec["params"]) or "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb-elab", required=True, type=absolute)
    ap.add_argument("--mathlib", type=absolute)
    ap.add_argument("module")
    ap.add_argument("names", nargs="+")
    args = ap.parse_args()
    math = args.mathlib if args.module.startswith("Mathlib") else None
    core = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())/"src/lean"
    file = (math or core).joinpath(*args.module.split(".")).with_suffix(".lean")
    ref = {r["name"]: r for r in lean([file, args.module])}
    p = subprocess.run(frontend(str(args.loeb_elab), file, math), text=True, capture_output=True)
    raw = file.read_bytes()
    _, cmds = split_stream(list(lines(p.stdout)), file)
    got = {d["name"]: (c, d) for c in cmds for d in c.get("declarations", []) if "nodes" in d}
    print(f"## {args.module}\n")
    for name in args.names:
        print(f"### `{name}`\n")
        if name not in got:
            print("Löb does not give this declaration now.\n")
            continue
        command, mine = got[name]
        theirs, kind = ref[name], verdict(ref[name], got[name][1])
        print(f"Line {raw[:command['start']].count(10)+1}. Difference: **{kind}**.\n\n```text\n"
              f"Lean parameters: {params(theirs)}\nLöb parameters:  {params(mine)}")
        if kind == "another type":
            mine = by_position(theirs, mine)
            i, j, ctx = same(theirs, theirs["type"], mine, mine["type"]) or (theirs["type"], mine["type"], ())
            print(f"\nLean: {show(theirs, i, ctx)}\n\nLöb:  {show(mine, j, ctx)}")
        print("```\n")


if __name__ == "__main__":
    main()
