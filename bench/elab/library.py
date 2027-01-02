#!/usr/bin/env python3
"""Frozen strict library survey. Atomic per-file checkpoints; files run in parallel within a memory budget."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import re
import resource
import signal
import subprocess
import sys
import tempfile
import threading
import time

from compare import CLASSES, DUMP, HERE, LEAN, SAME_TERMS, Killed, absolute, frontend, lean, report
from declarations import digest, unmatched
from measure import MODULES
from library_roots import analyze
from parser_holdout_sample import stratified

SEED = 270031
GROUPS = ("Init", "Std", "Lean", "Mathlib")
LIMIT = 120
MIN_MB = 2048  # Lean alone needs about this much for a Mathlib file
COMPILED_MB = 700  # a driver that reached this much has started the runtime for compiled tactics
RUNTIME_MB = 6144
ACTIVE = set()
LOCK = threading.Lock()
CANCELLED = threading.Event()


def atomic(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1) + "\n")
    tmp.replace(path)


def select(src, lib, mathlib, seed, exclude=()):
    excluded = set(MODULES) | set(exclude)
    parser_sample = json.loads((HERE / "parser_holdout_files.json").read_text())
    for k in ("excluded", "tune", "macro", "final"):
        excluded.update(parser_sample[k])
    # Exclude modules named in the repository's earlier benchmarks and implementation tests.
    pattern = re.compile(r'\b(?:Init|Std|Lean|Mathlib)(?:\.[\w\']+)+')
    for base in (HERE.parent, HERE.parent.parent/"elab"):
        for p in base.rglob("*"):
            if p.suffix in (".py", ".md", ".blood", ".json", ".lean") and not p.name.startswith("library"):
                excluded.update(pattern.findall(p.read_text(errors="replace")))
    pools = {}
    for g in GROUPS:
        root, objs = (mathlib, mathlib/".lake/build/lib/lean") if g == "Mathlib" else (src, lib)
        pool = []
        for p in (root/g).rglob("*.lean"):
            rel = p.relative_to(root)
            mod = ".".join(rel.with_suffix("").parts)
            if mod not in excluded and (objs/rel.with_suffix(".olean")).is_file():
                pool.append(mod)
        pools[g] = pool
    rng = random.Random(seed)
    # Balance the two core families, then round-robin the eligible Mathlib folders.
    mods = stratified(pools["Init"]+pools["Std"], 25, rng, lambda n: n.split(".")[0])
    mods += rng.sample(sorted(pools["Lean"]), 10)
    mods += stratified(pools["Mathlib"], 45, rng, lambda n: n.split(".")[1])
    rng.shuffle(mods)
    return mods


class MemoryLimit(RuntimeError):
    """The driver needed more memory than this run allows."""


def resident_mb(pid):
    try:
        with open(f"/proc/{pid}/statm") as f:
            return int(f.read().split()[1])*os.sysconf("SC_PAGE_SIZE")/2**20
    except FileNotFoundError:
        got = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], text=True, capture_output=True).stdout.strip()
        return int(got)/1024 if got else 0


def run_measured(command, out, err, limit_mb=None):
    """Run a command with its output in files; return its exit code and peak memory in MB.

    With a limit, a process that grows above it is killed and MemoryLimit is raised.
    """
    over = 0
    with out.open("wb") as o, err.open("wb") as e:
        p = subprocess.Popen(command, stdout=o, stderr=e)
        while True:
            pid, status, used = os.wait4(p.pid, os.WNOHANG if limit_mb and not over else 0)
            if pid:
                break
            now = resident_mb(p.pid)
            if now > limit_mb:
                over = now
                p.kill()
            else:
                time.sleep(.2)
    p.returncode = os.waitstatus_to_exitcode(status)
    if over:
        raise MemoryLimit(f"stopped at {over:.0f} MB, limit {limit_mb:.0f} MB")
    unit = 2**20 if sys.platform == "darwin" else 2**10
    return p.returncode, round(used.ru_maxrss/unit)


def reference(file, mod, cache):
    """Lean's survey of a source file. Cached under everything that determines it."""
    if not cache:
        return lean(["--survey", file, mod])
    key = json.dumps([mod, digest(file), digest(HERE/"DumpEnv.lean"), task_lean(), os.environ.get("LEAN_PATH", "")])
    path = Path(cache)/f"{mod}-{hashlib.sha256(key.encode()).hexdigest()[:16]}.json.gz"
    if path.exists():
        with gzip.open(path, "rt") as f:
            return json.load(f)
    rows = lean(["--survey", file, mod])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}")
    with gzip.open(tmp, "wt", compresslevel=3) as f:
        json.dump(rows, f, ensure_ascii=False)
    tmp.replace(path)
    return rows


