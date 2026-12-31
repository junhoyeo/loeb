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


def main():
    source = open(sys.argv[1], "rb").read()
    rows = [json.loads(line) for line in open(sys.argv[2])]
    failed, first = [], {}
    for row in rows:
        if "status" not in row or row["status"] == "ok":
            continue
        text = COMMENT.sub("", source[row["start"]:row["end"]].decode())
        match = DECL.search(text)
        name = match.group(1) if match else None
        failed.append((row, name, set(TOKEN.findall(text))))
        for declared in filter(None, [name, *row.get("names", [])]):
            first.setdefault(declared, len(failed) - 1)

    parents = []
    for i, (_, name, tokens) in enumerate(failed):
        used = {at for declared, at in first.items() if at < i and declared != name
                and (declared in tokens or (len(declared.split(".")[-1]) > 3 and declared.split(".")[-1] in tokens))}
        parents.append(used)
    above = []
    for used in parents:
        above.append(used.union(*(above[at] for at in used)))
    blocked = [sum(i in ancestors for ancestors in above) for i in range(len(failed))]
    roots = sorted((i for i, used in enumerate(parents) if not used), key=lambda i: -blocked[i])
    print(f"{len(failed)} failed commands, {len(roots)} roots")
    for i in roots[:int(sys.argv[3]) if len(sys.argv) > 3 else None]:
        row, name, _ = failed[i]
        print(f"{blocked[i]:4}  line {source[:row['start']].count(10) + 1:5}  {name or '-'}  {row['status'][:120]}")


if __name__ == "__main__":
    main()
