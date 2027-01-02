#!/usr/bin/env python3
"""Strict survey of every module of Init, Std, Lean and Mathlib, in resumable parts.

    full_survey.py plan   --mathlib DIR --out DIR --base REV --loeb-elab EXE [--sample N --seed S | --modules FILE.json]
    full_survey.py run    --out DIR --part K [--jobs N] [--memory GB]
    full_survey.py status --out DIR
    full_survey.py report --out DIR --file FILE.md

`plan` fixes the module list and all inputs. The order is a hash of the module name, so every part
is a uniform sample of the library and the first parts already estimate the whole. `run` measures one
part and keeps each finished file; the same command continues after a stop. It refuses changed inputs.
With --sample, the plan is a uniform draw from the modules that no tuning list names.
"""
import argparse
from collections import Counter
import fcntl
import hashlib
import json
import os
from statistics import median
import random
from pathlib import Path
import re
import shutil
import subprocess

from compare import DUMP, HERE, LEAN, absolute
from declarations import digest
from library import MIN_MB, RUNTIME_MB, atomic, run_all, runtime_bundle, task_lean
from library_wave import alarms, by_owner, matched
from measure import MODULES
from render_report import table

GROUPS = ("Init", "Std", "Lean", "Mathlib")
PART = 250


def inventory(src, lib, tops):
    for top in tops:
        for p in [src/f"{top}.lean", *(src/top).rglob("*.lean")]:
            rel = p.relative_to(src)
            if p.is_file() and (lib/rel.with_suffix(".olean")).is_file():
                yield ".".join(rel.with_suffix("").parts)


def order(modules):
    return sorted(set(modules), key=lambda m: (hashlib.sha256(m.encode()).digest(), m))


def draw(modules, count, seed):
    """Uniform over the modules outside the six target files and the 80 files of the frozen survey."""
    seen = set(MODULES) | set(json.loads((HERE/"library-sample.json").read_text())["modules"])
    return random.Random(seed).sample(sorted(set(modules)-seen), count)


def inputs(exe, mathlib):
    return dict(binary=digest(exe), lean=task_lean(), runtime=runtime_bundle(), search=os.environ.get("LEAN_PATH", ""),
                mathlib=subprocess.check_output(["git", "-C", mathlib, "rev-parse", "HEAD"], text=True).strip(),
                harness={n: digest(HERE/n) for n in ("DumpEnv.lean", "compare.py", "library.py", "roots.py",
                                                     "library_roots.py", "blockers.py")})


def unknown_mb(module):
    """No Init, Std or Lean file of the frozen sample needed more than 1.2 GB; Mathlib files need the runtime."""
    return RUNTIME_MB if module.startswith("Mathlib") else MIN_MB


def plan(args):
    if not re.fullmatch("[0-9a-f]{40}", args.base):
        raise SystemExit("--base needs the full revision")
    path = args.out/"plan.json"
    if path.exists():
        raise SystemExit(f"{path} exists; use another directory")
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    mods = order([*inventory(prefix/"src/lean", prefix/"lib/lean", GROUPS[:3]),
                  *inventory(args.mathlib, args.mathlib/".lake/build/lib/lean", GROUPS[3:])])
    seed = args.seed
    if args.sample:
        mods = draw(mods, args.sample, seed)
    if args.modules:
        fixed = json.loads(args.modules.read_text())
        if missing := set(fixed["modules"])-set(mods):
            raise SystemExit("not in the inventory: "+", ".join(sorted(missing)))
        mods, seed = fixed["modules"], fixed["seed"]
    args.out.mkdir(parents=True, exist_ok=True)
    atomic(path, dict(sample=args.sample, seed=seed, base=args.base, exe=str(args.loeb_elab), mathlib=str(args.mathlib), src=str(prefix/"src/lean"),
                      limit=args.limit, inputs=inputs(args.loeb_elab, args.mathlib),
                      parts=[mods[i:i+args.part_size] for i in range(0, len(mods), args.part_size)]))
    print(f"{len(mods)} modules in {-(-len(mods)//args.part_size)} parts:", dict(Counter(m.split('.')[0] for m in mods)))


def run(args):
    p = json.loads((args.out/"plan.json").read_text())
    if inputs(Path(p["exe"]), p["mathlib"]) != p["inputs"]:
        raise SystemExit("the driver, the harness or the references changed since the plan; plan again in another directory")
    if not 0 <= args.part < len(p["parts"]):
        raise SystemExit(f"parts are 0 to {len(p['parts'])-1}")
    mods, directory = p["parts"][args.part], args.out/f"part-{args.part:02}"
    directory.mkdir(exist_ok=True)
    lock = (directory/".lock").open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("this part is running already")
    for stale in directory.glob(".work-*"):
        shutil.rmtree(stale)
    sizes_path = directory/"sizes.json"
    if not sizes_path.exists():
        q = subprocess.run([*DUMP, "--counts", *mods], text=True, capture_output=True)
        if q.returncode:
            raise SystemExit("could not read the module inventory: "+q.stderr[-1000:])
        sizes = {r["module"]: r["count"] for r in map(json.loads, q.stdout.splitlines())}
        if set(sizes) != set(mods):
            raise SystemExit("incomplete module inventory")
        atomic(sizes_path, sizes)
    sizes = json.loads(sizes_path.read_text())
    tasks = [dict(module=m, exe=p["exe"], mathlib=p["mathlib"], limit=p["limit"], rss_mb=args.file_memory*1024, cache=None, built_count=sizes[m],
                  source=str(Path(p["mathlib"] if m.startswith("Mathlib") else p["src"]).joinpath(*m.split("."))
                             .with_suffix(".lean"))) for m in mods]
    costs = json.loads((HERE/"library-cost.json").read_text())
    results = run_all(tasks, directory, args.jobs, args.memory, costs, unknown_mb)
    killed = [r["module"] for r in results if r["status"] == "killed"]
    if killed:
        raise SystemExit("incomplete, killed from outside twice: "+", ".join(killed)+". Run the same command again.")
    print(f"part {args.part} is complete")


