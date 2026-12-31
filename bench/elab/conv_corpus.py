#!/usr/bin/env python3
"""Compare real uses of `conv` in Lean and Mathlib with Lean's terms.

    conv_corpus.py build --mathlib DIR --out DIR   sample uses, isolate them, cache Lean's terms
    conv_corpus.py run --out DIR --loeb-elab EXE   compare the driver with the cached terms
    conv_corpus.py reject --loeb-elab EXE          check the wrong uses of conv_reject.lean

The uses are sampled with a fixed seed. ConvGoals.lean elaborates the declaration around each
use again and saves the goal in front of it. The test file of a use proves that goal with the
original tactic text in its original scope, so other tactics of the proof do not matter. Uses
that Lean rejects in isolation are replaced by the next ones of the sample, with the reason in
uses.json. LEAN_PATH must have the packages of Mathlib. A file QUIET given with --quiet stops
new work while it exists.
"""
import argparse, json, os, random, re, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import compare

HERE = Path(__file__).resolve().parent
SEED, COUNT, SAMPLE = 20270101, 300, 350
USE = re.compile(rb"^(?!\s*--)[^\n`]*?\b(conv(?:_lhs|_rhs)?)\b(?: at [^\n]+?)?(?: in [^\n]*?)? *=>", re.M)
QUIET = None


def wait():
    while QUIET and QUIET.exists():
        time.sleep(2)


def sources(mathlib):
    lean = Path(compare.lean_lib()).parents[1] / "src" / "lean"
    for root, tops in ((lean, ("Init", "Std", "Lean")), (mathlib, ("Mathlib",))):
        for top in tops:
            for p in sorted((root / top).rglob("*.lean")):
                yield root, p


def sample(mathlib):
    uses = [(str(root), str(p.relative_to(root)), m.start(1))
            for root, p in sources(mathlib) for m in USE.finditer(p.read_bytes())]
    random.Random(SEED).shuffle(uses)
    return uses


def isolate(out, root, rel, offsets):
    mod = rel[:-5].replace("/", ".")
    goals = "CG_" + mod.replace(".", "_")
    cache = out / "goals" / (goals + ".json")
    if cache.exists():
        old = json.loads(cache.read_text())
        if set(offsets) <= set(old["offsets"]):
            return old
    wait()
    p = subprocess.run([*compare.LEAN, "--run", str(HERE / "ConvGoals.lean"), str(out / "goals"), rel, mod, goals, *map(str, offsets)],
                       cwd=root, text=True, capture_output=True, timeout=600)
    data = {"uses": [], "lost": [[o, "extraction failed: " + (p.stderr or p.stdout)[-300:]] for o in offsets]}
    for line in p.stdout.splitlines():
        if line.startswith('{"lost"') or line.startswith('{"uses"'):
            data = json.loads(line)
    data.update(offsets=offsets, module=mod, goals=goals)
    cache.write_text(json.dumps(data))
    return data


def live_scope(text):
    """The scope commands without the sections that are already closed."""
    out, opened = [], []
    for part in re.split(r"\n(?=\S)", text.strip("\n")):
        part = re.sub(r"^(@\[expose\] )?(public )?(meta )?((noncomputable )?section)", r"\4", part)
        if re.match(r"((noncomputable )?section|namespace)\b", part):
            opened.append(len(out))
        if re.match(r"end\b", part) and opened:
            # `end A.B` closes one command or two.
            name = part[3:].strip()
            closed = ""
            while opened:
                at = opened.pop()
                words = out[at].split()
                closed = ".".join(x for x in (words[-1] if words[0] == "namespace" or len(words) > 1 and words[-1] != "section" else "", closed) if x)
                del out[at:]
                if closed == name:
                    break
            continue
        out.append(part)
    return "".join(p + "\n" for p in out)


def test_source(mod, goals, use):
    pad = " " * use["column"]
    levels = ".{" + ", ".join(use["levels"]) + "}" if use["levels"] else ""
    options = "set_option autoImplicit false\nset_option maxSynthPendingDepth 3\n" if mod.startswith("Mathlib") else ""
    scope = live_scope(use["scope"])
    intro = f"{pad}intro {' '.join(use['intro'])}\n" if use["intro"] else ""
    return (f"import {mod}\nimport {goals}\n{options}{scope}theorem conv_use{levels} : _root_.{use['stmt']}{levels} := by\n"
            f"{intro}{pad}{use['text']}\n{pad}all_goals exact _root_.ConvGoals.any _\n")


def reference(path):
    cache = path.with_suffix(".ref")
    if cache.exists():
        return cache.read_text()
    wait()
    try:
        text = "".join(compare.json_key(r) + "\n" for r in compare.lean([path, path.stem]))
    except ValueError as exc:
        text = "rejected: " + str(exc)[:600]
    cache.write_text(text)
    return text


