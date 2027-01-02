#!/usr/bin/env python3
"""Time, instructions and memory of `loeb-elab` and `loeb check` against `lean` on the same files.

    python3 bench/elab/speed.py --loeb .build/loeb --loeb-elab .build/loeb-elab \\
        --mathlib MATHLIB --out .build/speed.json

The groups of speed.json are never mixed:
  complete  files that Loeb finishes with the verdict of Lean, without compiled tactics
  tactics   files that run Lean's compiled tactics, and small ones that only seem to need them
  partial   files that Loeb finishes in part, compared per command that both finish

A ratio exists only for a file with equal verdicts. The programs alternate, after one run of each
that is not counted and fills the file cache.

Both programs spend most of the time of a small file on its imports. `loeb_header` and `lean_header`
run a file with only the header, so that `own` compares what is left: the commands of the file.
"""
import argparse
from bisect import bisect_right
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import resource
from statistics import median
import subprocess
import tempfile
import time

from compare import HERE, MATHLIB_OPTIONS, absolute, frontend, report

TOOLCHAIN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
# The linters that `lake build` switches on for Mathlib, from its lakefile.
MATHLIB_LINTERS = [f"-Dweak.linter.{x}=true" for x in
                   ("mathlibStandardSet", "style.header", "checkInitImports", "allScriptsDocumented")]
# What options can switch off. `compiler.postponeCompile` acts only on files with `module`; no
# option stops the compiler for other files. Lean keeps its threads: they are not work.
REDUCED = ["-Dlinter.all=false", "-Dcompiler.postponeCompile=true"]
MEASURES = ("wall_s", "cpu_s", "instructions", "footprint", "resident")
NOT_IN_LOEB = ("compilation", "linting", "module linting")
UNITS = {"s": 1000, "ms": 1, "us": .001, "µs": .001, "μs": .001, "ns": 1e-6}
TOOK = re.compile(r"^(.*?) took ([0-9.]+)(ns|us|µs|μs|ms|s)$", re.M)
ERROR_AT = re.compile(r":(\d+):(\d+): ")


def environment(mathlib):
    """LEAN_PATH as given, or the packages that `lake` or a checkout beside Mathlib has built."""
    packages = [mathlib, *sorted((mathlib / ".lake/packages").glob("*")), *sorted(mathlib.parent.glob("*"))]
    built = dict.fromkeys(p / ".lake/build/lib/lean" for p in packages if (p / ".lake/build/lib/lean").is_dir())
    return {**os.environ, "LEAN_PATH": os.environ.get("LEAN_PATH") or ":".join(map(str, built))}


def measure(command, env):
    """`footprint` is the memory of the process itself, compressed and swapped pages included.
    `resident` also counts the pages of mapped files that are in memory, but no swapped page, so it
    changes with the other load of the machine. Both programs map the .olean files."""
    before, start = resource.getrusage(resource.RUSAGE_CHILDREN), time.perf_counter()
    p = subprocess.run(["/usr/bin/time", "-l", *command], capture_output=True, text=True,
                       env={**env, "LC_ALL": "C"}, cwd=HERE.parent.parent)
    wall, after = time.perf_counter() - start, resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    text, _, usage = p.stderr.rpartition(" real ")
    def count(label):
        found = re.search(r"(\d+)\s+" + label, usage)
        return int(found[1]) if found else None
    if not usage:
        raise ValueError("no resource usage: " + p.stderr[-500:])
    return p.stdout + text, {
        "exit": p.returncode, "wall_s": round(wall, 4), "cpu_s": round(cpu, 4),
        "instructions": count("instructions retired"), "footprint": count("peak memory footprint"),
        "resident": count("maximum resident set size"),
    }


def verdict(code, output):
    """Accepted, or rejected at a position. Loeb's exit code 3 means that it cannot tell."""
    if code == 0:
        return ["accepted"]
    if code != 1:
        return ["unfinished"]
    found = ERROR_AT.search(output)
    return ["rejected", int(found[1])] if found else ["rejected"]


def alternate(programs, env, repeats):
    samples, outputs = defaultdict(list), {}
    order = list(programs)
    for name in order:
        measure(programs[name], env)
    for i in range(repeats):
        for name in order[i % len(order):] + order[:i % len(order)]:
            output, usage = measure(programs[name], env)
            outputs.setdefault(name, output)
            if samples[name] and samples[name][0]["exit"] != usage["exit"]:
                raise ValueError(f"{name}: the exit code changes between runs")
            samples[name].append(usage)
    return samples, outputs


