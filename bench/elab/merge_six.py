#!/usr/bin/env python3
"""Record all six paired comparisons for a newly integrated base revision."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from compare import HERE, LEAN, SAME_TERMS, CHECKED, absolute, lean, report
from measure import MODULES
from render_report import measure_tables, write_rankings


def compact(d):
    return dict(total=d["total"], matched=sum(d["counts"][k] for k in SAME_TERMS),
                counts=d["counts"], complete=d["all_same"], restored=len(d["restored_names"]),
                evidence=d["command_evidence_id"], error=d["driver_error"])


def history(revision, data, path):
    entries=json.loads(path.read_text()) if path.exists() else []
    row=dict(base=revision,modules={d["module"]:dict(strict=compact(d),recovery=compact(d["recovery"])) for d in data})
    if any(e["base"]==revision and e!=row for e in entries):
        raise ValueError("different results for an already recorded revision")
    if not any(e["base"]==revision for e in entries):
        entries.append(row)
    path.write_text(json.dumps(entries,ensure_ascii=False,indent=1)+"\n")
    return entries


def publish(revision, ds, entries):
    def total(key):
        return sum(sum((d if key=="strict" else d["recovery"])["counts"][k] for k in SAME_TERMS) for d in ds)
    n=sum(d["total"] for d in ds)
    restored=sum(len(d["recovery"]["restored_names"]) for d in ds)
    all_stable=all(s.get("matches_verified_stream") for d in ds for mode in ("loeb","recovery") for s in d["samples"][mode])
    intro=f"""# Six-module integration benchmark

**Strict: {total('strict'):,} / {n:,} ({100*total('strict')/n:.1f}%). With recovery: {total('recovery'):,} / {n:,} ({100*total('recovery')/n:.1f}%).**
The {restored:,} restored names earn no credit. These six files are tuning targets;
see the separate [80-file library survey](library.md) for broader strict coverage.

Integration base: `{revision}`; Blood 0.0.28 release, Apple Clang 21, Lean 4.35.0.
The only frontend argument changed between modes was `--trust-olean`.
Timed frontend evidence stable across the five runs per mode: {'yes' if all_stable else 'no'}.
The [complete strict repair-priority CSV](strict-priorities.csv) includes generated siblings and transitive dependencies.

## Integration history

| Base | Strict | With recovery |
| --- | ---: | ---: |
"""
    for e in entries:
        modules=e["modules"].values()
        intro+=f"| `{e['base'][:9]}` | {sum(x['strict']['matched'] for x in modules):,} | {sum(x['recovery']['matched'] for x in modules):,} |\n"
    path=HERE/"report.md"
    tail=path.read_text().split("## Reproduce",1)[1]
    path.write_text(intro+"\n"+"\n\n".join(measure_tables(ds))+"\n\n## Reproduce"+tail)
    write_rankings(HERE/"strict-priorities.csv",ds)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", required=True)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--loeb-elab", required=True, type=absolute)
    ap.add_argument("--measurements",type=Path,help="use six completed measure.py records and update the full profile")
    args=ap.parse_args()
    revision=subprocess.check_output(["git","rev-parse","--verify",args.base+"^{commit}"],text=True).strip()
    prefix=Path(subprocess.check_output([*LEAN,"--print-prefix"],text=True).strip())
    ds=[]
    for mod in MODULES:
        if args.measurements:
            d=json.loads((args.measurements/(mod+".json")).read_text())
            if d["module"]!=mod:
                raise ValueError("measurement module mismatch")
        else:
            math=args.mathlib if mod.startswith("Mathlib.") else None
            file=(math or prefix/"src/lean").joinpath(*mod.split(".")).with_suffix(".lean")
            ref=lean([file,mod])
            d=report(file,str(args.loeb_elab),math,reference=ref)
            d["recovery"]=report(file,str(args.loeb_elab),math,trust_olean=True,reference=ref)
        ds.append(d)
        print(mod,compact(d)["matched"],compact(d["recovery"])["matched"],flush=True)
    entries=history(revision,ds,HERE/"six-history.json")
    if args.measurements:
        publish(revision,ds,entries)


if __name__=="__main__":
    main()
