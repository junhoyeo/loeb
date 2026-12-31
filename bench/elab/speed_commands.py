#!/usr/bin/env python3
"""The declarations on which Loeb is slowest against Lean.

    python3 bench/elab/speed_commands.py find --mathlib MATHLIB --loeb-elab .build/loeb-elab --out .build/speed-commands
    python3 bench/elab/speed_commands.py time ... --out .build/speed-commands

    python3 bench/elab/speed_commands.py retime ... --out .build/speed-commands
    python3 bench/elab/speed_commands.py causes ... --out .build/speed-commands --trace .build/loeb-elab-trace

`find` runs every file of library-sample.json and speed-sample.json and the six target files once, in
parallel, and keeps the commands whose declarations are all Lean's own terms. `time` repeats the
files of the commands that lost most, alone, and prints the list. Both keep one result per file, so
an interrupted run continues. `causes` groups all commands on which Loeb is slower by the part that
takes most of their time, with a driver built as speed_trace.py describes. `retime` runs the files that
`find` kept once more, for a quiet period, and all actions then use these times. Lean's times come from its profiler,
without parsing, compilation and linters; Loeb's are elaboration and kernel, without parsing. The
least time of the runs counts, because other load only adds time.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

from compare import HERE, LEAN, MATHLIB_OPTIONS, SAME_TERMS, absolute, frontend, report
from measure import MODULES
from speed import lean_commands
from speed_sample import LONG_LIMIT


class Bench:
    def __init__(self, args):
        self.args = args
        prefix = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())
        self.lean, self.source = str(prefix / "bin/lean"), prefix / "src/lean"

    def paths(self, module):
        package = self.args.mathlib if module.startswith("Mathlib.") else None
        return (package or self.source) / (module.replace(".", "/") + ".lean"), package

    def times(self, module):
        file, package = self.paths(module)
        p = subprocess.run(frontend(self.args.loeb_elab, file, package), capture_output=True, text=True)
        rows = [r for r in map(json.loads, p.stdout.splitlines()) if "status" in r]
        command = [self.lean, *(MATHLIB_OPTIONS if package else []), "--json", "-Dprofiler=true",
                   "-Dprofiler.threshold=0", str(file)]
        out = subprocess.run(command, capture_output=True, text=True).stdout
        reference = lean_commands(out, file.read_bytes(), [r["start"] for r in rows])
        return {r["start"]: {"loeb_ms": r["elab_ms"] + r["kernel_ms"], "kernel_ms": r["kernel_ms"],
                             "lean_ms": reference[r["start"]]["ms"], "lean_extra_ms": reference[r["start"]]["extra"]}
                for r in rows if r["status"] == "ok" and r["start"] in reference}

    def find(self, module):
        saved = self.args.out / f"{module}.json"
        if saved.exists():
            return
        file, package = self.paths(module)
        commands = []
        try:
            with tempfile.NamedTemporaryFile(suffix=".jsonl") as evidence:
                subprocess.run(frontend(self.args.loeb_elab, file, package), stdout=evidence,
                               stderr=subprocess.DEVNULL, timeout=LONG_LIMIT)
                r = report(file, self.args.loeb_elab, package, Path(evidence.name), command_log=commands)
        except (subprocess.TimeoutExpired, ValueError) as e:
            print(f"{module}: skipped: {str(e)[-200:]}", flush=True)
            return
        same = {d["name"] for d in r["declarations"] if d["result"] in SAME_TERMS}
        source, times, result = file.read_bytes(), self.times(module), []
        for c in commands:
            if c["status"] != "ok" or not c["names"] or c.get("missing_generated") or c["start"] not in times:
                continue
            if all(n in same for n in c["names"]):
                result.append({"name": c["name"] or c["names"][0], "start": c["start"],
                               "line": source[:c["start"]].count(b"\n") + 1, **times[c["start"]]})
        saved.write_text(json.dumps(result) + "\n")
        print(f"{module}: {len(result)} of {len(commands)} commands", flush=True)

    def all(self):
        for p in sorted(self.args.out.glob("*.*.json")):
            module, quiet = p.name.removesuffix(".json"), self.args.out / "retimed" / p.name
            times = json.loads(quiet.read_text()) if quiet.exists() else {}
            for c in json.loads(p.read_text()):
                yield {"module": module, **c, **times.get(str(c["start"]), {})}

    def retime(self, module):
        saved = self.args.out / "retimed" / f"{module}.json"
        if not saved.exists():
            saved.write_text(json.dumps(self.times(module)) + "\n")

    def trace(self, module):
        """The parts of every command in milliseconds, kept beside the driver: two lists can share them."""
        saved = Path(self.args.trace + ".results") / f"{module}.json"
        if not saved.exists():
            saved.parent.mkdir(exist_ok=True)
            file, package = self.paths(module)
            try:
                p = subprocess.run(frontend(self.args.trace, file, package), capture_output=True, text=True,
                                   timeout=2 * LONG_LIMIT)
            except subprocess.TimeoutExpired:
                print(f"{module}: no trace: time limit", flush=True)
                return module, {}
            rows = (line.split(" ", 2) for line in p.stderr.splitlines() if line.startswith("TRACE "))
            saved.write_text(json.dumps({at: json.loads(parts) for _, at, parts in rows}) + "\n")
        return module, {int(at): {k: ns / 1e6 for k, ns in parts.items()}
                        for at, parts in json.loads(saved.read_text()).items()}


def by_cause(slow, traces):
    """Rows of (cause, commands, milliseconds of this part in all commands, milliseconds of these
    commands in Loeb and in Lean, the worst of them). A command belongs to its largest part."""
    groups, parts = {}, {}
    for c in slow:
        t = traces[c["module"]].get(c["start"])
        if not t:
            groups.setdefault("no trace", []).append(c)
            continue
        c["parts"] = {k: round(v, 2) for k, v in t.items()}
        groups.setdefault(max(t, key=t.get), []).append(c)
        for k, v in t.items():
            parts[k] = parts.get(k, 0) + v
    result = []
    for k in {**parts, **groups}:
        cs = sorted(groups.get(k, []), key=lost, reverse=True)
        result.append({"cause": k, "commands": len(cs), "part_ms": round(parts.get(k, 0)),
                       "loeb_ms": round(sum(c["loeb_ms"] for c in cs)), "lean_ms": round(sum(c["lean_ms"] for c in cs)),
                       "worst": [{"module": c["module"], "line": c["line"], "name": c["name"]} for c in cs[:3]]})
    return sorted(result, key=lambda g: -g["part_ms"])


def lost(c):
    return c["loeb_ms"] - c["lean_ms"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("find", "retime", "time", "causes"))
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--loeb-elab", required=True, type=lambda s: str(Path(s).resolve()))
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--trace", type=lambda s: str(Path(s).resolve()))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    bench = Bench(args)
    if args.action == "find":
        modules = [*MODULES]
        for name in ("library-sample.json", "speed-sample.json"):
            modules += json.loads((HERE / name).read_text())["modules"]
        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(bench.find, modules))
        return
    commands = list(bench.all())
    if args.action == "retime":
        (args.out / "retimed").mkdir(exist_ok=True)
        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(bench.retime, sorted({c["module"] for c in commands})))
        return
    if args.action == "causes":
        slow = [c for c in commands if lost(c) > 0]
        with ThreadPoolExecutor(args.jobs) as pool:
            traces = dict(pool.map(bench.trace, sorted({c["module"] for c in slow})))
        groups = by_cause(slow, traces)
        (args.out / "causes.json").write_text(json.dumps({"groups": groups, "commands": slow}, ensure_ascii=False, indent=1) + "\n")
        print(f"Loeb is slower on {len(slow)} of {len(commands)} commands")
        for g in groups:
            print(g)
        return
    slower = sum(lost(c) > 0 for c in commands)
    # Loaded runs give a rough order only, so more candidates than places are timed again.
    candidates = sorted(commands, key=lost, reverse=True)[:args.count * 5 // 4]
    timed = args.out / "timed"
    timed.mkdir(exist_ok=True)
    for module in sorted({c["module"] for c in candidates}):
        saved = timed / f"{module}.json"
        if not saved.exists():
            runs = [bench.times(module) for _ in range(args.repeats)]
            saved.write_text(json.dumps(runs) + "\n")
            print(f"timed {module}", flush=True)
        runs = [{int(k): v for k, v in run.items()} for run in json.loads(saved.read_text())]
        for c in candidates:
            if c["module"] == module:
                for k in ("loeb_ms", "kernel_ms", "lean_ms", "lean_extra_ms"):
                    c[k] = round(min(r[c["start"]][k] for r in runs), 2)
    slowest = sorted(candidates, key=lost, reverse=True)[:args.count]
    summary = {"load": os.getloadavg(), "commands": len(commands), "files": len({c["module"] for c in commands}),
               "loeb_slower": slower,
               "total_ms": {k: round(sum(c[k] for c in commands)) for k in ("loeb_ms", "lean_ms", "lean_extra_ms")},
               "slowest": slowest}
    (args.out / "slowest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    print({k: v for k, v in summary.items() if k != "slowest"})
    for c in slowest:
        print(f"{c['module']}:{c['line']} {c['name']}: Loeb {c['loeb_ms']} ms (kernel {c['kernel_ms']}), "
              f"Lean {c['lean_ms']} ms, x{c['loeb_ms'] / max(c['lean_ms'], .01):.1f}")


if __name__ == "__main__":
    main()