def task_lean():
    return subprocess.check_output([*LEAN, "--version"], text=True).strip()


class Budget:
    """Admit a file when its expected memory fits beside the running ones. One file may always run."""
    def __init__(self, limit):
        self.limit, self.used, self.running, self.ready = limit, 0, 0, threading.Condition()

    def __call__(self, need, action):
        with self.ready:
            self.ready.wait_for(lambda: CANCELLED.is_set() or not self.running or self.used+need <= self.limit)
            self.used += need
            self.running += 1
        try:
            return action()
        finally:
            with self.ready:
                self.used -= need
                self.running -= 1
                self.ready.notify_all()


def reservation(peak):
    """MB to keep free for a file. A new base can reach more compiled tactics than the recorded peak shows."""
    return max(MIN_MB, peak, RUNTIME_MB if peak >= COMPILED_MB else 0)


def worker(task, stage):
    file, exe, mod = Path(task["source"]), task["exe"], task["module"]
    mathlib = Path(task["mathlib"]) if mod.startswith("Mathlib.") else None
    stage.write_text("Lean source oracle")
    oracle_error = None
    try:
        survey = reference(file, mod, task.get("cache"))
    except (OSError, ValueError) as exc:
        # Still run the strict driver. Its first failed command is observable
        # without Lean; no declaration count or dependency weight is inferred.
        oracle_error = str(exc)
        survey = []
    origins = [r for r in survey if r.get("origin")]
    ref = [r for r in survey if not r.get("origin")]
    stage.write_text("strict frontend")
    evidence, errors = stage.with_suffix(".jsonl"), stage.with_suffix(".err")
    code, peak = run_measured(frontend(exe, file, mathlib), evidence, errors, task.get("rss_mb"))
    stage.with_suffix(".peak").write_text(str(peak))
    if code == -signal.SIGKILL:
        raise Killed("strict frontend")
    stdout, stderr = evidence.read_text(), errors.read_text()
    from roots import failures
    from compare import lines, split_stream
    raw = file.read_bytes()
    _, cmds = split_stream(list(lines(stdout)), file)
    events = [dict(line=raw[:c["start"]].count(b"\n")+1, start=c["start"],
                   name=n or c["name"] or "(unnamed command)", status=c["status"],
                   command=0, dependent=0, unvisited_suffix=0, blocked=0)
              for i,(c,n,ancestors) in enumerate(failures(raw,cmds)) if ancestors=={i}]
    observed = dict(events=events,unattributed=0)
    # A timeout in independent checking must not erase the observed strict
    # roots. Their weights stay zero until the entire comparison finishes.
    atomic(stage.with_suffix(".observed"), observed)
    if oracle_error:
        return dict(status="harness error", diagnostic=oracle_error[-750:], exit=code,
                    roots=observed)
    stage.write_text("independent comparison")
    commands = []
    r = report(file, exe, mathlib, evidence=evidence, reference=ref, command_log=commands)
    root_analysis=analyze(file.read_bytes(),origins,ref,commands,r["declarations"],code)
    crash = code not in (0, 1) or (code != 0 and (
        not stdout.strip() or "trap" in stderr.lower() or "panic" in stderr.lower()))
    status = "crash" if crash else ("protocol error" if r["driver_error"] else "ok")
    return dict(type_audit=r["type_audit"], roots=root_analysis, status=status, exit=code, diagnostic=(r["driver_error"] or stderr)[-750:],
                source=digest(file), oracle=digest(HERE/"DumpEnv.lean"),
                unmatched=unmatched(r["declarations"]),
                total=r["total"], counts=r["counts"], causes=r["declaration_causes"],
                wrong_types=[x["name"] for x in r["declarations"] if x["result"]=="different type"],
                complete=r["all_same"] and code==0, unnamed=r["unmatched_commands"][:1])


def run_one(task, directory, budget, need):
    """Repeat a killed file with nothing beside it. It never becomes a checkpoint, so the next run measures it again."""
    row = budget(need, lambda: attempt(task, directory))
    return budget(budget.limit, lambda: attempt(task, directory)) if row["status"] == "killed" else row