def medians(samples):
    return {name: {k: median(s[k] for s in runs) for k in MEASURES}
            for name, runs in samples.items()}


def header(command, source, env):
    """The source up to its first command."""
    p = subprocess.run(command, capture_output=True, text=True, env=env, cwd=HERE.parent.parent)
    for line in p.stdout.splitlines():
        row = json.loads(line)
        if "status" in row:
            return source[:row["start"]]
    raise ValueError("no command: " + p.stderr[-300:])


def own_ratio(m, lean, measure):
    """Loeb against Lean without the imports; None when Lean's share is within the noise."""
    ours, theirs = m["loeb_elab"][measure] - m["loeb_header"][measure], m[lean][measure] - m["lean_header"][measure]
    return round(ours / theirs, 3) if theirs > 0.02 * m[lean][measure] else None


def whole_file(entry, args, env, lean):
    file = args.locate(entry)
    in_mathlib = entry.startswith("Mathlib.")
    options, package = (MATHLIB_OPTIONS, args.mathlib) if in_mathlib else ([], None)
    elab = frontend(args.loeb_elab, file, package)
    load = os.getloadavg()
    with tempfile.TemporaryDirectory() as tmp:
        head = Path(tmp) / "Header.lean"
        head.write_bytes(header(elab, file.read_bytes(), env))
        programs = {"loeb_elab": elab, "loeb": [args.loeb, "check", str(file), "--search", args.lib],
                    "lean": [lean, *options, *(MATHLIB_LINTERS if in_mathlib else []), str(file)],
                    "lean_reduced": [lean, *options, *REDUCED, str(file)],
                    "loeb_header": [args.loeb_elab, str(head), *elab[2:]],
                    "lean_header": [lean, *options, *REDUCED, str(head)]}
        if args.no_check:
            del programs["loeb"]
        samples, outputs = alternate(programs, env, args.repeats)
    verdicts = {k: verdict(samples[k][0]["exit"], outputs[k]) for k in programs}
    row = {"file": entry, "load": [load, os.getloadavg()], "finished": time.time(), "verdicts": verdicts,
           "median": medians(samples), "samples": samples}
    # The verdict alone does not show that the terms are Lean's. Library files have a reference.
    row["same_terms"] = report(file, args.loeb_elab, args.mathlib if options else None)["all_same"] \
        if args.verify and not entry.endswith(".lean") else None
    m = row["median"]
    # loeb-elab reports a rejected command in its rows, without a position in Lean's format.
    # `loeb check` stops there as Lean does not: a rejected file compares less work.
    same = verdicts["lean"] == verdicts.get("loeb") and verdicts["loeb_elab"] == ["rejected"]
    if verdicts["lean"] == verdicts["loeb_elab"] == ["accepted"] or same and verdicts["lean"][0] == "rejected":
        row["ratio"] = {other: {k: round(m["loeb_elab"][k] / m[other][k], 3) for k in MEASURES}
                        for other in ("lean", "lean_reduced")}
        if verdicts["loeb_header"] == verdicts["lean_header"] == ["accepted"]:
            row["own"] = {other: {k: own_ratio(m, other, k) for k in ("cpu_s", "instructions")}
                          for other in ("lean", "lean_reduced")}
    if "loeb" in verdicts and verdicts["loeb"] != verdicts["lean"]:
        row["check_output"] = outputs["loeb"][-400:]
    return row


def offsets(source):
    """Byte offset of Lean's line and column (in characters)."""
    lines, starts = source.split(b"\n"), [0]
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    return lambda pos: starts[pos["line"] - 1] + len(
        lines[pos["line"] - 1].decode()[:pos["column"]].encode())


def lean_commands(output, source, starts):
    """Milliseconds of each command, from the profiler of Lean. Its times are exclusive, so they
    can be added. Parsing has no position and is missing; `extra` is what Loeb does not do."""
    at, rows = offsets(source), defaultdict(lambda: {"ms": 0.0, "extra": 0.0})
    for line in output.splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            continue
        found = TOOK.findall(message.get("data", ""))
        if not found:
            continue
        i = bisect_right(starts, at(message["pos"])) - 1
        if i < 0:
            continue
        for phase, amount, unit in found:
            key = "extra" if phase.startswith(NOT_IN_LOEB) else "ms"
            rows[starts[i]][key] += float(amount) * UNITS[unit]
    return rows


