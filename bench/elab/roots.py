#!/usr/bin/env python3
"""Root causes of the commands that fail in a strict run of loeb-elab.

    loeb-elab FILE.lean --search ... > run.jsonl
    python3 bench/elab/roots.py FILE.lean run.jsonl [COUNT]

A failed command is a root when it mentions no declaration of an earlier failed command. The
output lists the roots by the number of later failures that depend on them. Names are matched by
their text, so a dependency can be wrong in rare cases; the statuses are those of loeb-elab.
"""
import json
import re
import sys

COMMENT = re.compile(r"/-.*?-/|--[^\n]*", re.S)
DECL = re.compile(r"\b(?:theorem|lemma|def|abbrev|inductive|structure|class|instance|opaque|axiom)\s+([^\s:({\[]+)")
TOKEN = re.compile(r"[A-Za-z_][\w'.!?₁₂₃]*")


def failures(source, rows, origin_names=None):
    """Failed strict rows, extracted names and root ancestor indices (source-name heuristic)."""
    failed, first, exact, explicit = [], {}, {}, []
    origin_names = origin_names or {}
    for row in rows:
        if "status" not in row or row["status"] == "ok":
            continue
        text = COMMENT.sub("", source[row["start"]:row["end"]].decode())
        match = DECL.search(text)
        name = match.group(1) if match else None
        failed.append((row, name, set(TOKEN.findall(text))))
        reported = re.fullmatch(r"unsupported: depends on failed (.+)", row["status"])
        explicit.append(exact.get(reported[1]) if reported else None)
        for declared in filter(None, [row.get("name"), *row.get("names", []), *origin_names.get(id(row), ())]):
            exact[declared] = len(failed)-1
        for declared in filter(None, [name, *row.get("names", [])]):
            first.setdefault(declared, len(failed) - 1)

    parents = []
    for i, (_, name, tokens) in enumerate(failed):
        used = {at for declared, at in first.items() if at < i and declared != name
                and (declared in tokens or (len(declared.split(".")[-1]) > 3 and declared.split(".")[-1] in tokens))}
        parents.append({explicit[i]} if explicit[i] is not None else used)
    above = []
    for used in parents:
        above.append(used.union(*(above[at] for at in used)))
    root_ids = {i for i, used in enumerate(parents) if not used}
    return [(row, name, (ancestors & root_ids) or {i})
            for i, ((row, name, _), ancestors) in enumerate(zip(failed, above))]


def main():
    source = open(sys.argv[1], "rb").read()
    with open(sys.argv[2]) as f:
        failed = failures(source, [json.loads(line) for line in f])
    roots = {i: 0 for i, (_, _, r) in enumerate(failed) if r == {i}}
    for i, (_, _, r) in enumerate(failed):
        for root in r - {i}:
            roots[root] += 1
    print(f"{len(failed)} failed commands, {len(roots)} roots")
    order = sorted(roots, key=lambda i: -roots[i])
    for i in order[:int(sys.argv[3]) if len(sys.argv)>3 else None]:
        row, name, _ = failed[i]
        print(f"{roots[i]:4}  line {source[:row['start']].count(10) + 1:5}  {name or '-'}  {row['status'][:120]}")


if __name__ == "__main__":
    main()
