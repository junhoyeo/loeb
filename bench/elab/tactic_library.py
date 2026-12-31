"""Freeze and replay a frequency-weighted sample of registered tactic invocations.

Run from the repository root with LEAN_PATH including Mathlib and its dependencies.
The census can be resumed. No event is replaced if its replay fails.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess

from tactic_replay import compare, read_lines

BENCH = Path("bench/elab")
LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
SEED = 270031


def dump(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    tmp.replace(path)


def command(cmd, env, out, log, timeout=240):
    with out.open("w") as stdout, log.open("w") as stderr:
        try:
            return subprocess.run(["nice", *map(str, cmd)], env=env, stdout=stdout,
                                  stderr=stderr, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return 124


def draw(rows, size):
    # Allocate one observation per syntax kind, then give each remaining seat
    # to the most underrepresented kind (population / next seat).
    from fractions import Fraction
    groups = defaultdict(list)
    for r in rows: groups[r["tactic"]].append(r)
    if not len(groups) <= size <= len(rows):
        raise ValueError(f"{len(groups)} kinds and {len(rows)} calls cannot cover {size} seats")
    quota = dict.fromkeys(groups, 1)
    for _ in range(size-len(quota)):
        kind = min((k for k in quota if quota[k] < len(groups[k])),
                   key=lambda k: (-Fraction(len(groups[k]), quota[k]+1), k))
        quota[kind] += 1
    def score(r):
        return hashlib.sha256(f"{SEED}:{r['module']}:{r['id']}".encode()).digest()
    chosen = [r for k, calls in groups.items() for r in sorted(calls, key=score)[:quota[k]]]
    return sorted(chosen, key=lambda r: (r["module"],r["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mathlib", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--census-only", action="store_true")
    parser.add_argument("--manifest", type=Path, help="replay a previously frozen manifest")
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--only-kind", action="append", help="rerun only selected syntax kinds from an existing draw")
    parser.add_argument("--keep-packets", action="store_true", help="retain sampled entry states for local debugging")
    opts = parser.parse_args()
    dest = opts.out.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    env = {**os.environ, "LEAN_PATH": ":".join([str(dest), os.environ["LEAN_PATH"], str(prefix/"lib/lean")])}
    (dest/"DumpEnv.lean").write_text((BENCH/"DumpEnv.lean").read_text().split("unsafe def main (")[0])
    (dest/"Capture.lean").write_text((BENCH/"tactic_capture.lean").read_text())
    (dest/"Run.lean").write_text("import Capture\n")
    for mod in ("DumpEnv","Capture"):
        subprocess.run(["nice", *LEAN, "-o", mod+".olean", mod+".lean"], cwd=dest, env=env, check=True)
    source_modules = json.loads((BENCH/"library-sample.json").read_text())["modules"]
    def file(mod):
        root = opts.mathlib if mod.startswith("Mathlib.") else prefix/"src/lean"
        return root.joinpath(*mod.split(".")).with_suffix(".lean")
    def capture(mod, arg, out):
        folder = dest/mod
        mode = folder/"mathlib-options"
        child_env = {**env, "LOEB_CAPTURE_MATHLIB_OPTIONS": "1" if mode.exists() else "0"}
        cmd = [*LEAN, "--run", dest/"Run.lean", file(mod), mod, folder, arg]
        rc = command(cmd, child_env, folder/out, folder/(out+".log"))
        if rc and arg == "census" and mod.startswith("Mathlib.") and not mode.exists():
            rc = command(cmd, {**env, "LOEB_CAPTURE_MATHLIB_OPTIONS":"1"}, folder/out, folder/(out+".log"))
            if not rc: mode.touch()
        return rc
    if not opts.manifest:
        corpus, failures = [], {}
        for mod in source_modules:
            folder = dest/mod
            folder.mkdir(exist_ok=True)
            # Completed census files alone are resumable; never reuse partial stdout.
            census = folder/"census.json"
            if not census.exists():
                rc = capture(mod, "census", "events.jsonl")
                if rc:
                    failures[mod] = (folder/"events.jsonl.log").read_text()[-1000:] or f"exit {rc}"
                    print("census failed:", mod, rc, flush=True)
                    continue
                dump(census, read_lines(folder/"events.jsonl"))
            corpus.extend(dict(module=mod, mathlib_options=(folder/"mathlib-options").exists(), **r) for r in json.loads(census.read_text()))
        chosen = draw(corpus, 600)
        hist = Counter(r["tactic"] for r in corpus)
        dump(dest/"manifest.json",dict(seed=SEED, eligible=len(corpus), files=len(source_modules),
             failures=failures, frequencies=dict(hist.most_common()), calls=chosen))
    else:
        frozen = json.loads(opts.manifest.read_text())
        chosen = frozen["calls"]
        if frozen["seed"] != SEED or len(chosen) != 600:
            raise ValueError("unexpected event manifest")
        dump(dest/"manifest.json",frozen)
    if opts.census_only: return
    exe = (opts.replay or dest/"replay").resolve()
    if not opts.replay:
        subprocess.run(["nice","blood","build","loeb.elab.tactic_replay_cli.main","--release","-o",exe], check=True)
    if len({(c["module"],c["id"]) for c in chosen}) != 600:
        raise ValueError("duplicate frozen event")
    selected = chosen
    existing = {}
    if opts.only_kind:
        if not opts.manifest: raise ValueError("--only-kind requires a frozen manifest")
        if (dest/"results.json").exists():
            existing = {(r["module"],r["id"]):r for r in json.loads((dest/"results.json").read_text())}
        selected = [r for r in chosen if r["tactic"] in opts.only_kind]
        if not selected: raise ValueError("no such tactic in frozen draw")
    groups = defaultdict(list)
    for r in selected: groups[r["module"]].append(r)
    all_results = []
    for mod, events in groups.items():
        folder = dest/mod
        folder.mkdir(exist_ok=True)
        if events[0].get("mathlib_options"): (folder/"mathlib-options").touch()
        ids = folder/"ids"
        ids.write_text("".join(f"{r['id']}\n" for r in events))
        observed = {}
        try:
            rc = capture(mod, ids, "oracle.jsonl")
            if rc: raise ValueError(f"Lean capture exit {rc}: " + (folder/"oracle.jsonl.log").read_text()[-500:])
            refs = read_lines(folder/"oracle.jsonl")
            if [(r["id"],r["tactic"],r["start"],r["end"]) for r in refs] != [
                    (r["id"],r["tactic"],r["start"],r["end"]) for r in events]:
                raise ValueError("event identity changed between census and capture")
            plan = folder/"plan"
            plan.write_text("".join(f"{r['id']} {r['env']} {r['db']}\n" for r in refs))
            rc = command([exe,mod,folder,plan],env,folder/"blood.jsonl",folder/"blood.log")
            refs = {r["id"]:r for r in refs}
            for line in (folder/"blood.jsonl").read_text().splitlines():
                row = json.loads(line)
                i = row["id"]
                if i in observed or i not in refs: raise ValueError("unexpected replay event")
                observed[i] = compare(refs[i],row["result"])
            reason = f"replay exit {rc}" if rc else "missing replay event"
        except (ValueError,OSError) as err:
            reason = str(err)
        for r in events:
            verdict, why = observed.get(r["id"], ("unavailable",reason))
            all_results.append(dict(module=mod,id=r["id"],tactic=r["tactic"],result=verdict,reason=why))
        for stem in ("env","simp","call"):
            for p in folder.glob(stem+"*.bin"):
                if not opts.keep_packets and p.stem[len(stem):].isdigit(): p.unlink()
        existing.update({(r["module"],r["id"]):r for r in all_results[-len(events):]})
        ordered = [existing[k] for c in chosen if (k := (c["module"],c["id"])) in existing]
        dump(dest/"results.json",ordered)
        print(mod, len(events), Counter(r["result"] for r in all_results[-len(events):]), flush=True)


if __name__ == "__main__":
    main()