def attempt(task, directory):
    dest = directory / (task["module"]+".json")
    if dest.exists():
        return json.loads(dest.read_text())
    if CANCELLED.is_set():
        raise KeyboardInterrupt
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=".work-", dir=directory) as tmp:
        stage = Path(tmp)/"stage"
        stage.write_text("startup")
        proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker", str(stage)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, start_new_session=True)
        with LOCK:
            ACTIVE.add(proc.pid)
            if CANCELLED.is_set():
                os.killpg(proc.pid,signal.SIGKILL)
        try:
            stdout, stderr = proc.communicate(json.dumps(task), timeout=task.get("limit", LIMIT))
            if proc.returncode == 0:
                row = json.loads(stdout)
            elif proc.returncode == -signal.SIGKILL:
                row = dict(status="killed", diagnostic="survey worker")
            else:
                row = dict(status="harness error", diagnostic=stderr[-750:])
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.communicate()
            row = dict(status="timeout", diagnostic=stage.read_text() or "worker")
        except BaseException:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.communicate()
            raise
        finally:
            with LOCK:
                ACTIVE.discard(proc.pid)
        observed=stage.with_suffix(".observed")
        if "roots" not in row and observed.exists():
            row["roots"]=json.loads(observed.read_text())
        peak=stage.with_suffix(".peak")
        if peak.exists():
            row["peak_mb"]=int(peak.read_text())
    if CANCELLED.is_set():
        raise KeyboardInterrupt
    if "total" not in row:
        # The source oracle did not finish comparing the file. Keep the entire
        # built-module denominator in coverage, without inventing a verdict.
        row.update(total=task["built_count"], counts={k:0 for k in CLASSES},
                   unverified=task["built_count"], wrong_types=[], causes=[], complete=False)
    row.update(module=task["module"], elapsed_s=round(time.monotonic()-start, 2))
    if row["status"] != "killed":
        atomic(dest, row)
    print(f"{row['module']} {row['status']}: {sum(row['counts'][k] for k in SAME_TERMS)}/{row['total']}"
          f" {row['elapsed_s']:.0f} s {row.get('peak_mb', '?')} MB", flush=True)
    return row


def runtime_bundle():
    """Digests of the compiled tactics the driver loads: LOEB_RUNTIME_DIR, or runtime/compiled of the working directory."""
    directory = Path(os.environ.get("LOEB_RUNTIME_DIR", "runtime/compiled"))
    found = {p.name: digest(p) for p in sorted(directory.glob("*.olean"))}
    if not found:
        raise SystemExit(f"no compiled runtime in {directory}: run from the checkout the driver was built from")
    return found


def interrupt(*_):
    raise KeyboardInterrupt


