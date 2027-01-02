#!/usr/bin/env python3
"""Compare two library surveys by declaration and list the largest open causes per owner.

    library_wave.py OLD NEW [--state FILE]

Exit 1 for a lost declaration, a new kernel type alarm or a file that was not measured.
With --state, only owners whose list differs from the recorded one are printed, and the file is updated.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from compare import SAME_TERMS
from declarations import compare_module, describe, load
from library_report import file_distribution, root_cause, type_rows
from type_audit import ALARM

# First match wins. These follow the present division of work, not the wording of the published report.
RULES = [
    ("runtime", r"tactic extern|Parser\.Tactic\.(omega|grind|lia|cutsat)\b|file runtime"),
    ("mathlib-tactics", r"registered term elaborator|simproc:|to_fun|Mathlib\.Tactic\.|Batteries\.Tactic\.|Aesop|"
                        r"Mathlib\.Meta|residual goals"),
    ("mathlib-tactics", r"compiled result has wrong type"),
    ("commands", r"set_option "),
    ("tactics", r"decide configuration"),
    ("meta", r"failed to synthesize instance|stuck (instance|coercion)|no coercion"),
    ("inductive", r"universe metavariable generalization"),
    ("do", r"Parser\.Term\.do"),
]
OWNERS = {"olean": "mathlib-tactics", "instances": "meta", "conv": "tactics", "simps": "commands", "to_additive": "commands"}


def owner(status):
    for name, pattern in RULES:
        if re.search(pattern, status):
            return name
    first = root_cause(status)[0]
    return OWNERS.get(first, first)


def cause(status):
    """Drop byte offsets and the names of instance arguments, so that one cause has one key."""
    text = re.sub(r"^error: \d+: ", "error: ", status)
    return re.sub(r"(failed to synthesize instance): .*", r"\1", text)[:140]


def matched(row):
    return sum(row["counts"][k] for k in SAME_TERMS)


def alarms(row):
    return {x["name"]: x["kernel"] for x in type_rows(row) if x["category"] == ALARM}


def compare(old, new):
    lost, wrong, unmeasured = [], [], []
    for mod in new:
        if "unmatched" not in old.get(mod, {}) or "unmatched" not in new[mod]:
            unmeasured.append(mod)
            continue
        lost += [(mod, n, describe(after)) for n, _, after in compare_module(old[mod], new[mod])[0]]
        before = alarms(old[mod])
        wrong += [(mod, n, k) for n, k in alarms(new[mod]).items() if n not in before]
    return lost, wrong, unmeasured


def by_owner(rows, count=3):
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for e in r.get("roots", {}).get("events", []):
            groups[owner(e["status"])][cause(e["status"])].append((e["blocked"], r["module"], e["line"], e["name"]))
    out = {}
    for who, causes in groups.items():
        ranked = sorted(causes.items(), key=lambda item: (-sum(e[0] for e in item[1]), item[0]))[:count]
        out[who] = [dict(cause=c, blocked=sum(e[0] for e in es), places=len(es),
                         examples=[f"{m}:{line} {name} ({n})" for n, m, line, name in
                                   sorted(es, key=lambda e: (-e[0], e[1], e[2]))[:3]]) for c, es in ranked if any(e[0] for e in es)]
    return {k: v for k, v in out.items() if v}


def near(rows, limit=3):
    for r in sorted(rows, key=lambda r: (r["total"]-matched(r), r["module"])):
        if 0 < r["total"]-matched(r) <= limit:
            yield r


def missing_owner(row, name, verdict):
    for e in row["roots"]["events"]:
        if e["name"] == name or verdict[1] and verdict[1] in e["status"]:
            return owner(e["status"])
    return owner(verdict[1]) if verdict[1] else "?"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old", type=Path)
    ap.add_argument("new", type=Path)
    ap.add_argument("--state", type=Path)
    args = ap.parse_args()
    old, new = load(args.old), load(args.new)
    rows = list(new.values())
    for label, rs in (("old", list(old.values())), ("new", rows)):
        mid, _, _, _, rest, rest_total = file_distribution(rs)
        print(f"{label}: {sum(map(matched, rs))}/{sum(r['total'] for r in rs)}, median {100*mid:.1f}%, "
              f"without the largest {rest}/{rest_total}, complete {sum(r['complete'] for r in rs)}, "
              f"alarms {sum(len(alarms(r)) for r in rs)}")
    lost, wrong, unmeasured = compare(old, new)
    for mod, n, why in lost:
        print(f"LOST {mod} {n} -> {why}")
    for mod, n, why in wrong:
        print(f"NEW WRONG TYPE {mod} {n}: {why}")
    for mod in unmeasured:
        print(f"NOT COMPARED {mod}: {new[mod]['status']}")
    print(f"{len(lost)} lost, {len(wrong)} new wrong types, {len(unmeasured)} not compared\n")
    for mod in new:
        if mod in old and matched(old[mod]) != matched(new[mod]):
            print(f"{matched(new[mod])-matched(old[mod]):+d} {mod} {matched(new[mod])}/{new[mod]['total']}")
    print("\nOne step from complete:")
    for r in near(rows):
        print(f"{r['module']} {matched(r)}/{r['total']}")
        for n, v in r["unmatched"].items():
            print(f"    [{missing_owner(r, n, v)}] {n}: {describe(v)}")
    lists = by_owner(rows)
    before = json.loads(args.state.read_text()) if args.state and args.state.exists() else {}
    key = lambda xs: [(x["cause"], x["blocked"]) for x in xs]
    for who in sorted(lists.keys() | before.keys()):
        if key(lists.get(who, [])) != key(before.get(who, [])):
            print(f"\nOWNER {who}")
            for x in lists.get(who, []):
                print(f"  {x['blocked']} in {x['places']}: {x['cause']}\n      " + "\n      ".join(x["examples"]))
    if args.state:
        args.state.write_text(json.dumps(lists, ensure_ascii=False, indent=1)+"\n")
    return int(bool(lost or wrong or unmeasured))


if __name__ == "__main__":
    raise SystemExit(main())
