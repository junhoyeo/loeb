#!/usr/bin/env python3
"""Compare Löb with Lean 4.35.0 on every Mathlib theorem that Löb can load.

    python3 bench/lean/compare.py --mathlib DIR --output bench/lean/results.json

Needs a built Mathlib v4.35.0 checkout, as `make benchmark` does. It takes a few
minutes. bench/mathlib/benchmark.py exports the theorems with their dependencies.

kernel   Time to check a theorem and its dependencies. Both sides run compiled
         loops, read the same clock and report the fastest of 41 batches of about
         1 ms, so other work on the machine matters less. Löb also parses the
         bundle every time. Lean starts from terms that are already in memory.
size     Bytes of the Löb bundle, and of the part of Lean's official `leanexport`
         output that carries the same declarations. The types that are built into
         Löb are left out of Lean's total.
command  Processor time of `loeb check FILE` and `lean FILE`, median of 41 runs.
         With `prelude`, Lean does not load its library, which is its best case.
memory   Peak memory footprint of the same commands, from /usr/bin/time -l.
"""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
FILES = ["Identity", "Eta", "Forward"]
PRELUDE = ["Identity", "Eta"]  # Lean's tactic scripts need the library
TIMER = """namespace loeb.compare_timer

fn batch(source: str, rounds: u64) -> u64 needs { std.sys.Clock } fails { loeb.Error } {
    let start = std.sys.Clock.now()
    let i: u64 = 0
    while i < rounds {
        let k = loeb.Kernel.new(100000)
        loeb.import_proof(mut k, source)?
        i += 1
    }
    (std.sys.Clock.now() - start) / rounds
}

fn fastest(source: str) -> u64 needs { std.sys.Clock } fails { loeb.Error } {
    let rounds = 1 + 1000000 / (1 + batch(source, 3)?)
    let best = batch(source, rounds)?
    let i: u64 = 0
    while i < 40 {
        let t = batch(source, rounds)?
        if t < best { best = t }
        i += 1
    }
    best
}

pub fn main() -> u8 fails { std.sys.IoError, std.Malformed } {
    provide { std.sys.Host } {
        let args = std.os.args()
        let manifest = std.sys.Fs.read_text(args[0])?
        for path in manifest.lines() {
            let source = std.sys.Fs.read_text(path)?
            let result = try { fastest(source)? }
            if result is .Ok(ns) {
                std.sys.Stdio.write_out("$ns $path\\n")?
            } else {
                std.sys.Stdio.eprintln("rejected $path")
                return 1
            }
        }
        0
    }
}
"""


def run(cmd, **kwargs):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kwargs).stdout


def build(work):
    """Build the Löb command and its timer. Only the copy may read the clock."""
    repo = work / "repo"
    shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(".git", ".build", "site", "bench"))
    run(["blood", "build", "loeb.main", "--release", "-o", str(work / "loeb")], cwd=repo)
    manifest = repo / "package.blood"
    text = manifest.read_text()
    if "caps: [" not in text:
        raise SystemExit("package.blood has no caps list")
    manifest.write_text(text.replace("caps: [", "caps: [.Clock, ", 1))
    (repo / "compare_timer.blood").write_text(TIMER)
    run(["blood", "build", "loeb.compare_timer.main", "--release", "-o", str(work / "loeb-timer")], cwd=repo)


def build_lean_timer(work, prefix, env):
    parser, end, _ = (ROOT / "bench/differential/Replay.lean").read_text().partition("\nend Loeb.Replay\n")
    if not end:
        raise SystemExit("Replay.lean has no `end Loeb.Replay`")
    (work / "Timer.lean").write_text(parser + "\n" + (HERE / "Timer.lean").read_text())
    run(["lean", "-c", "Timer.c", "Timer.lean"], cwd=work, env=env)
    lib = prefix / "lib/lean"
    shared = ["-lleanshared_2", "-lleanshared_1", "-lleanshared", "-lInit_shared"]
    run(["leanc", "-O3", "-o", "lean-timer", "Timer.c", f"-L{lib}", *shared, f"-Wl,-rpath,{lib}"], cwd=work, env=env)


def times(cmd, env):
    """Nanoseconds for each bundle, the better of two passes."""
    best = {}
    for _ in range(2):
        for line in run(cmd, env=env).splitlines():
            ns, path = line.split(" ")[:2]
            best[path] = min(int(ns), best.get(path, int(ns)))
    return best


def shared_size(export, builtins):
    """Bytes of the lines in a leanexport file that its non-builtin declarations need."""
    rows, names, decls = {}, {0: ""}, []
    for line in export.splitlines():
        row = json.loads(line)
        size = len(line.encode()) + 1
        for key in ("in", "il", "ie"):
            if key in row:
                rows[key, row[key]] = size, row
                break
        else:
            kind = next(iter(row))
            if kind in ("def", "thm"):
                decls.append((size, row[kind]))
        if "in" in row:
            part = row.get("str") or row["num"]
            prefix = names[part["pre"]]
            names[row["in"]] = (prefix + "." if prefix else "") + str(part.get("str", part.get("i")))

    def children(key, row):
        if key == "in":
            return [("in", (row.get("str") or row["num"])["pre"])]
        if key == "il":
            if "param" in row:
                return [("in", row["param"])]
            value = next(v for k, v in row.items() if k != "il")
            return [("il", v) for v in (value if isinstance(value, list) else [value])]
        kind, body = next((k, v) for k, v in row.items() if k != "ie")
        if kind == "sort":
            return [("il", body)]
        if kind == "const":
            return [("in", body["name"]), *(("il", u) for u in body["us"])]
        if kind == "app":
            return [("ie", body["fn"]), ("ie", body["arg"])]
        if kind in ("lam", "forallE", "letE"):
            return [("in", body["name"]), *(("ie", body[k]) for k in ("type", "value", "body") if k in body)]
        if kind == "bvar":
            return []
        raise SystemExit(f"unexpected `{kind}` in a leanexport file")

    total, seen, todo = 0, set(), []
    for size, decl in decls:
        if names[decl["name"]] not in builtins:
            total += size
            todo += [("in", n) for n in [decl["name"], *decl["levelParams"]]] + [("ie", decl["type"]), ("ie", decl["value"])]
    while todo:
        item = todo.pop()
        if item in seen or item not in rows:  # name 0 and level 0 have no line
            continue
        seen.add(item)
        size, row = rows[item]
        total += size
        todo += children(item[0], row)
    return total