def per_command(entry, args, env, lean):
    """The least time of each command over the runs: other load on the machine only adds time."""
    file = args.locate(entry)
    source = file.read_bytes()
    is_mathlib = entry.startswith("Mathlib.")
    ours = frontend(args.loeb_elab, file, args.mathlib if is_mathlib else None)
    theirs = [lean, *(MATHLIB_OPTIONS if is_mathlib else []), "--json", "-Dprofiler=true",
              "-Dprofiler.threshold=0", str(file)]
    load, best, done = os.getloadavg(), {}, None
    for _ in range(args.repeats):
        p = subprocess.run(ours, capture_output=True, text=True, env=env)
        rows = [r for r in map(json.loads, p.stdout.splitlines()) if "status" in r]
        ok = {r["start"] for r in rows if r["status"] == "ok" and not r.get("missing_generated")}
        done = ok if done is None else done & ok
        starts = [r["start"] for r in rows]
        p = subprocess.run(theirs, capture_output=True, text=True, env=env)
        reference = lean_commands(p.stdout, source, starts)
        for r in rows:
            if r["start"] not in ok or r["start"] not in reference:
                continue
            new = {"loeb_ms": r["elab_ms"] + r["kernel_ms"], "lean_ms": reference[r["start"]]["ms"],
                   "lean_extra_ms": reference[r["start"]]["extra"]}
            old = best.setdefault(r["start"], {"name": r["name"], "start": r["start"], **new})
            for k, v in new.items():
                old[k] = min(old[k], v)
    commands = [best[k] for k in sorted(best) if k in done]
    slow = sorted((c for c in commands if c["loeb_ms"] > 2 * c["lean_ms"]),
                  key=lambda c: c["lean_ms"] - c["loeb_ms"])
    total = {k: round(sum(c[k] for c in commands), 2) for k in ("loeb_ms", "lean_ms", "lean_extra_ms")}
    return {"file": entry, "load": [load, os.getloadavg()], "commands": len(rows),
            "compared": len(commands), "total": total, "slower_than_twice": len(slow),
            "slow": slow, "all": commands}


def show(result):
    for group in ("complete", "tactics", "long", "long_tactics"):
        for r in result.get(group, []):
            m = r["median"]
            cells = [f"{k} {m[k]['wall_s']:.2f} s, cpu {m[k]['cpu_s']:.2f} s, {m[k]['instructions']/1e9:.2f} G, "
                     f"{m[k]['footprint']/1e6:.0f} MB"
                     for k in ("loeb_elab", "lean", "lean_reduced")]
            ratio = " ".join(f"{k} {v}" for k, v in r["ratio"]["lean_reduced"].items()) \
                if "ratio" in r else f"no ratio: {r['verdicts']}"
            print(f"{group:9} {r['file']}: {' | '.join(cells)} | {ratio}")
    for r in result.get("partial", []):
        print(f"partial   {r['file']}: {r['compared']} of {r['commands']} commands, {r['total']}, "
              f"{r['slower_than_twice']} slower than twice Lean")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", required=True, type=absolute_or_here)
    ap.add_argument("--loeb-elab", required=True, type=absolute_or_here)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--manifest", type=Path, default=HERE / "speed.json")
    ap.add_argument("--group", choices=("complete", "tactics", "long", "long_tactics", "partial"), action="append")
    ap.add_argument("--only", help="part of a file name")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--no-check", action="store_true", help="leave out `loeb check`, for slow files")
    ap.add_argument("--verify", action="store_true", help="compare the terms of library files with Lean's")
    ap.add_argument("--out", type=Path, help="keeps the files that it has, so an interrupted run continues")
    args = ap.parse_args()
    prefix = Path(subprocess.check_output([*TOOLCHAIN, "--print-prefix"], text=True).strip())
    lean, args.lib = str(prefix / "bin/lean"), str(prefix / "lib/lean")
    env = environment(args.mathlib)

    def locate(entry):
        if entry.endswith(".lean"):
            return (HERE / entry).resolve()
        root = args.mathlib if entry.startswith("Mathlib.") else prefix / "src/lean"
        return root / (entry.replace(".", "/") + ".lean")
    args.locate = locate
    manifest = json.loads(args.manifest.read_text())
    result = json.loads(args.out.read_text()) if args.out and args.out.exists() else {}
    for group in args.group or manifest:
        run = per_command if group == "partial" else whole_file
        for entry in manifest[group]:
            if args.only and args.only not in entry or any(r["file"] == entry for r in result.get(group, [])):
                continue
            row = run(entry, args, env, lean)
            result.setdefault(group, []).append(row)
            show({group: [row]})
            if args.out:
                args.out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")


def absolute_or_here(s):
    return str(Path(s).resolve())


if __name__ == "__main__":
    main()
