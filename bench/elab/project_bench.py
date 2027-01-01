#!/usr/bin/env python3
"""Throughput of `loeb check -j N` on many files, against Lean with N processes.

    python3 bench/elab/project_bench.py --loeb .build/loeb --mathlib MATHLIB --out .build/project.json \\
        (--package batteries | --sample 300 | --survey) [--jobs 1 4 8 16 24]

Runs before the timed ones find the files that Loeb accepts. Only these are timed: a file that Loeb does
not finish stops early, and that is no speed. The number of the others is part of the result.

--package copies the sources of a package of Mathlib to .build/package and builds it with Lake. For each
N, Lake then builds the accepted modules again, and nothing else. --sample and --survey take files of the
libraries, which cannot be built in place: there one `lean` runs per file, after the files of the list
that it imports. Lean also compiles, runs linters and writes the module files; Loeb does not.
"""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from functools import cache
import json
import os
from pathlib import Path
import random
import re
import resource
import shutil
import subprocess
import sys
import time

from compare import HERE, MATHLIB_OPTIONS

IMPORT = re.compile(r"^(?:public )?(?:meta )?import (?:all )?([^\s]+)", re.M)


def timed(run):
    before, start = resource.getrusage(resource.RUSAGE_CHILDREN), time.perf_counter()
    result = run()
    wall, after = time.perf_counter() - start, resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return result, {"wall_s": round(wall, 2), "cpu_s": round(cpu, 2), "load": round(os.getloadavg()[0], 1)}


def loeb_options(args, files):
    """The traces of a Mathlib from the cache do not have the hashes that Loeb compares, and Loeb does not
    read the options in a lakefile."""
    if args.package:
        return []
    mathlib = args.mathlib.resolve()
    inside = {f.is_relative_to(mathlib) for f in files}
    if len(inside) != 1:
        sys.exit("files of Mathlib and others need different options: check them in two runs")
    return ["--old", *(x for o in MATHLIB_OPTIONS if inside == {True} for x in ("-D", o.removeprefix("-D")))]


def loeb(args, files, jobs):
    env = {**os.environ, "LOEB_RUNTIME_DIR": str(HERE.parent.parent / "runtime/compiled")}
    p = subprocess.run([args.loeb, "check", *map(str, files), *loeb_options(args, files), "-j", str(jobs)], capture_output=True, text=True, env=env)
    return p.returncode, p.stdout, p.stderr


def accept(args, files):
    """The files that Loeb accepts, each checked alone: in one run a failure blocks all that import the file."""
    env = {**os.environ, "LOEB_RUNTIME_DIR": str(HERE.parent.parent / "runtime/compiled")}

    def one(f):
        try:
            p = subprocess.run([args.loeb, "check", str(f), *loeb_options(args, [f])], capture_output=True, text=True, env=env, timeout=args.limit)
        except subprocess.TimeoutExpired:
            return f, None, f"over {args.limit} s"
        return f, p.returncode, p.stderr.strip()
    with ThreadPoolExecutor(args.find_jobs) as pool:
        rows = list(pool.map(one, files))
    good = [f for f, code, _ in rows if code == 0]
    print(f"{len(files)} files, each alone: {len(good)} accepted, {sum(c == 1 for _, c, _ in rows)} rejected, "
          f"{sum(c not in (0, 1) for _, c, _ in rows)} not finished", flush=True)
    return good, {str(f): {"exit": code, "stderr": text[:600]} for f, code, text in rows if code != 0}


def writable(folder):
    """The sources can be read only, and a copy has the same modes."""
    for path in [folder, *folder.rglob("*")]:
        if path.exists() and not path.is_symlink():
            path.chmod(path.stat().st_mode | 0o200)


def package(args):
    """A copy of the package, built by Lake, and its modules."""
    source = args.mathlib / ".lake/packages" / args.package
    copy = HERE.parent.parent / ".build/package" / args.package
    writable(copy)
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(source, copy, ignore=shutil.ignore_patterns(".lake", ".git"))
    writable(copy)
    library = args.package.capitalize()
    failed, usage = timed(lambda: lake(copy, [library], max(args.jobs)))
    if failed:
        sys.exit("lake build: " + failed)
    print(f"lake build {library}, all of it, {max(args.jobs)} threads:", usage, flush=True)
    return copy, sorted([copy / f"{library}.lean", *(copy / library).rglob("*.lean")]), usage


def lake(copy, targets, jobs):
    # Lake 4.35.0 has no option for the number of processes. It uses Lean's thread pool.
    env = {k: v for k, v in os.environ.items() if k != "LEAN_PATH"} | {"LEAN_NUM_THREADS": str(jobs)}
    p = subprocess.run(["lake", "build", *targets], cwd=copy, env=env, capture_output=True, text=True)
    text = p.stdout + p.stderr
    # The first error is the cause; the end only lists the modules.
    return text[max(text.find("error:") - 200, 0):][:1500] if p.returncode else ""


