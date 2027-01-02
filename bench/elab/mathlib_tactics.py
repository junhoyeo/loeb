#!/usr/bin/env python3
"""Judge real calls of Mathlib's tactics by the declarations that they are in.

usage: python3 bench/elab/mathlib_tactics.py --mathlib DIR sample OUT.json
       python3 bench/elab/mathlib_tactics.py --mathlib DIR run SAMPLE.json OUT.json --loeb-elab EXE [--jobs N]
       python3 bench/elab/mathlib_tactics.py --mathlib DIR report OUT.json > bench/elab/mathlib_tactics.md
"""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SEED = 270451
CALLS = 20
PER_FILE = 3
MAX_LINES = 700
TACTICS = ["simp_rw", "split_ifs", "convert", "aesop", "tauto", "congr!", "use", "norm_cast", "push_cast",
           "exact_mod_cast", "push", "contrapose!", "by_contra!", "fun_prop", "gcongr", "positivity",
           "ring", "abel", "linarith", "omega"]
CALL = {t: re.compile(r"(?:^[ \t]*(?:· *)*|\bby +|<;> *|; *|\( *|=> *|\| *)(" + re.escape(t) + r")(?![\w!?'.])", re.M) for t in TACTICS}
SKIP = re.compile(r'/-.*?-/|--[^\n]*|"(?:\\.|[^"\\])*"', re.S)
VERDICTS = ["equal", "another term", "refused", "earlier failure", "wrong"]


def mask(text):
    """Blank comments and strings, keeping every offset."""
    return SKIP.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)


def calls(text):
    plain = mask(text)
    return {t: [m.start(1) for m in CALL[t].finditer(plain)] for t in TACTICS}


def sample(mathlib):
    built = mathlib / ".lake/build/lib/lean"
    files = sorted(p.relative_to(mathlib) for p in (mathlib / "Mathlib").rglob("*.lean")
                   if "Tactic" not in p.parts and (built / p.relative_to(mathlib)).with_suffix(".olean").exists())
    rng = random.Random(SEED)
    rng.shuffle(files)
    need = {t: CALLS for t in TACTICS}
    rows = []
    for file in files:
        text = (mathlib / file).read_text()
        if text.count("\n") > MAX_LINES:
            continue
        for t, found in calls(text).items():
            for at in sorted(rng.sample(found, min(len(found), PER_FILE, need[t]))):
                rows.append({"tactic": t, "file": str(file), "line": text.count("\n", 0, at) + 1,
                             "byte": len(text[:at].encode())})
                need[t] -= 1
        if not any(need.values()):
            break
    return {"seed": SEED, "missing": {t: n for t, n in need.items() if n}, "calls": rows}


def judge(row, commands, results):
    """The verdict on the command around the call, and why it is not equal."""
    i = bisect_right([c["start"] for c in commands], row["byte"]) - 1
    if i < 0 or row["byte"] >= commands[i]["end"]:
        return "refused", "outside every command"
    cmd = commands[i]
    if cmd["status"] != "ok":
        why = cmd["status"].split("\n")[0]
        return ("earlier failure" if "depends on failed" in why else "refused"), why
    found = [(n, results[n]) for n in cmd["names"] if n in results]
    if not found:
        return "refused", "no declaration to compare"
    bad = [(n, r) for n, r in found if not r["result"].startswith("same term")]
    if not bad:
        return "equal", ""
    wrong = [n for n, r in bad if r["result"] == "different type"]
    if wrong:
        return "wrong", wrong[0]
    return "another term", bad[0][0]


def run_file(exe, mathlib, file, rows, out):
    log = out / (file.replace("/", ".") + ".jsonl")
    try:
        return judge_file(exe, mathlib, file, rows, log)
    finally:
        log.unlink(missing_ok=True)


def judge_file(exe, mathlib, file, rows, log):
    source = mathlib / file
    with open(log, "w") as f:
        try:
            code = subprocess.run([exe, source, "--mathlib", mathlib], stdout=f, stderr=subprocess.DEVNULL, timeout=900).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    if code not in (0, 1):
        return [dict(r, verdict="not measured", why=f"exit {code}") for r in rows]
    p = subprocess.run([sys.executable, HERE / "compare.py", source, "--mathlib", mathlib, "--strict", "--details", "--evidence", log],
                       text=True, capture_output=True)
    try:
        report = json.loads(p.stdout)
    except ValueError:
        return [dict(r, verdict="not measured", why="no comparison") for r in rows]
    commands = [json.loads(line) for line in log.read_text().splitlines()][1:]
    results = {d["name"]: d for d in report["declarations"]}
    done = []
    for r in rows:
        verdict, why = judge(r, commands, results)
        done.append(dict(r, verdict=verdict, why=why[:200]))
    return done


def run(args):
    data = json.loads(args.input.read_text())
    by_file = defaultdict(list)
    for r in data["calls"]:
        by_file[r["file"]].append(r)
    logs = args.output.parent / "mathlib_tactics"
    logs.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.jobs) as pool:
        jobs = [pool.submit(run_file, args.loeb_elab, args.mathlib, f, rows, logs) for f, rows in by_file.items()]
        data["calls"] = [r for j in jobs for r in j.result()]
    args.output.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def report(data):
    table = defaultdict(Counter)
    for r in data["calls"]:
        table[r["tactic"]][r["verdict"]] += 1
    print("# Calls of Mathlib's tactics\n")
    print(f"Files are shuffled with seed {data['seed']} and read until each tactic has {CALLS} calls, at most {PER_FILE} from one file. "
          f"Files with more than {MAX_LINES} lines are left out. A call has the verdict of the command it is in: *equal* when every "
          "declaration has Lean's term, *another term* when the kernel accepts another proof, *refused* when the command stops, "
          "*earlier failure* when it needs a declaration that failed before, and *wrong* when a type differs. "
          "A refusal can come from another part of the same proof.\n")
    print("| Tactic | Calls | Equal | Another term | Refused | Earlier failure | Wrong | Not measured |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for t in TACTICS:
        c = table[t]
        print(f"| `{t}` | {sum(c.values())} | " + " | ".join(str(c[v]) for v in [*VERDICTS, "not measured"]) + " |")
    print("\n## Refusals\n\n| Tactic | Place | Cause |\n|---|---|---|")
    for r in data["calls"]:
        if r["verdict"] in ("refused", "wrong", "not measured"):
            why = r["why"].replace("|", "\\|")
            print(f"| `{r['tactic']}` | {r['file'].removeprefix('Mathlib/')}:{r['line']} | {why} |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mathlib", type=Path, required=True)
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("sample").add_argument("output", type=Path)
    r = sub.add_parser("run")
    r.add_argument("input", type=Path)
    r.add_argument("output", type=Path)
    r.add_argument("--loeb-elab", required=True)
    r.add_argument("--jobs", type=int, default=2)
    sub.add_parser("report").add_argument("input", type=Path)
    args = ap.parse_args()
    if args.mode == "sample":
        args.output.write_text(json.dumps(sample(args.mathlib), indent=1, ensure_ascii=False) + "\n")
    elif args.mode == "run":
        run(args)
    else:
        report(json.loads(args.input.read_text()))


if __name__ == "__main__":
    main()
