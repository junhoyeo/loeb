#!/usr/bin/env python3
"""Keep one list of every declaration whose type Lean's kernel found different from Lean's own.

    wrong_types.py add --commit REV --sample NAME DIR...     DIR holds the JSON records of a survey, at any depth
    wrong_types.py kinds --commit REV FILE.md                the output of type_diff.py, for runs that did not record the kind
    wrong_types.py modules OUT.json                          the modules that ever had such a declaration
    wrong_types.py sentence [--commit REV]                   the sentence for the README, for one commit

`add` stores which files a run verified and what it found, in bench/elab/wrong-types.json, and renders
wrong-types.md. Nothing in the two files is written by hand. A file without a verdict (limit, crash)
is not evidence that it has no wrong type, so it does not count as sampled. A finding is over only when
the declaration is identical to Lean's: one that fails or is rejected later is named apart.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess

from compare import CHECKED, HERE
from library_report import type_rows
from render_report import table
from type_audit import ALARM, EQUAL, UNKNOWN

DATA = HERE/"wrong-types.json"
ORDER, NOT_COMPARED = "order of universe parameters", "not compared"
IDENTICAL, WRONG, ABSENT = "identical", "still another type", "no longer produced"
RIGHT_TYPE, UNDECIDED, NO_STATE = "right type, not identical", "not decided", "not recorded"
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
    """The recorded commits from old to new; `commits` maps each one to its time, as a clone may not have them all."""
    return sorted(commits, key=lambda c: (commits[c], c))


def state(name, unmatched, types):
    """What became of a declaration in one run: `unmatched` has its verdict, `types` the category of a different type."""
    if name not in unmatched:
        return IDENTICAL
    result, reason = unmatched[name]
    if types.get(name) == ALARM:
        return WRONG
    if result in ("error", "unsupported", "not reached"):
        return ABSENT+(f" ({' '.join(reason.split())[:120]})" if reason else f" ({result})")
    return RIGHT_TYPE if result == CHECKED or types.get(name) == EQUAL else UNDECIDED


def record(directories, known=()):
    """The findings of a run, and the state of every declaration in `known` whose file it verified."""
    verified, other, found, states, undecided = [], {}, [], [], []
    for p in sorted(p for d in directories for p in Path(d).rglob("[A-Z]*.json")):
        r = json.loads(p.read_text())
        if r["status"] != "ok" or r.get("unverified"):
            other[r["module"]] = r["status"]
            continue
        verified.append(r["module"])
        found += [dict(module=r["module"], name=x["name"], kernel=x["kernel"], difference=x.get("difference", NOT_COMPARED))
                  for x in type_rows(r) if x["category"] == ALARM]
        types = {x["name"]: x["category"] for x in type_rows(r)}
        undecided += [dict(module=r["module"], name=n) for n, c in types.items() if c == UNKNOWN]
        names = {n for m, n in known if m == r["module"]} | {x["name"] for x in found if x["module"] == r["module"]}
        states += [dict(module=r["module"], name=n, state=state(n, r["unmatched"], types) if "unmatched" in r else NO_STATE) for n in sorted(names)]
    return dict(verified=verified, other=other, wrong=found, states=states, undecided=undecided)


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
    states = {(r["commit"], x["module"], x["name"]): x["state"] for r in runs for x in r["states"]}
    for (module, name), row in rows.items():
        last = max(measured[module], key=ranked.index)
        row.update(samples=sorted(row["samples"]), wrong_on=sorted(row["wrong_on"], key=ranked.index), last_measured=last,
                   state=states.get((last, module, name), NO_STATE), owner=owner(module, row["name"], row["difference"]))
    return [rows[k] for k in sorted(rows)]


def count(runs, commit):
    """N declarations in M of K files on one commit, the files without a verdict, N by kind, and the earlier
    findings that the commit no longer produces, and the types for which Lean's kernel gave no verdict."""
    here = [r for r in runs if r["commit"] == commit]
    wrong = {(w["module"], w["name"]): w["difference"] for r in here for w in r["wrong"]}
    verified = {m for r in here for m in r["verified"]}
    absent = {(x["module"], x["name"]) for r in here for x in r["states"] if x["state"].startswith(ABSENT)}
    return len(wrong), len({m for m, _ in wrong}), len(verified), len({m for r in here for m in r["other"]}-verified), Counter(wrong.values()), len(absent), len({(x["module"], x["name"]) for r in here for x in r["undecided"]})