def rebuild(copy, files, jobs):
    """Remove what Lake has built for `files`, and build it again. Lake must build these and no others."""
    modules = [".".join(f.relative_to(copy).with_suffix("").parts) for f in files]
    lib = copy / ".lake/build/lib/lean"
    for m in modules:
        for old in lib.joinpath(*m.split(".")).parent.glob(m.split(".")[-1] + ".*"):
            old.unlink()
    before = {p: p.stat().st_mtime_ns for p in lib.rglob("*.olean")}
    failed, usage = timed(lambda: lake(copy, ["+" + m for m in modules], jobs))
    after = {p: p.stat().st_mtime_ns for p in lib.rglob("*.olean")}
    built = sum(before.get(p) != t for p, t in after.items())
    if failed or built != len(modules):
        sys.exit(f"Lake built {built} modules in place of {len(modules)}: {failed}")
    return [], usage


def order(files, roots):
    """For each file the files of the list that it needs."""
    module = {f: next(".".join(f.relative_to(r).with_suffix("").parts) for r in roots if f.is_relative_to(r)) for f in files}
    chosen = {m: f for f, m in module.items()}

    @cache
    def direct(m):
        source = next((p for r in roots if (p := r.joinpath(*m.split(".")).with_suffix(".lean")).is_file()), None)
        return IMPORT.findall(source.read_text().split("\n/-!")[0]) if source else []

    needs = {}
    for f, m in module.items():
        seen, todo = set(), direct(m)[:]
        while todo:
            d = todo.pop()
            if d not in seen:
                seen.add(d)
                todo += direct(d)
        needs[f] = {chosen[d] for d in seen if d in chosen}
    return needs


def lean(files, needs, jobs, mathlib):
    """Like `lake`: a process per file, after its imports."""
    def one(f):
        options = MATHLIB_OPTIONS if f.is_relative_to(mathlib) else []
        return f, subprocess.run(["lean", *options, str(f)], capture_output=True).returncode
    done, left, failed = set(), list(files), []
    with ThreadPoolExecutor(jobs) as pool:
        running = set()
        while left or running:
            for f in [f for f in left if needs[f] <= done]:
                left.remove(f)
                running.add(pool.submit(one, f))
            finished, running = wait(running, return_when=FIRST_COMPLETED)
            for r in finished:
                f, code = r.result()
                done.add(f)
                if code:
                    failed.append(str(f))
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", required=True, type=os.path.abspath)
    ap.add_argument("--mathlib", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--sample", type=int, default=0, help="files of Mathlib, drawn with a fixed seed")
    ap.add_argument("--package", default="", help="a package of Mathlib with a lakefile.toml, like batteries")
    ap.add_argument("--survey", action="store_true", help="the files of library-sample.json")
    ap.add_argument("--find-jobs", type=int, default=3, help="processes of the runs that find the accepted files: a "
                    "file that Loeb does not finish can need 5 GB")
    ap.add_argument("--limit", type=int, default=60, help="seconds for a file in these runs")
    ap.add_argument("--reuse", type=Path, help="take the files and the accepted ones from the output of an earlier run")
    ap.add_argument("--find-only", action="store_true", help="stop after the accepted files are known")
    ap.add_argument("--jobs", type=int, nargs="+", default=[1, 4, 8, 16, 24])
    args = ap.parse_args()
    mathlib = args.mathlib.resolve()
    source = Path(subprocess.check_output(["lean", "--print-prefix"], text=True).strip()).resolve() / "src/lean"
    roots = [mathlib, source]
    files = []
    if args.survey:
        data = json.loads((HERE / "library-sample.json").read_text())
        for m in re.findall(r'"((?:Init|Std|Lean|Mathlib)(?:\.[^"\s]+)+)"', json.dumps(data, ensure_ascii=False)):
            files += [p for r in roots if (p := r.joinpath(*m.split(".")).with_suffix(".lean")).is_file()][:1]
    if args.sample:
        files += random.Random(270127).sample(sorted((mathlib / "Mathlib").rglob("*.lean")), args.sample)
    copy = whole = None
    if args.package:
        copy, files, whole = package(args)
    files = list(dict.fromkeys(files))
    if args.reuse:
        found = json.loads(args.reuse.read_text())
        files, accepted, others = [Path(f) for f in found["files"]], [Path(f) for f in found["accepted"]], found["others"]
    else:
        accepted, others = accept(args, files)
    if args.find_only or not accepted:
        args.out.write_text(json.dumps({"files": [str(f) for f in files], "accepted": [str(f) for f in accepted],
                                        "others": others}, indent=1) + "\n")
        return
    needs = None if copy else order(accepted, roots)
    rows, outputs = [], []
    for jobs in args.jobs:
        (code, out, err), a = timed(lambda: loeb(args, accepted, jobs))
        outputs.append((code, out, err))
        failed, b = rebuild(copy, accepted, jobs) if copy else timed(lambda: lean(accepted, needs, jobs, mathlib))
        rows.append({"jobs": jobs, "loeb": a, "lean": b, "loeb_exit": code, "lean_failed": failed})
        print(rows[-1], flush=True)
    same = all(o == outputs[0] for o in outputs)
    print("output of Loeb is the same for every -j:", same)
    args.out.write_text(json.dumps({"files": [str(f) for f in files], "accepted": [str(f) for f in accepted], "others": others, "whole_build": whole,
                                    "rows": rows, "same_output": same}, indent=1) + "\n")


if __name__ == "__main__":
    main()
