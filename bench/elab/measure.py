#!/usr/bin/env python3
"""Capture one serial, reproducible six-module benchmark. No artifacts in source trees."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import resource
import shutil
from statistics import median
import subprocess
import time

from compare import HERE, LEAN, SAME_TERMS, absolute, evidence_id, frontend, lines, report, split_stream

MODULES = ("Init.Prelude", "Init.Core", "Mathlib.Basic.Logic.Basic",
           "Mathlib.Logic.Function.Basic", "Mathlib.Data.List.Basic", "Mathlib.Logic.Relation")
FIELD = {"parse": "parse_ms", "elaborate": "elab_ms", "kernel": "kernel_ms"}
TIME = r"([0-9.]+)(ns|us|µs|μs|ms|s)"
FACTOR = {"s": 1000, "ms": 1, "us": .001, "µs": .001, "μs": .001, "ns": .000001}


def run(cmd):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.perf_counter()
    p = subprocess.run(cmd, capture_output=True, text=True)
    wall = time.perf_counter() - start
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime - before.ru_utime + after.ru_stime - before.ru_stime
    return p, {"cpu_ms": round(1000*cpu, 2), "wall_ms": round(1000*wall, 2), "exit": p.returncode}


def profile(data):
    phases = {k: float(v)*FACTOR[u] for k, v, u in
              re.findall(r"^\t([^\n]+?) " + TIME + "$", data, re.M)}
    tactics, extensions = Counter(), Counter()
    for phase, decl, v, u in re.findall(r"^(tactic execution|interpretation) of (\S+) took " + TIME + "$", data, re.M):
        if phase == "tactic execution":
            tactics[decl] += float(v)*FACTOR[u]
        elif any(x in decl for x in ("Ext", "Linter", "lint", "tacticAnalysis")):
            extensions[decl] += float(v)*FACTOR[u]
    return dict(phases_ms=phases, top_tactics_ms=tactics.most_common(10),
                top_extension_related_interpretation_ms=extensions.most_common(10))


def capture(root, mod, mathlib, exe, repeats):
    executable = shutil.which(exe)
    if executable:
        exe = str(Path(executable).resolve())
    file = root.joinpath(*mod.split(".")).with_suffix(".lean")
    math = mathlib if mod.startswith("Mathlib.") else None
    r = report(file, exe, math)
    del r["declarations"]
    r["load_before"] = os.getloadavg()
    lean = [*LEAN, "-R", str(root), str(file)]
    loeb = frontend(exe, file, math)
    present = shutil.which(exe) is not None
    samples = {"lean": [], "loeb": []}
    for i in range(repeats):
        for which in (("lean", "loeb") if i % 2 == 0 else ("loeb", "lean")):
            if which == "loeb" and not present:
                continue
            p, measurement = run(lean if which == "lean" else loeb)
            if which == "lean" and p.returncode:
                raise ValueError((p.stdout+p.stderr)[-1200:])
            if which == "loeb":
                try:
                    header, commands = split_stream(list(lines(p.stdout)), file)
                    measurement["matches_verified_stream"] = evidence_id(commands) == r["command_evidence_id"]
                    measurement["phase_ms"] = {phase: sum(x[key] for x in commands) if
                        commands and all(type(x.get(key)) in (float, int) and x[key] >= 0 for x in commands)
                        else None for phase, key in FIELD.items()}
                    measurement["phase_ms"]["import"] = header["import_ms"] if header else None
                except (KeyError, TypeError, ValueError):
                    measurement["phase_ms"] = None
            samples[which].append(measurement)
    r.update(samples=samples, load_after=os.getloadavg())
    r["median_ms"] = {k: {n: median(s[n] for s in seq) for n in ("cpu_ms", "wall_ms")}
                      for k, seq in samples.items() if seq}
    if samples["loeb"]:
        measured = [s.get("phase_ms") or {} for s in samples["loeb"]]
        r["median_loeb_phases_ms"] = {k: median(s[k] for s in measured) if all(
            s.get(k) is not None for s in measured) else None for k in ("import", *FIELD)}
    r["speed_comparable"] = r["all_same"] and len(samples["loeb"]) == repeats and all(
        not s["exit"] and s.get("matches_verified_stream") for s in samples["loeb"])
    p = subprocess.run([*lean[:-1], "--profile", "-Dprofiler=true", "-Dprofiler.threshold=0", lean[-1]],
                       capture_output=True, text=True, check=True)
    r["profile"] = profile(p.stderr + "\n" + p.stdout)
    if math:
        p = subprocess.run([*LEAN, "--run", str(HERE/"ProfileUses.lean"), str(file), mod],
                           capture_output=True, text=True, check=True)
        r["uses"] = json.loads(p.stdout)
        if r["uses"]["constants"] != r["total"]:
            raise ValueError(f"{mod}: profile and oracle denominators differ")
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--loeb-elab", default=os.environ.get("LOEB_ELAB", "loeb-elab"))
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--out", type=Path, required=True, help="directory for one JSON per module")
    ap.add_argument("modules", nargs="*")
    args = ap.parse_args()
    if args.runs < 5:
        ap.error("at least five runs required")
    prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
    args.out.mkdir(exist_ok=True, parents=True)
    for mod in args.modules or MODULES:
        if mod not in MODULES:
            ap.error("unknown target: " + mod)
        root = args.mathlib if mod.startswith("Mathlib.") else prefix/"src"/"lean"
        r = capture(root, mod, args.mathlib, args.loeb_elab, args.runs)
        (args.out/(mod+".json")).write_text(json.dumps(r, indent=2, ensure_ascii=False)+"\n")
        counts = ", ".join(f"{k}: {r['counts'][k]}" for k in SAME_TERMS)
        print(f"{mod} ({r['total']} constants): {counts}", flush=True)


if __name__ == "__main__":
    main()
