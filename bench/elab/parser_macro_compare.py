#!/usr/bin/env python3
"""Compare Löb with a fresh Lean step for each recorded macro invocation.

Generate CASES with parser_macro_inventory.lean FILE MODULE CASES, then supply
the matching MODULE and a search path that includes the toolchain's lib/lean.
"""
import argparse
import collections
import json
from pathlib import Path
import subprocess
import tempfile


def escape(s):
    return s.replace("\\", "\\\\").replace(" ", "\\s").replace("\n", "\\n") or "\\e"


def dump(tree):
    if tree is None:
        yield "missing"
    elif tree[0] == "a":
        yield "atom 0 0 " + escape(tree[1])
    elif tree[0] == "i":
        yield f"ident 0 0 {escape(tree[2])} {escape(tree[1])}"
    else:
        for child in tree[1]:
            yield from dump(child)
        yield f"node 0 0 {escape(tree[0])} {len(tree[1])}"


def compare(args):
    cases = [json.loads(line) for line in args.cases.read_text().splitlines()]
    with tempfile.TemporaryDirectory() as tmp:
        source, handlers = (Path(tmp, p) for p in ("syntax", "handlers"))
        with source.open("w") as out, handlers.open("w") as names:
            for _, handler, before, _, _ in cases:
                print(*dump(before), "command", sep="\n", file=out)
                print(handler.replace("«", "").replace("»", ""), file=names)
        result = subprocess.run([args.runner, args.module, args.search, str(source),
                                 str(handlers)], text=True, capture_output=True, check=True)
    outputs = result.stdout.split("command\n")
    if outputs.pop() or len(outputs) != len(cases):
        raise RuntimeError(result.stderr or "incomplete macro replay")
    failures = collections.Counter()
    for (_, handler, _, _, expected), actual in zip(cases, outputs):
        if expected is None or actual != "\n".join(dump(expected)) + "\n":
            failures[handler] += 1
    print(f"{args.module}: {len(cases) - sum(failures.values())}/{len(cases)} exact")
    for handler, count in failures.most_common():
        print(f"  {handler}: {count} differences")
    return not failures and bool(cases)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("module")
    ap.add_argument("cases", type=Path)
    ap.add_argument("--runner", required=True)
    ap.add_argument("--search", required=True)
    raise SystemExit(0 if compare(ap.parse_args()) else 1)