def sentence(runs, commit):
    n, m, k, without, kinds, absent, undecided = count(runs, commit)
    return (f"{n} declaration{'s' * (n != 1)} in {m} of {k} sampled files on commit {commit[:8]} {'has' if n == 1 else 'have'} "
            "a type that differs from Lean's"
            + (f"; {kinds[ORDER]} of them only in the order of their universe parameters" if n else "")
            + (f"; for {kinds[NOT_COMPARED]} the kind of difference was not compared" if kinds[NOT_COMPARED] else "")
            + (f"; {absent} more that had one on an earlier commit {'is' if absent == 1 else 'are'} no longer produced (failed or rejected)" if absent else "")
            + (f"; for {undecided} more Lean's kernel gave no verdict on the type" if undecided else "")
            + (f"; {without} more files have no verdict." if without else "."))


def render(data):
    ranked = order({r["commit"]: r["time"] for r in data["runs"]})
    rows, newest = data["declarations"], ranked[-1]
    runs, later = fill(data["runs"], data["kinds"]), sorted({k["commit"][:8] for k in data["kinds"]})
    ended = [(WRONG, "Still another type", ""),
             (ABSENT, "No longer produced", "The command fails, the kernel rejects it, or it is not reached. This is not a fix."),
             (RIGHT_TYPE, "Right type, not identical", "The type is Lean's or equal to it for Lean's kernel, but the declaration is not identical to Lean's."),
             (UNDECIDED, "Not decided", "The type differs, and the kernel comparison gave no verdict."),
             (NO_STATE, "Not recorded", "The run has no record by name."), (IDENTICAL, "Identical to Lean's now", "")]
    groups = {s: [r for r in rows if r["state"].startswith(s)] for s, _, _ in ended}
    parts = ["# Declarations with a wrong type",
             "Löb accepted these declarations, but Lean's kernel does not find their type equal to the type that Lean gives "
             "the same source. Written by `wrong_types.py` from the records of the surveys.",
             f"**{sentence(runs, newest)}** All {len(rows)} that any recorded run ever found are below. When their "
             "file was last measured: "+", ".join(f"{len(groups[s])} {s}" for s, _, _ in ended if groups[s])+".",
             "## What was measured",
             table([["Commit", "Sample", "Files with a verdict", "Files without", "Wrong types", "Earlier ones no longer produced", "Types without a verdict"],
                    *[[f"`{r['commit'][:8]}`", r["sample"], len(r["verified"]), len(r["other"]), len(r["wrong"]), sum(x["state"].startswith(ABSENT) for x in r["states"]), len(r["undecided"])]
                      for r in sorted(data["runs"], key=lambda r: (-ranked.index(r["commit"]), r["sample"]))]])]
    for key, title, text in ended:
        if groups[key]:
            detail = key == ABSENT
            parts += [f"## {title}", *([text] if text else []),
                      table([["Module", "Declaration", "Difference", "Sample", "Owner", "Last measured", *(["Now"] if detail else [])],
                             *[[r["module"], f"`{r['name']}`", r["difference"], ", ".join(r["samples"]), r["owner"],
                                f"`{r['last_measured'][:8]}`", *([r["state"][len(ABSENT)+2:-1]] if detail else [])] for r in groups[key]]])]
    parts.append("## The columns")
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
        full = {x["commit"]: x["time"] for x in data["runs"] if not args.commit or x["commit"].startswith(args.commit)}
        print(sentence(fill(data["runs"], data["kinds"]), order(full)[-1]))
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
        time = int(subprocess.check_output(["git", "-C", HERE, "log", "-1", "--format=%ct", commit], text=True))
        run = dict(commit=commit, time=time, sample=args.sample,
                   **record(args.directories, [(r["module"], r["name"]) for r in data["declarations"]]))
        if not run["verified"]:
            raise SystemExit("no file with a verdict")
        runs = [r for r in runs if (r["commit"], r["sample"]) != (commit, args.sample)]+[run]
    ranked = order({r["commit"]: r["time"] for r in runs})
    runs.sort(key=lambda r: (ranked.index(r["commit"]), r["sample"]))
    data = dict(declarations=summary(fill(runs, kinds), ranked), kinds=kinds, runs=runs)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1)+"\n")
    DATA.with_suffix(".md").write_text(render(data))
    print(sentence(fill(runs, kinds), ranked[-1] if args.action == "kinds" else commit))


if __name__ == "__main__":
    main()
