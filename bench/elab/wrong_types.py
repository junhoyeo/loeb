#!/usr/bin/env python3
"""Keep one list of every declaration whose type Lean's kernel found different from Lean's own.

    wrong_types.py add --commit REV --sample NAME DIR...     DIR holds the JSON records of a survey, at any depth
    wrong_types.py kinds --commit REV FILE.md                the output of type_diff.py, for runs that did not record the kind
    wrong_types.py modules OUT.json                          the modules that ever had such a declaration
    wrong_types.py sentence [--commit REV]                   the sentence for the README, for one commit

`add` stores which files a run verified and what it found, in bench/elab/wrong-types.json, and renders
wrong-types.md. Nothing in the two files is written by hand. A file without a verdict (limit, crash)
is not evidence that it has no wrong type, so it does not count as sampled.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess

from compare import HERE
from library_report import type_rows
from render_report import table
from type_audit import ALARM

DATA = HERE/"wrong-types.json"
ORDER, NOT_COMPARED = "order of universe parameters", "not compared"
# Assigned by the orchestrator. Every other owner is a guess and carries a question mark.
ASSIGNED = {"Init.Data.Slice.Lemmas": "do", "Init.Data.Iterators.Lemmas.Combinators.FilterMap": "do",
            "Mathlib.Computability.TuringMachine.StackTuringMachine": "inductive",
            "Mathlib.Topology.Category.LightProfinite.Sequence": "terms", "Lean.Meta.Injective": "match"}
OWNERS = [("commands", r"order of universe parameters"), ("match", r"\.(match|splitter)_|\._sunfold|\._f$|casesOn|matcher"),
          ("commands", r"\._(proof|simp)_"), ("deriving", r"\.inst[A-Z]")]


def owner(module, name, difference):
    """The assigned owner, or a guess by the kind of the declaration; a wrong type carries no message."""
    if module in ASSIGNED:
        return ASSIGNED[module]
    for who, pattern in OWNERS:
        if re.search(pattern, difference if "universe" in pattern else name):
            return who+"?"
    return "open"


def order(commits):
    """The recorded commits from old to new, by commit time."""
    time = {c: int(subprocess.check_output(["git", "-C", HERE, "log", "-1", "--format=%ct", c], text=True)) for c in commits}
    return sorted(commits, key=lambda c: (time[c], c))


def record(directories):
    verified, other, found = [], {}, []
    for p in sorted(p for d in directories for p in Path(d).rglob("[A-Z]*.json")):
        r = json.loads(p.read_text())
        if r["status"] != "ok" or r.get("unverified"):
            other[r["module"]] = r["status"]
            continue
        verified.append(r["module"])
        found += [dict(module=r["module"], name=x["name"], kernel=x["kernel"], difference=x.get("difference", NOT_COMPARED))
                  for x in type_rows(r) if x["category"] == ALARM]
    return dict(verified=verified, other=other, wrong=found)


def read_kinds(text):
    """Module, declaration and kind from the Markdown of type_diff.py."""
    module = name = None
    out = []
    for line in text.splitlines():
        if line.startswith("## "):
            module = line[3:]
        elif line.startswith("### `"):
            name = line[5:-1]
        elif found := re.search(r"Difference: \*\*(.+?)\*\*\.", line):
            if name:
                out.append(dict(module=module, name=name, difference=found[1]))
    return out


def fill(runs, kinds):
    """Give each finding whose run did not record a kind the one of the later comparison."""
    known = {(k["module"], k["name"]): k["difference"] for k in kinds}
    return [dict(r, wrong=[dict(w, difference=known.get((w["module"], w["name"]), NOT_COMPARED))
                           if w["difference"] == NOT_COMPARED else w for w in r["wrong"]]) for r in runs]


def summary(runs, ranked):
    """One row per declaration, with the last commit that measured its file and whether it was wrong there."""
    rows = {}
    for run in runs:
        for w in run["wrong"]:
            row = rows.setdefault((w["module"], w["name"]), dict(module=w["module"], name=w["name"], samples=set(), wrong_on=set()))
            row["samples"].add(run["sample"])
            row["wrong_on"].add(run["commit"])
            if w["difference"] != NOT_COMPARED or "difference" not in row:
                row.update(kernel=w["kernel"], difference=w["difference"])
    measured = defaultdict(set)
    for run in runs:
        for m in run["verified"]:
            measured[m].add(run["commit"])
    for (module, _), row in rows.items():
        last = max(measured[module], key=ranked.index)
        row.update(samples=sorted(row["samples"]), wrong_on=sorted(row["wrong_on"], key=ranked.index), last_measured=last,
                   wrong_now=last in row["wrong_on"], owner=owner(module, row["name"], row["difference"]))
    return [rows[k] for k in sorted(rows)]


def count(runs, commit):
    """N declarations in M of K files on one commit, the files without a verdict, and N by kind."""
    here = [r for r in runs if r["commit"] == commit]
    wrong = {(w["module"], w["name"]): w["difference"] for r in here for w in r["wrong"]}
    verified = {m for r in here for m in r["verified"]}
    return len(wrong), len({m for m, _ in wrong}), len(verified), len({m for r in here for m in r["other"]}-verified), Counter(wrong.values())


def sentence(runs, commit):
    n, m, k, without, kinds = count(runs, commit)
    return (f"{n} declaration{'s' * (n != 1)} in {m} of {k} sampled files on commit {commit[:8]} {'has' if n == 1 else 'have'} "
            "a type that differs from Lean's"
            + (f"; {kinds[ORDER]} of them only in the order of their universe parameters" if n else "")
            + (f"; for {kinds[NOT_COMPARED]} the kind of difference was not compared" if kinds[NOT_COMPARED] else "")
            + (f"; {without} more files have no verdict." if without else "."))


def render(data):
    ranked = order({r["commit"] for r in data["runs"]})
    rows, newest = data["declarations"], ranked[-1]
    runs, later = fill(data["runs"], data["kinds"]), sorted({k["commit"][:8] for k in data["kinds"]})
    now = [r for r in rows if r["wrong_now"]]
    parts = ["# Declarations with a wrong type",
             "Löb accepted these declarations, but Lean's kernel does not find their type equal to the type that Lean gives "
             "the same source. Written by `wrong_types.py` from the records of the surveys.",
             f"**{sentence(runs, newest)}** All {len(rows)} that any recorded run ever found are below; {len(now)} were "
             "still wrong when their file was last measured.",
             "## What was measured",
             table([["Commit", "Sample", "Files with a verdict", "Files without", "Wrong types"],
                    *[[f"`{r['commit'][:8]}`", r["sample"], len(r["verified"]), len(r["other"]), len(r["wrong"])]
                      for r in sorted(data["runs"], key=lambda r: (-ranked.index(r["commit"]), r["sample"]))]])]
    for title, some in (("## Still wrong", now), ("## Right when last measured", [r for r in rows if not r["wrong_now"]])):
        parts += [title, table([["Module", "Declaration", "Difference", "Sample", "Owner", "Last measured"],
                                *[[r["module"], f"`{r['name']}`", r["difference"], ", ".join(r["samples"]), r["owner"],
                                   f"`{r['last_measured'][:8]}`"] for r in some]]) if some else "None."]
    parts.append("- \"Order of universe parameters\": the statement is Lean's, only the list of its universe parameters is ordered "
                 "differently, so explicit universes `foo.{u, v}` mean something else.\n"
                 "- \"Another type\": the types still differ after the universe parameters are matched by position.\n"
                 "- \"Not compared\": the run is older than this column, and no later comparison covers the declaration.\n"
                 + (f"- Runs that did not record the kind take it from a later comparison with `type_diff.py` on {', '.join(f'`{c}`' for c in later)}.\n" if later else "")
                 + "- An owner with a question mark is a guess from the name or kind; the others are assigned.")
    return "\n\n".join(parts)+"\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="action", required=True)
    a, b, c, d = (sub.add_parser(n) for n in ("add", "modules", "sentence", "kinds"))
    a.add_argument("--commit", required=True)
    a.add_argument("--sample", required=True)
    a.add_argument("directories", nargs="+", type=Path)
    b.add_argument("out", type=Path)
    c.add_argument("--commit")
    d.add_argument("--commit", required=True)
    d.add_argument("file", type=Path)
    args = ap.parse_args()
    data = json.loads(DATA.read_text()) if DATA.exists() else dict(declarations=[], runs=[])
    data.setdefault("kinds", [])
    if args.action == "modules":
        args.out.write_text(json.dumps(dict(seed=0, note="Every module in which a recorded run found a wrong type.",
                                            modules=sorted({r["module"] for r in data["declarations"]})), indent=1)+"\n")
        return
    if args.action == "sentence":
        full = [x["commit"] for x in data["runs"] if not args.commit or x["commit"].startswith(args.commit)]
        print(sentence(fill(data["runs"], data["kinds"]), order(set(full))[-1]))
        return
    commit = subprocess.check_output(["git", "-C", HERE, "rev-parse", "--verify", args.commit+"^{commit}"], text=True).strip()
    runs, kinds = data["runs"], data["kinds"]
    if args.action == "kinds":
        new = [dict(k, commit=commit) for k in read_kinds(args.file.read_text())]
        if not new:
            raise SystemExit("no declaration with a kind")
        names = {(k["module"], k["name"]) for k in new}
        kinds = sorted([k for k in kinds if (k["module"], k["name"]) not in names]+new, key=lambda k: (k["module"], k["name"]))
    else:
        run = dict(commit=commit, sample=args.sample, **record(args.directories))
        if not run["verified"]:
            raise SystemExit("no file with a verdict")
        runs = [r for r in runs if (r["commit"], r["sample"]) != (commit, args.sample)]+[run]
    ranked = order({r["commit"] for r in runs})
    runs.sort(key=lambda r: (ranked.index(r["commit"]), r["sample"]))
    data = dict(declarations=summary(fill(runs, kinds), ranked), kinds=kinds, runs=runs)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1)+"\n")
    DATA.with_suffix(".md").write_text(render(data))
    print(sentence(fill(runs, kinds), ranked[-1] if args.action == "kinds" else commit))


if __name__ == "__main__":
    main()