def run_all(tasks, directory, jobs, memory, costs, unknown=lambda module: RUNTIME_MB):
    """Measure the tasks in parallel within a memory budget in GB; results keep the order of the tasks."""
    # Workers have their own process groups, so a plain SIGTERM would orphan them.
    signal.signal(signal.SIGTERM, interrupt)
    pool = ThreadPoolExecutor(max_workers=jobs)
    budget = Budget(memory*1024)

    def need(module):
        return reservation(costs[module][0]) if module in costs else unknown(module)
    try:
        # Long files first, so that none of them runs alone at the end.
        futures = {t["module"]: pool.submit(run_one, t, directory, budget, need(t["module"]))
                   for t in sorted(tasks, key=lambda t: -costs.get(t["module"], [0, 0])[1])}
        results = [futures[t["module"]].result() for t in tasks]
    except KeyboardInterrupt:
        CANCELLED.set()
        with budget.ready:
            budget.ready.notify_all()
        with LOCK:
            for pid in ACTIVE:
                try:
                    os.killpg(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        pool.shutdown(wait=True, cancel_futures=True)
        raise
    pool.shutdown()
    return results


def main():
    if sys.argv[1:2] == ["--worker"]:
        try:
            row = worker(json.load(sys.stdin), Path(sys.argv[2]))
        except Killed as exc:
            row = dict(status="killed", diagnostic=str(exc))
        except MemoryLimit as exc:
            row = dict(status="memory limit", diagnostic=str(exc))
        except Exception as exc:
            row = dict(status="harness error", diagnostic=str(exc)[-750:])
        used = resource.getrusage(resource.RUSAGE_CHILDREN)
        row["cpu_s"] = round(used.ru_utime+used.ru_stime, 2)
        print(json.dumps(row))
        return
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--loeb-elab", required=True, type=absolute)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--jobs", choices=range(1,17), type=int, default=1)
    ap.add_argument("--memory", type=float, default=6, help="GB for all files that run at the same time")
    ap.add_argument("--cache", type=absolute, help="directory for the Lean references")
    ap.add_argument("--manifest", type=Path, default=HERE/"library-sample.json")
    ap.add_argument("--report", type=Path)
    ap.add_argument("--base", help="frontend source revision to print alongside its binary digest")
    ap.add_argument("--limit", type=int, default=LIMIT, help="seconds per file; raise it only for a loaded machine")
    ap.add_argument("--final-seed-file", type=absolute, help="final check only: private integer seed file")

    args=ap.parse_args()
    base=None
    if args.base:
        # A copy without .git must be given the full revision.
        base=args.base if re.fullmatch("[0-9a-f]{40}",args.base) else subprocess.check_output(
            ["git","rev-parse","--verify",args.base+"^{commit}"],text=True).strip()
    prefix=Path(subprocess.check_output([*LEAN,"--print-prefix"],text=True).strip())
    src,lib=prefix/"src/lean",prefix/"lib/lean"
    if args.final_seed_file:
        # Never derive a final sample during discovery, or write one into the project.
        root = HERE.parents[1]
        paths = [args.manifest, args.out, args.final_seed_file] + ([args.report] if args.report else [])
        if any(p.resolve().is_relative_to(root) for p in paths):
            ap.error("final seed, manifest, results and report must be outside the repository")
        if args.final_seed_file.stat().st_mode & 0o077:
            ap.error("private final seed file must be accessible only to its owner")
        os.umask(0o077)
    seed = int(args.final_seed_file.read_text().strip()) if args.final_seed_file else SEED
    if args.final_seed_file and seed == SEED:
        ap.error("the final seed must differ from the discovery seed")
    discovery = json.loads((HERE/"library-sample.json").read_text())["modules"] if args.final_seed_file else []
    if args.manifest.exists():
        manifest=json.loads(args.manifest.read_text())
    else:
        manifest=dict(seed=seed,modules=select(src,lib,args.mathlib,seed,discovery))
        atomic(args.manifest, manifest)
    mods=manifest["modules"]
    if manifest["seed"] != seed or set(mods).intersection(discovery):
        ap.error("manifest seed or holdout partition differs")
    counts=Counter(n.split(".")[0] for n in mods)
    if len(set(mods))!=80 or counts["Init"]+counts["Std"]!=25 or counts["Lean"]!=10 or counts["Mathlib"]!=45:
        ap.error("invalid sample allocation")
    tasks=[dict(module=m,source=str((args.mathlib if m.startswith("Mathlib.") else src)
                     .joinpath(*m.split(".")).with_suffix(".lean")),exe=str(args.loeb_elab),
                mathlib=str(args.mathlib), limit=args.limit, rss_mb=args.memory*1024, cache=str(args.cache) if args.cache else None) for m in mods]
    sig=dict(binary=digest(args.loeb_elab), modules=mods, sources=[digest(Path(t["source"])) for t in tasks],
             lean=task_lean(),
             mathlib=subprocess.check_output(["git","-C",args.mathlib,"rev-parse","HEAD"],text=True).strip(),
             search=os.environ.get("LEAN_PATH",""), protocol=3,
             roots=[digest(HERE/name) for name in ("roots.py","library_roots.py","blockers.py")],
             runtime=runtime_bundle(),
             oracle=digest(HERE/"DumpEnv.lean"), comparator=digest(HERE/"compare.py"), limit_s=args.limit)
    directory=args.out
    directory.mkdir(parents=True,exist_ok=True)
    lockfile=(directory/".lock").open("a")
    try:
        fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        ap.error("another survey owns this checkpoint directory")
    for stale in directory.glob(".work-*"):
        shutil.rmtree(stale)
    manifest_path=directory/"run.json"
    if manifest_path.exists():
        saved=json.loads(manifest_path.read_text())
        if sig!=saved["inputs"]:
            ap.error("checkpoint inputs changed; use another output directory")
        sizes=saved["counts"]
    else:
        p=subprocess.run([*DUMP,"--counts",*mods],text=True,capture_output=True)
        if p.returncode:
            raise SystemExit("could not establish independent .olean denominators: "+(p.stderr+p.stdout)[-1000:])
        sizes={row["module"]:row["count"] for row in map(json.loads,p.stdout.splitlines())}
        if set(sizes)!=set(mods):
            raise SystemExit("incomplete module inventory")
        atomic(manifest_path,dict(inputs=sig,counts=sizes))
    for t in tasks:
        t["built_count"]=sizes[t["module"]]
    costs=json.loads((HERE/"library-cost.json").read_text())
    begin=time.monotonic()
    try:
        results=run_all(tasks,directory,args.jobs,args.memory,costs)
    finally:
        lockfile.close()
    killed=[r["module"] for r in results if r["status"]=="killed"]
    if killed:
        raise SystemExit("incomplete, killed from outside twice (memory?): "+", ".join(killed)+". Run the same command again.")
    if args.report:
        from library_report import render
        provenance = dict(sig)
        if base:
            provenance["base"] = base
        args.report.write_text(render(results,manifest,provenance))
    print(f"{len(results)} files recorded in {time.monotonic()-begin:.0f} s",flush=True)


if __name__=="__main__":
    main()
