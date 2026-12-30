#!/usr/bin/env python3
"""Compare Löb with Lean 4.35.0 on the same proofs.

    python3 bench/lean/compare.py --mathlib PATH --output bench/lean/results.json

Needs a Mathlib v4.35.0 checkout with Mathlib.Basic.Logic.Basic and
Mathlib.Tactic.GCongr built. Every time is processor time (user + system) of a
child process, so other work on the machine matters less. Runs are interleaved
and the median is reported.

kernel   both kernels recheck one theorem ROUNDS times in one process. The same
         process with zero rounds is subtracted. Löb also parses the proof every
         round; Lean starts from a term already in memory.
command  `loeb check FILE` and `lean FILE`, from start to exit. The `prelude`
         runs stop Lean from loading its library, which is its best case.
size     bytes of the Löb v1 proof and of Lean's official `leanexport` output
         for the same theorem.
memory   peak memory footprint of the command runs, from /usr/bin/time -l.
"""

import argparse
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
IMPORTS = "import Mathlib.Basic.Logic.Basic\nimport Mathlib.Tactic.GCongr\n"
ROUNDS = 100_000
FILES = ["Identity", "Eta", "Forward"]
PRELUDE = ["Identity", "Eta"]  # Lean's tactic scripts need the library
LOOP = """namespace loeb.compare_loop

pub fn main() -> u8 fails { std.sys.IoError, std.Malformed, std.Overflow } {
    provide { std.sys.Host } {
        let args = std.os.args()
        let source = std.sys.Fs.read_text(args[0])?
        let rounds = std.num.parse_u64(args[1])?
        let i: u64 = 0
        while i < rounds {
            let k = loeb.Kernel.new(100000)
            let result = try { loeb.import_proof(mut k, source)? }
            if result is .Err(_) { return 1 }
            i += 1
        }
        0
    }
}
"""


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


def medians(jobs, runs):
    samples = {key: [] for key in jobs}
    keys = list(jobs)
    for r in range(runs):
        for i in range(len(keys)):
            key = keys[(i + r) % len(keys)]
            samples[key].append(cpu(*jobs[key]))
    return {key: statistics.median(values) for key, values in samples.items()}


def footprint(cmd, cwd, env):
    values = []
    for _ in range(5):
        run = subprocess.run(["/usr/bin/time", "-l", *cmd], cwd=cwd, env=env, capture_output=True, text=True, check=True)
        values.append(int(re.search(r"(\d+)\s+peak memory footprint", run.stderr).group(1)))
    return statistics.median(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mathlib", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    toolchain = Path(subprocess.run(["elan", "run", "leanprover/lean4:v4.35.0", "lean", "--print-prefix"],
                                    capture_output=True, text=True, check=True).stdout.strip())
    lean, leanexport = str(toolchain / "bin/lean"), str(toolchain / "bin/leanexport")
    lib = Path(".lake/build/lib/lean")
    packages = args.mathlib / ".lake/packages"
    packages = packages if packages.is_dir() else args.mathlib.parent
    paths = [args.mathlib / lib, *(p / lib for p in sorted(packages.iterdir()) if (p / lib).is_dir())]
    env = {**os.environ, "PATH": f"{toolchain / 'bin'}:{os.environ['PATH']}"}
    mathlib = {**env, "LEAN_PATH": ":".join(map(str, paths))}

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        repo = work / "repo"
        shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(".git", ".build", "site", "bench"))
        (repo / "compare_loop.blood").write_text(LOOP)
        for entry, name in [("loeb.cli.main", "loeb"), ("loeb.compare_loop.main", "loop")]:
            subprocess.run(["blood", "build", entry, "--release", "-o", str(work / name)], cwd=repo, check=True)
        loeb, loop = str(work / "loeb"), str(work / "loop")

        (work / "Export.lean").write_text(IMPORTS + (ROOT / "reference/Export.lean").read_text() + (HERE / "Export.lean").read_text())
        (work / "Kernel.lean").write_text(IMPORTS + (HERE / "Kernel.lean").read_text())
        subprocess.run([lean, "Export.lean"], cwd=work, env={**mathlib, "LOEB_OUT": str(work)}, check=True)
        scanned, *index = (work / "index.txt").read_text().splitlines()
        theorems = dict(line.split() for line in index)

        jobs = {("loeb", "base"): ([loop, f"{next(iter(theorems))}.proof", "0"], work, env)}
        lean_env = lambda name, rounds: {**mathlib, "LOEB_THEOREM": name, "LOEB_ROUNDS": str(rounds)}
        jobs["lean", "base"] = ([lean, "Kernel.lean"], work, lean_env(next(iter(theorems)), 0))
        for name in theorems:
            jobs["loeb", name] = ([loop, f"{name}.proof", str(ROUNDS)], work, env)
            jobs["lean", name] = ([lean, "Kernel.lean"], work, lean_env(name, ROUNDS))
        kernel = medians(jobs, 5)

        sizes = {}
        for name, module in theorems.items():
            out = subprocess.run([leanexport, module, "--", name], cwd=work, env=mathlib, capture_output=True, check=True)
            sizes[name] = {"loeb": (work / f"{name}.proof").stat().st_size, "lean": len(out.stdout)}

        proofs = ROOT / "site/proofs"
        commands = {}
        for name in FILES:
            commands["loeb", name] = ([loeb, "check", f"{name}.lean"], proofs, env)
            commands["lean", name] = ([lean, f"{name}.lean"], proofs, env)
        for name in PRELUDE:
            (work / f"{name}.lean").write_text("prelude\n" + (proofs / f"{name}.lean").read_text())
            commands["prelude", name] = ([lean, f"{name}.lean"], work, env)
        command = medians(commands, 41)
        memory = {key: footprint(*job) for key, job in commands.items()}

        per_round = lambda side, name: round((kernel[side, name] - kernel[side, "base"]) / ROUNDS * 1e9)
        report = {
            "lean": "4.35.0", "blood": subprocess.run(["blood", "--version"], capture_output=True, text=True).stdout.split()[1],
            "revision": subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
            "machine": subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip() or platform.processor(),
            "theorems_scanned": int(scanned), "rounds": ROUNDS,
            "kernel_ns": {n: {s: per_round(s, n) for s in ("loeb", "lean")} for n in theorems},
            "size_bytes": sizes,
            "command_ms": {n: {s: round(command[s, n] * 1000, 1) for s in ("loeb", "lean", "prelude") if (s, n) in command} for n in FILES},
            "memory_bytes": {n: {s: memory[s, n] for s in ("loeb", "lean", "prelude") if (s, n) in memory} for n in FILES},
            "loeb_binary_bytes": Path(loeb).stat().st_size,
        }
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