def build(args):
    (args.out / "goals").mkdir(parents=True, exist_ok=True)
    (args.out / "uses").mkdir(exist_ok=True)
    os.environ["LEAN_PATH"] = f"{args.out / 'goals'}:{os.environ['LEAN_PATH']}"
    uses = sample(args.mathlib)
    chosen = uses[:SAMPLE]
    files = {}
    for root, rel, at in chosen:
        files.setdefault((root, rel), []).append(at)
    with ThreadPoolExecutor(args.jobs) as pool:
        done = dict(zip(files, pool.map(lambda k: isolate(args.out, *k, files[k]), files)))
        rows = []
        for i, (root, rel, at) in enumerate(chosen):
            data = done[root, rel]
            use = next((u for u in data["uses"] if u["offset"] == at), None)
            row = {"id": f"u{i:03}", "module": data["module"], "offset": at}
            if use is None:
                row["lost"] = next((why for o, why in data["lost"] if o == at), "not found")
            else:
                path = args.out / "uses" / (row["id"] + ".lean")
                text = test_source(data["module"], data["goals"], use)
                if not path.exists() or path.read_text() != text:
                    path.write_text(text)
                    path.with_suffix(".ref").unlink(missing_ok=True)
            rows.append(row)
        have = [r for r in rows if "lost" not in r]
        for r, text in zip(have, pool.map(lambda r: reference(args.out / "uses" / (r["id"] + ".lean")), have)):
            if text.startswith("rejected"):
                r["lost"] = text
    good = [r for r in rows if "lost" not in r][:COUNT]
    last = rows.index(good[-1]) if good else 0
    data = {"seed": SEED, "found": len(uses), "considered": last + 1, "uses": good, "replaced": [r for r in rows[:last + 1] if "lost" in r]}
    (args.out / "uses.json").write_text(json.dumps(data, indent=1))
    print(f"{len(uses)} uses found; {len(good)} isolated out of the first {last + 1} of the sample")


def check(args, row):
    path = args.out / "uses" / (row["id"] + ".lean")
    ref = [json.loads(line) for line in path.with_suffix(".ref").read_text().splitlines()]
    wait()
    begin = time.monotonic()
    try:
        p = subprocess.run([args.loeb_elab, path, "--search", path.parent, "--search", compare.lean_lib(), "--search", HERE.parents[1] / "runtime" / "compiled"],
                           text=True, capture_output=True, timeout=args.limit)
        evidence = path.with_suffix(".cand")
        evidence.write_text(p.stdout)
        took = round(time.monotonic() - begin, 2)
        r = compare.report(path, None, None, evidence, False, reference=ref)
    except subprocess.TimeoutExpired:
        return {**row, "result": "error", "reason": "timeout", "s": args.limit}
    mine = [d for d in r["declarations"] if d["name"].endswith("conv_use")]
    d = mine[0] if mine else {"result": "error", "reason": "no declaration"}
    reason = d["reason"]
    if d["result"] == "not reached":
        reason = "; ".join(x for x, _ in r["unsupported_commands"]) or r["driver_error"] or p.stderr[-200:]
    return {**row, "result": d["result"], "reason": reason, "s": took}


def run(args):
    os.environ["LEAN_PATH"] = f"{args.out / 'goals'}:{os.environ['LEAN_PATH']}"
    rows = json.loads((args.out / "uses.json").read_text())["uses"]
    if args.only:
        rows = [r for r in rows if r["id"] in args.only.split(",")]
    if args.failed:
        bad = {r["id"] for r in json.loads(args.results.read_text()) if r["result"] not in compare.SAME_TERMS}
        rows = [r for r in rows if r["id"] in bad]
    with ThreadPoolExecutor(args.jobs) as pool:
        out = list(pool.map(lambda r: check(args, r), rows))
    if not args.only and not args.failed:
        args.results.write_text(json.dumps(out, indent=1))
    same = sum(r["result"] in compare.SAME_TERMS for r in out)
    for r in out:
        if args.list and r["result"] not in compare.SAME_TERMS:
            print(r["id"], r["module"], r["offset"], r["result"], "|", r["reason"][:160])
    for (result, reason), n in Counter((r["result"], re.sub(r"^error: \d+: ", "", r["reason"])[:110]) for r in out if r["result"] not in compare.SAME_TERMS).most_common():
        print(f"{n:4} {result}: {reason}")
    print(f"{same} of {len(out)} uses equal; {dict(Counter(r['result'] for r in out))}")


def reject(args):
    path = HERE / "conv_reject.lean"
    text = path.read_text()
    starts = [(text.count("\n", 0, m.start()) + 1, m.group(1)) for m in re.finditer(r"^theorem (\w+)", text, re.M)]
    p = subprocess.run([*compare.LEAN, "--json", path], text=True, capture_output=True, timeout=600)
    refused = set()
    for m in map(json.loads, p.stdout.splitlines()):
        if m["severity"] == "error":
            refused.add([n for line, n in starts if line <= m["pos"]["line"]][-1])
    p = subprocess.run([args.loeb_elab, path, "--search", compare.lean_lib()], text=True, capture_output=True, timeout=600)
    rows = {r["name"]: r for r in map(json.loads, p.stdout.splitlines()) if "name" in r}
    out = {}
    for _, name in starts:
        why = rows[name]["status"] if name in rows else "missing"
        out[name] = "accepted" if why == "ok" else "rejected" if why.startswith("error: ") and "kernel" not in why else "unsupported"
        if name not in refused or out[name] != "rejected":
            print(name, "| Lean:", "rejects" if name in refused else "ACCEPTS", "| Loeb:", out[name], "|", why[:200])
    print(f"{len(starts)} wrong uses; Lean rejects {len(refused)}; Loeb: {dict(Counter(out.values()))}")
    return any(v == "accepted" for v in out.values()) or len(refused) != len(starts)


def main():
    global QUIET
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("build", "run", "reject"))
    ap.add_argument("--out", type=compare.absolute)
    ap.add_argument("--mathlib", type=compare.absolute)
    ap.add_argument("--loeb-elab", type=compare.absolute)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--quiet", type=Path)
    ap.add_argument("--limit", type=float, default=60, help="seconds for one use")
    ap.add_argument("--only")
    ap.add_argument("--failed", action="store_true", help="only the uses that were not equal in --results")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--results", type=compare.absolute)
    args = ap.parse_args()
    QUIET = args.quiet
    if args.command == "reject":
        return reject(args)
    if not args.out:
        ap.error("--out is required")
    args.results = args.results or args.out / "results.json"
    build(args) if args.command == "build" else run(args)


if __name__ == "__main__":
    sys.exit(main())
