#!/usr/bin/env python3
"""Compare two runs declaration by declaration; exit 1 if a strict match was lost.

    declarations.py capture --loeb-elab EXE --mathlib DIR --base REV --out RUN.json
    declarations.py diff OLD NEW

OLD and NEW are captures, or directories written by measure.py or library.py.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

from compare import CLASSES, HERE, LEAN, SAME_TERMS, absolute, report
from measure import MODULES


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unmatched(rows):
    return {r["name"]: [r["result"], r["reason"]] for r in rows if r["result"] not in SAME_TERMS}


def record(result, source):
    return dict(module=result["module"], source=digest(source), oracle=digest(HERE/"DumpEnv.lean"),
                total=result["total"], counts=result["counts"], error=result["driver_error"],
                unmatched=unmatched(result["declarations"]))


def check(row):
    """The names left out of `unmatched` are the matches, so the counts must agree."""
    seen = Counter(result for result, _ in row["unmatched"].values())
    expected = {k: v for k, v in row["counts"].items() if k not in SAME_TERMS and v}
    if dict(seen) != expected or sum(row["counts"].values()) != row["total"]:
        raise ValueError(f"{row['module']}: verdicts and counts disagree")
    return row


def load(path):
    if path.is_file():
        rows = json.loads(path.read_text())["modules"]
    else:
        rows = [json.loads(p.read_text()) for p in sorted(path.glob("*.json")) if p.name != "run.json"]
    if not rows:
        raise ValueError(f"{path}: no modules")
    out = {}
    for r in rows:
        if r["module"] in out:
            raise ValueError(f"{path}: {r['module']} recorded twice")
        out[r["module"]] = r
    return out


def compare_module(old, new):
    """Return losses, gains and other verdict changes; each entry is (name, before, after)."""
    for key in ("source", "oracle", "total"):
        if old[key] != new[key]:
            raise ValueError(f"{old['module']}: {key} differs between the runs")
    a, b = check(old)["unmatched"], check(new)["unmatched"]
    matched = ["same term", ""]
    lost = [(n, matched, b[n]) for n in sorted(b.keys()-a.keys())]
    gained = [(n, a[n], matched) for n in sorted(a.keys()-b.keys())]
    changed = [(n, a[n], b[n]) for n in sorted(a.keys() & b.keys()) if a[n][0] != b[n][0]]
    return lost, gained, changed


def describe(verdict):
    return verdict[0] + (": " + " ".join(verdict[1].split())[:160] if verdict[1] else "")


def diff(old, new, show_gains=False):
    if old.keys() != new.keys():
        raise ValueError("the runs cover different modules: " + ", ".join(sorted(old.keys() ^ new.keys())))
    totals = Counter()
    unmeasured = []
    for mod in old:
        if "unmatched" not in old[mod] or "unmatched" not in new[mod]:
            unmeasured.append(mod)
            continue
        lost, gained, changed = compare_module(old[mod], new[mod])
        totals.update(lost=len(lost), gained=len(gained))
        if lost or gained or changed:
            print(f"{mod}: {len(lost)} lost, {len(gained)} gained")
        for n, _, after in lost:
            print(f"  LOST {n} -> {describe(after)}")
        for n, before, after in changed:
            if after[0] == "different type":
                print(f"  WRONG TYPE {n} <- {describe(before)}")
        if show_gains:
            for n, before, _ in gained:
                print(f"  gained {n} <- {describe(before)}")
    for mod in unmeasured:
        print(f"{mod}: NOT COMPARED, a run did not finish ({old[mod].get('status')} / {new[mod].get('status')})")
    print(f"{totals['lost']} lost, {totals['gained']} gained, {len(unmeasured)} modules not compared")
    return int(bool(totals["lost"] or unmeasured))


def capture(args):
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    base = subprocess.check_output(["git", "-C", HERE, "rev-parse", "--verify", args.base+"^{commit}"],
                                   text=True).strip()
    rows = []
    for mod in MODULES:
        math = args.mathlib if mod.startswith("Mathlib.") else None
        file = (math or prefix/"src/lean").joinpath(*mod.split(".")).with_suffix(".lean")
        row = check(record(report(file, str(args.loeb_elab), math), file))
        rows.append(row)
        print(f"{mod}: {sum(row['counts'][k] for k in SAME_TERMS)}/{row['total']}", flush=True)
    data = dict(base=base, binary=digest(args.loeb_elab), modules=rows)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=1)+"\n")
    counts = {k: sum(r["counts"][k] for r in rows) for k in CLASSES}
    print(f"{sum(counts[k] for k in SAME_TERMS)}/{sum(counts.values())}", counts)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="action", required=True)
    c = sub.add_parser("capture", help="run the six files once, strict")
    c.add_argument("--loeb-elab", required=True, type=absolute)
    c.add_argument("--mathlib", required=True, type=absolute)
    c.add_argument("--base", required=True, help="revision the executable was built from")
    c.add_argument("--out", required=True, type=Path)
    d = sub.add_parser("diff")
    d.add_argument("old", type=Path)
    d.add_argument("new", type=Path)
    d.add_argument("--gains", action="store_true", help="also list the gained names")
    args = ap.parse_args()
    if args.action == "capture":
        return capture(args)
    return diff(load(args.old), load(args.new), args.gains)


if __name__ == "__main__":
    raise SystemExit(main())