def interval(rows, rounds=4000):
    """95% bootstrap interval of the matched share, drawing whole files."""
    rng, pairs, shares = random.Random(0), [(matched(r), r["total"]) for r in rows], []
    for _ in range(rounds):
        got = rng.choices(pairs, k=len(pairs))
        shares.append(100*sum(a for a, _ in got)/max(1, sum(b for _, b in got)))
    shares.sort()
    return shares[int(.025*rounds)], shares[int(.975*rounds)-1]


def report(args):
    p = json.loads((args.out/"plan.json").read_text())
    rows = [json.loads((args.out/f"part-{i:02}"/f"{m}.json").read_text()) for i, mods in enumerate(p["parts"]) for m in mods]
    groups = [*((g, [r for r in rows if r["module"].split(".")[0] == g]) for g in GROUPS), ("All", rows)]

    def line(name, rs):
        n, k = sum(r["total"] for r in rs), sum(map(matched, rs))
        mid = median(matched(r)/r["total"] for r in rs if r["total"])
        return [name, len(rs), n, k, f"{100*k/n:.1f}%", f"{100*mid:.1f}%", sum(r["complete"] for r in rs),
                sum(len(alarms(r)) for r in rs)]
    low, high = interval(rows)
    causes = sorted(((x["blocked"], who, x) for who, xs in by_owner(rows, 10**6).items() for x in xs), key=lambda t: (-t[0], t[1], t[2]["cause"]))
    odd = [r for r in rows if r["status"] != "ok"]
    text = ["# Survey of a random sample", f"{len(rows)} modules drawn uniformly with seed {p['seed']} from all modules of Init, Std, Lean "
            "and Mathlib with source and .olean, without the six target files and the 80 files of the frozen survey. Strict comparison. "
            f"Base `{p['base']}`, limit {p['limit']} s per file.",
            table([["Group", "Files", "Declarations", "Matched", "Share", "Median per file", "Complete files", "Wrong types"],
                   *[line(g, rs) for g, rs in groups if rs]]),
            f"Drawing the files again gives a share between {low:.1f}% and {high:.1f}% in 95% of the draws.",
            "## Causes by blocked declarations",
            "Owners follow the text of the failure and are a first guess. A count holds only declarations attributed to that cause.",
            table([["Rank", "Blocked", "Owner", "Places", "Cause", "Examples"],
                   *[[i, n, who, x["places"], x["cause"], "<br>".join(x["examples"][:2])] for i, (n, who, x) in enumerate(causes[:30], 1)]]),
            "## Files without a verdict", table([["Module", "Outcome", "Diagnostic"],
                   *[[r["module"], r["status"], r["diagnostic"].replace("\n", " ")[:200]] for r in odd]]) if odd else "None."]
    args.file.write_text("\n\n".join(text)+"\n")
    print("\n".join(text[2:4]))


def status(args):
    p = json.loads((args.out/"plan.json").read_text())
    done, rows = 0, []
    for i, mods in enumerate(p["parts"]):
        found = [f for m in mods if (f := args.out/f"part-{i:02}"/f"{m}.json").exists()]
        done += len(found) == len(mods)
        rows += [json.loads(f.read_text()) for f in found]
    total = sum(map(len, p["parts"]))
    print(f"{p['base'][:7]}: {done} of {len(p['parts'])} parts, {len(rows)} of {total} modules")
    for name, rs in [*((g, [r for r in rows if r["module"].split(".")[0] == g]) for g in GROUPS), ("All", rows)]:
        if n := sum(r["total"] for r in rs):
            print(f"{name}: {sum(map(matched, rs)):,} of {n:,} ({100*sum(map(matched, rs))/n:.1f}%), "
                  f"{sum(r['complete'] for r in rs)} of {len(rs)} files complete, {sum(len(alarms(r)) for r in rs)} wrong types")
    print("not verified:", dict(Counter(r["status"] for r in rows if r["status"] != "ok")) or "none")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="action", required=True)
    a, b, c, d = (sub.add_parser(n) for n in ("plan", "run", "status", "report"))
    for x in (a, b, c, d):
        x.add_argument("--out", required=True, type=absolute)
    a.add_argument("--mathlib", required=True, type=absolute)
    a.add_argument("--loeb-elab", required=True, type=absolute)
    a.add_argument("--base", required=True)
    a.add_argument("--limit", type=int, default=900)
    a.add_argument("--part-size", type=int, default=PART)
    a.add_argument("--sample", type=int)
    a.add_argument("--seed", type=int)
    a.add_argument("--modules", type=Path, help="a recorded list, for example library-fresh-100.json")
    d.add_argument("--file", required=True, type=Path)
    b.add_argument("--part", required=True, type=int)
    b.add_argument("--jobs", type=int, default=8)
    b.add_argument("--memory", type=float, default=15, help="GB for all files that run at the same time")
    b.add_argument("--file-memory", type=float, default=8, help="GB; a driver above it is stopped and recorded as such")
    args = ap.parse_args()
    if args.action == "plan" and (args.sample is None) != (args.seed is None):
        ap.error("--sample and --seed belong together")
    dict(plan=plan, run=run, status=status, report=report)[args.action](args)


if __name__ == "__main__":
    main()