def cpu(cmd, cwd, env):
    """Processor seconds used by one successful run of `cmd`."""
    devnull = os.open(os.devnull, os.O_WRONLY)
    here = os.getcwd()
    os.chdir(cwd)
    pid = os.posix_spawn(cmd[0], cmd, env, file_actions=[
        (os.POSIX_SPAWN_DUP2, devnull, 1), (os.POSIX_SPAWN_DUP2, devnull, 2)])
    os.chdir(here)
    os.close(devnull)
    _, status, usage = os.wait4(pid, 0)
    if os.waitstatus_to_exitcode(status):
        raise SystemExit(f"failed: {cmd}")
    return usage.ru_utime + usage.ru_stime


def footprint(cmd, cwd, env):
    values = []
    for _ in range(5):
        result = subprocess.run(["/usr/bin/time", "-l", *cmd], cwd=cwd, env=env, capture_output=True, text=True, check=True)
        values.append(int(re.search(r"(\d+)\s+peak memory footprint", result.stderr).group(1)))
    return statistics.median(values)


def commands(work, prefix, env):
    proofs = ROOT / "site/proofs"
    loeb, lean = str(work / "loeb"), str(prefix / "bin/lean")
    jobs = {}
    for name in FILES:
        jobs["loeb", name] = [loeb, "check", f"{name}.lean"], proofs
        jobs["lean", name] = [lean, f"{name}.lean"], proofs
    for name in PRELUDE:
        (work / f"{name}.lean").write_text("prelude\n" + (proofs / f"{name}.lean").read_text())
        jobs["prelude", name] = [lean, f"{name}.lean"], work
    samples = {key: [] for key in jobs}
    keys = list(jobs)
    for r in range(41):
        for i in range(len(keys)):
            key = keys[(i + r) % len(keys)]
            samples[key].append(cpu(*jobs[key], env))
    table = lambda values: {n: {s: values[s, n] for s in ("loeb", "lean", "prelude") if (s, n) in values} for n in FILES}
    return (table({key: round(statistics.median(v) * 1000, 1) for key, v in samples.items()}),
            table({key: footprint(*job, env) for key, job in jobs.items()}))


def spread(values):
    values = sorted(values)
    return {"min": round(values[0], 2), "median": round(statistics.median(values), 2), "max": round(values[-1], 2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mathlib", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    mathlib = args.mathlib.resolve()
    prefix = Path(run([*LEAN, "--print-prefix"]).strip())
    env = {**os.environ, "PATH": f"{prefix / 'bin'}:{os.environ['PATH']}", "LEAN_SYSROOT": str(prefix)}

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        build_lean_timer(work, prefix, env)
        run([sys.executable, str(ROOT / "bench/mathlib/benchmark.py"), "--mathlib", str(mathlib),
             "--loeb", str(work / "loeb"), "--output", str(work / "report.json")])
        report = json.loads((work / "report.json").read_text())
        theorems = [t for t in report["theorems"] if t.get("check", {}).get("status") == "passed"]
        paths = [t["bundle"]["path"] for t in theorems]
        (work / "manifest.txt").write_text("".join(f"{p}\n" for p in paths))
        manifest = str(work / "manifest.txt")
        loeb, lean = times([str(work / "loeb-timer"), manifest], env), times([str(work / "lean-timer"), manifest], env)

        builtins = set(re.findall(r'\("([\w.]+)", ``', (ROOT / "bench/differential/Replay.lean").read_text()))
        lean_env = {**env, "LEAN_PATH": ":".join(report["lean"]["module_path"])}
        export = lambda t: shared_size(run(["leanexport", t["module"], "--", t["name"]], env=lean_env), builtins)
        with ThreadPoolExecutor(4) as pool:
            sizes = list(pool.map(export, theorems))
        rows = [{"name": t["name"], "module": t["module"], "loeb_ns": loeb[p], "lean_ns": lean[p],
                 "loeb_bytes": t["bundle"]["bytes"], "lean_bytes": size} for t, p, size in zip(theorems, paths, sizes)]
        command_ms, memory_bytes = commands(work, prefix, env)

    result = {
        "revision": run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT).strip(),
        "lean": "4.35.0", "blood": run(["blood", "--version"]).split()[1],
        "machine": run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip(),
        "scanned": report["summary"]["candidates"], "compared": len(rows),
        "times_faster": spread(r["lean_ns"] / r["loeb_ns"] for r in rows),
        "times_smaller": spread(r["lean_bytes"] / r["loeb_bytes"] for r in rows),
        "command_ms": command_ms, "memory_bytes": memory_bytes, "theorems": rows,
    }
    args.output.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "theorems"}, indent=1))


if __name__ == "__main__":
    main()
