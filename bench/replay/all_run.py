#!/usr/bin/env python3
"""Check every compiled module of Lean and Mathlib with Löb's kernel, for hours if need be.

One process per module of a plan of `mathlib_plan.py`, Lean first, then Mathlib and its packages,
each in the order of import depth. One line of JSON per module goes to `OUT/results.jsonl`; the
same command goes on where it stopped. Only the standard library of Python is needed.

    python3 bench/replay/mathlib_plan.py --lean-path LEAN_PATH.txt --json .build/data/plan.json
    python3 bench/replay/all_run.py .build/data/plan.json --engine replay --binary .build/loeb-replay-olean --out .build/data/all --jobs 4

Engines:
  replay       `loeb-replay-olean`: the declarations of the module, the theorems of imports by
               their types, as `leanchecker` does. Each module of the plan gets its own run, so
               together the runs check every proof.
  public       the same with `--public`, which reads only the public parts of the imports. It is
               several times faster, but some constants cannot be read this way: repeat what is
               not complete with `--engine replay --redo OUT`.
  probe        `lean_probe`: also checks again whatever the module depends on, and stops at the first
               failure. The two above refuse a `mutual` inductive type ("cyclic declaration
               dependency"), this one does not: use it for what they leave.
  leanchecker  Lean's own checker, for modules that are no prefix of another one.

No engine checks `unsafe` and `partial` declarations: they are counted and left out, and a module
is complete when all its other declarations are accepted. See all_unsafe.lean.

A limit counts CPU seconds, not wall seconds: the workers run with `nice` on a machine that others
use. While `--quiet-file` holds a time in the future, all workers stand still (SIGSTOP).
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import random
import signal
import subprocess
import sys
import tempfile
import time

TOOLCHAIN = "leanprover/lean4:v4.35.0"
CORE = ("Init", "Std", "Lean", "Lake", "LakeMain", "LeanChecker", "LeanExport", "LeanIR", "Leanc")
KINDS = {"axiom": "axiom", "definition": "def", "theorem": "thm", "opaque": "opaque", "quot": "quot",
         "inductive": "induct", "constructor": "ctor", "recursor": "rec"}
PAUSE_AT_MOST = 600
FAILURES_KEPT = 200


def is_core(name: str) -> bool:
    return name.split(".")[0] in CORE


def depth_order(modules: dict[str, dict]) -> list[str]:
    """Lean, then the rest; in each part every module after its imports, by depth and name."""
    depth: dict[str, int] = {}
    for root in modules:
        stack = [root]
        while stack:
            name = stack[-1]
            imports = [i[0] for i in modules[name]["imports"] if i[0] in modules]
            todo = [i for i in imports if i not in depth]
            if todo:
                stack.extend(todo)
            else:
                depth[name] = 1 + max((depth[i] for i in imports), default=0)
                stack.pop()
    return sorted(modules, key=lambda n: (not is_core(n), depth[n], n))


def leaves(names: list[str]) -> set[str]:
    """`leanchecker NAME` also checks every module below NAME; keep the names that have none."""
    parents = {n[:i] for n in names for i, c in enumerate(n) if c == "."}
    return set(names) - parents


def pause_until(path: Path | None, now: float) -> float:
    """Until when the workers stand still: the first word of the file, or its age when it has none."""
    try:
        text, mtime = path.read_text().split(), path.stat().st_mtime
    except (OSError, AttributeError):
        return 0.0
    try:
        until = float(text[0])
    except (IndexError, ValueError):
        until = mtime + PAUSE_AT_MOST
    return min(until, now + PAUSE_AT_MOST)


def root_cause(error: str) -> dict:
    """`depends on A, which was unsupported: depends on B, which was ...` ends with the cause itself."""
    first, *chain = error.split(", which was ")
    if not chain:
        return {"error": error}
    return {"error": chain[-1].split(": ", 1)[-1], "blocked_by": first.removeprefix("depends on ")}


def read_replay(name: str, rc: int, out: str, err: str) -> dict:
    accepted: Counter = Counter()
    failures, axioms, totals = [], set(), None
    for line in out.splitlines():
        row = json.loads(line)
        if "totals" in row:
            totals = row["totals"]
        elif "name" in row:
            if row.get("accepted"):
                if not row.get("imported"):
                    accepted[KINDS[row["kind"]]] += 1
                axioms.update(row.get("axioms", ()))
            elif "skipped" not in row:
                what = "rejected" if "rejected" in row else "unsupported"
                failures.append({"name": row["name"], "kind": row["kind"], "what": what, **root_cause(row[what]),
                                 **({"imported": True} if row.get("imported") else {})})
    if totals is None or totals["module"] != name or sum(accepted.values()) != totals["accepted"]:
        return dict(status="error", error=f"exit {rc}: {(err or out)[-300:]}")
    complete = rc == 0 and not failures
    rejected = any(f["what"] == "rejected" for f in failures)
    return dict(status="complete" if complete else "rejected" if rejected else "unsupported",
                own=totals["own"], accepted=totals["accepted"], kinds=dict(accepted),
                rejected=totals["rejected"], unsupported=totals["unsupported"],
                # A binary with the kernel's safety rules checks these declarations and skips none.
                unsafe=totals.get("unsafe", 0), partial=totals.get("partial", 0),
                skipped_unsafe=totals.get("skipped_unsafe", 0), skipped_partial=totals.get("skipped_partial", 0),
                axioms=sorted(axioms), failures=failures[:FAILURES_KEPT],
                **{k: totals[k] for k in ("max_steps", "max_steps_name", "heavy") if k in totals})


def read_probe(name: str, rc: int, out: str, err: str) -> dict:
    row = json.loads(out)
    if row["module"] != name or rc != 0:
        return dict(status="error", error=f"exit {rc}: {(err or out)[-300:]}")
    failed = row["rejected"] + row["unsupported"]
    fuel = row["cause"].endswith(": OutOfFuel") or row["cause"].endswith("Error.OutOfFuel")
    status = "complete" if row["complete"] and not failed else "rejected" if row["rejected"] and not fuel else "unsupported"
    result = dict(status=status, accepted=row["accepted"], skipped=row["skipped"])
    if status != "complete":
        result["failures"] = [{"name": row["target"], "what": status, "error": row["cause"][:300]}]
    return result


def read_leanchecker(name: str, rc: int, out: str, err: str) -> dict:
    if rc == 0 and out.strip() == f"replaying {name}":
        return dict(status="complete")
    return dict(status="error", error=f"exit {rc}: {(err or out)[-300:]}")


READERS = {"replay": read_replay, "public": read_replay, "probe": read_probe, "leanchecker": read_leanchecker}


def compare_counts(row: dict, planned: dict) -> dict:
    """What the headers of the `.olean` file say, read by another program, against the run."""
    if row["status"] != "complete":
        return row
    total = sum(planned["counts"].values())
    if "own" in row:
        seen = row["accepted"] + row["skipped_unsafe"] + row["skipped_partial"]
        theorems = row["kinds"].get("thm", 0)
        # An unsafe or partial declaration is never a theorem, so each one has to be accepted as one.
        if seen != total or theorems != planned["counts"]["thm"]:
            row.update(status="count differs", planned=planned["counts"])
    elif "skipped" in row and row["accepted"] + row["skipped"] != total:
        row.update(status="count differs", planned=planned["counts"])
    return row


class Worker:
    def __init__(self, name: str, command: list[str]):
        self.name, self.start, self.paused, self.stopped = name, time.monotonic(), 0.0, False
        self.kill_reason, self.peak = "", 0
        self.out, self.err = tempfile.TemporaryFile(), tempfile.TemporaryFile()
        self.proc = subprocess.Popen(["nice", "-n", "15", *command], stdin=subprocess.DEVNULL,
                                     stdout=self.out, stderr=self.err)

    def hold(self, stop: bool):
        if stop != self.stopped:
            self.proc.send_signal(signal.SIGSTOP if stop else signal.SIGCONT)
            self.stopped = stop

    def text(self, stream) -> str:
        stream.seek(0)
        data = stream.read().decode(errors="replace")
        stream.close()
        return data


def usage(pids: list[int]) -> dict[int, tuple[int, float]]:
    """Resident MiB and CPU seconds of the running workers."""
    if not pids:
        return {}
    text = subprocess.run(["ps", "-o", "pid=,rss=,time=", "-p", ",".join(map(str, pids))],
                          capture_output=True, text=True).stdout
    found = {}
    for line in text.splitlines():
        pid, rss, clock = line.split()
        seconds = 0.0
        for part in clock.replace("-", ":").split(":"):
            seconds = seconds * 60 + float(part)
        found[int(pid)] = (int(rss) // 1024, seconds)
    return found


def free_percent() -> int:
    """What macOS counts as available memory; 100 elsewhere."""
    got = subprocess.run(["sysctl", "-n", "kern.memorystatus_level"], capture_output=True, text=True)
    return int(got.stdout) if got.returncode == 0 and got.stdout.strip() else 100


def command_for(args, roots: list[str], name: str) -> list[str]:
    binary = str(args.binary.resolve())
    if args.engine == "leanchecker":
        return [binary, "-v", name]
    if args.engine == "probe":
        return [binary, name, ":".join(roots)]
    extra = ["--public"] if args.engine == "public" else []
    if args.budget:
        extra += ["--budget", str(args.budget)]
    return [binary, name, *extra, *(x for r in roots for x in ("--search", r))]


def select(args, plan: dict) -> list[str]:
    names = args.names.read_text().split() if args.names else depth_order(plan["modules"])
    if args.redo:
        names = [n for n, row in load(args.redo / "results.jsonl").items() if row["status"] != "complete"]
    if unknown := [n for n in names if n not in plan["modules"]]:
        sys.exit(f"error: not in the plan: {', '.join(unknown[:5])}")
    if args.part:
        names = [n for n in names if is_core(n) == (args.part == "lean")]
    if args.engine == "leanchecker":
        keep = leaves(list(plan["modules"]))
        names = [n for n in names if n in keep]
    if args.random:
        names = random.Random(args.seed).sample(names, min(args.random, len(names)))
    return names[:args.limit]


def parts(roots: list[str], name: str) -> list[str]:
    """The files of a module; the first root on the path wins, as in Lean."""
    bases = (f"{root}/{name.replace('.', '/')}.olean" for root in roots)
    base = next(b for b in bases if os.path.exists(b))
    return [base, *(base + s for s in (".server", ".private") if os.path.exists(base + s))]


def load(path: Path) -> dict[str, dict]:
    rows = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            rows[row["module"]] = row
    return rows


def run(args, plan: dict, names: list[str]) -> int:
    args.out.mkdir(parents=True, exist_ok=True)
    results = args.out / "results.jsonl"
    stamp = {"engine": args.engine, "commit": args.commit, "cpu": args.cpu, "mib": args.mib, "toolchain": TOOLCHAIN,
             "sha256": hashlib.sha256(args.binary.read_bytes()).hexdigest()}
    if args.budget:
        stamp["budget"] = args.budget
    done = load(results)
    if other := next((r for r in done.values() if r["run"] != stamp), None):
        sys.exit(f"error: {results} is of another binary or other limits: {other['run']}; use a new --out")
    todo = [n for n in names if n not in done]
    print(f"{len(names)} modules, {len(names) - len(todo)} done, run {stamp}", flush=True)
    os.environ.update(LEAN_PATH=":".join(plan["roots"]), LEAN_NUM_THREADS="1")
    os.environ.pop("LOEB_LEAN_LIB", None)
    (args.out / "pid").write_text(f"{os.getpid()}\n")
    workers: list[Worker] = []
    sink = results.open("a")
    ending = []
    signal.signal(signal.SIGTERM, lambda *_: ending.append(1))
    signal.signal(signal.SIGINT, lambda *_: ending.append(1))
    at, finished, held = 0, 0, 0.0
    try:
        while (at < len(todo) or workers) and not ending:
            now = time.time()
            pause = pause_until(args.quiet_file, now) > now
            for w in workers:
                w.hold(pause)
            if pause:
                held += args.poll
                time.sleep(args.poll)
                continue
            while at < len(todo) and len(workers) < args.jobs and (not workers or free_percent() >= args.free):
                workers.append(Worker(todo[at], command_for(args, plan["roots"], todo[at])))
                at += 1
            time.sleep(args.poll)
            seen = usage([w.proc.pid for w in workers])
            for w in list(workers):
                mib, cpu = seen.get(w.proc.pid, (0, 0.0))
                w.peak = max(w.peak, mib)
                if not w.kill_reason and (mib > args.mib or cpu > args.cpu):
                    w.kill_reason = "memory" if mib > args.mib else "time"
                    w.proc.kill()
                pid, code, rusage = os.wait4(w.proc.pid, os.WNOHANG)
                if pid == 0:
                    continue
                rc = w.proc.returncode = os.waitstatus_to_exitcode(code)
                workers.remove(w)
                out, err = w.text(w.out), w.text(w.err)
                if w.kill_reason:
                    row = dict(status=w.kill_reason)
                else:
                    try:
                        row = READERS[args.engine](w.name, rc, out, err)
                    except (ValueError, KeyError) as problem:
                        row = dict(status="error", error=f"exit {rc}: {problem}: {(err or out)[-300:]}")
                row = compare_counts(row, plan["modules"][w.name])
                scale = 1 if sys.platform == "darwin" else 1024
                row = dict(module=w.name, run=stamp, wall=round(time.monotonic() - w.start, 2),
                           cpu_s=round(rusage.ru_utime + rusage.ru_stime, 3),
                           peak_mib=max(w.peak, rusage.ru_maxrss * scale // 1024**2), **row)
                sink.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
                sink.flush()
                finished += 1
                if row["status"] != "complete":
                    first = (row.get("failures") or [{}])[0]
                    print(w.name, row["status"], row.get("error", ""), first.get("name", ""), first.get("error", "")[:160], flush=True)
                if finished % 100 == 0:
                    print(f"{finished} of {len(todo)} at {time.strftime('%H:%M:%S')}", flush=True)
    finally:
        for w in workers:
            w.proc.kill()
            w.proc.wait()
        sink.close()
    print(f"ended: {finished} modules in this call, {len(todo) - finished} left, {held:.0f} s held", flush=True)
    return 0


def summary(rows: dict[str, dict]) -> str:
    total = lambda key: sum(r.get(key, 0) for r in rows.values())  # noqa: E731
    lines = [f"modules {len(rows)}: {dict(Counter(r['status'] for r in rows.values()).most_common())}",
             f"accepted {total('accepted')}, rejected {total('rejected')}, unsupported {total('unsupported')}, "
             f"unsafe {total('skipped_unsafe')}, partial {total('skipped_partial')}, CPU {total('cpu_s') / 3600:.2f} h"]
    causes = Counter((r["status"], f["error"]) for r in rows.values() for f in r.get("failures", ())
                     if "blocked_by" not in f)
    lines += [f"{n:6}  {status}: {error}" for (status, error), n in causes.most_common(15)]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--engine", choices=READERS, default="replay")
    parser.add_argument("--binary", type=Path, default=Path(".build/loeb-replay-olean"))
    parser.add_argument("--commit", default="", help="the commit of the binary; default: HEAD of this checkout")
    parser.add_argument("--out", type=Path, default=Path(".build/data/all"))
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--cpu", type=int, default=600, help="CPU seconds per module")
    parser.add_argument("--mib", type=int, default=3072, help="resident memory per module")
    parser.add_argument("--budget", type=int, help="steps of the kernel per declaration, for `replay` and `public`; default: that of the binary")
    parser.add_argument("--free", type=int, default=20, help="start a second worker only above this percentage of free memory")
    parser.add_argument("--poll", type=float, default=0.1)
    parser.add_argument("--quiet-file", type=Path, default=Path.home() / "loeb-refs/QUIET")
    parser.add_argument("--names", type=Path, help="only these modules: a file with one name on each line")
    parser.add_argument("--part", choices=("lean", "mathlib"), help="only Lean, or only Mathlib with its packages")
    parser.add_argument("--redo", type=Path, help="only the modules that are not complete in this --out of another run")
    parser.add_argument("--random", type=int, help="only so many random modules")
    parser.add_argument("--seed", type=int, default=20270101)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--files", action="store_true", help="print the .olean files of the modules, for all_unsafe.lean")
    parser.add_argument("--summary", action="store_true", help="only summarize what is there")
    args = parser.parse_args(argv)
    if args.summary:
        print(summary(load(args.out / "results.jsonl")))
        return 0
    if args.files:
        plan = json.loads(args.plan.read_text())
        for name in select(args, plan):
            print(name, *parts(plan["roots"], name))
        return 0
    if not args.commit:
        args.commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True,
                                              cwd=Path(__file__).parent).strip()
    plan = json.loads(args.plan.read_text())
    return run(args, plan, select(args, plan))


if __name__ == "__main__":
    sys.exit(main())
