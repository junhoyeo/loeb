#!/usr/bin/env python3
"""Compare the time of every command between two bases of Loeb, and with Lean.

    python3 bench/elab/speed_bases.py build OLD NEW --mathlib MATHLIB
    python3 bench/elab/speed_bases.py measure OLD NEW --mathlib MATHLIB      (quiet machine)
    python3 bench/elab/speed_bases.py compare OLD NEW --mathlib MATHLIB      (quiet machine)
    python3 bench/elab/speed_bases.py blame OLD NEW --mathlib MATHLIB
    python3 bench/elab/speed_bases.py slower NEW --mathlib MATHLIB [--causes DIR]

OLD and NEW are commits. speed-bases.json names the files. `build` compiles a commit in a worktree
below --work. `measure` runs every file once per commit, and once in Lean, whose times are kept.
The least time over all kept runs counts, because other load only adds time: `--run 1` adds a run.
`compare` flags the commands that both commits finish, that take over 100 ms and at least 1.5 times
as long as before. It runs their files again, both commits in turns and at most three files at a
time, and reports a command only if the least times still say so. It also lists the commands that
only one commit finishes; a new one that takes more than twice Lean's time is marked. `blame` searches the merges between the commits for the
one that made a command slower, or that broke it. `slower` lists the commands above twice Lean's time.

A command finishes when the driver reports `ok` and no missing declaration. Whether the terms are
Lean's is the question of compare.py. The first command of a file that needs compiled tactics pays
their start, so it can get slower because an earlier command does not need them any more: compare
the time of the file. Every step keeps its results, so an interrupted run continues.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import threading

from compare import HERE, MATHLIB_OPTIONS, absolute, frontend
from speed import TOOLCHAIN, environment, lean_commands

ROOT = HERE.parent.parent
LIMIT = 900  # seconds for a file, on a busy machine too
FLOOR_MS, SLOWER, LEAN = 100, 1.5, 2
MODIFIERS = {"private", "protected", "public", "meta", "noncomputable", "unsafe", "partial", "nonrec", "scoped", "local"}


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def flagged(old, new):
    """The commands that both finish and that got slower, as {start: (old ms, new ms)}."""
    return {k: (old[k]["ms"], c["ms"]) for k, c in new.items()
            if k in old and c["ms"] > FLOOR_MS and c["ms"] >= SLOWER * old[k]["ms"]}


def least(runs):
    """One result from several runs of a file, of which some can end early."""
    longest = max(runs, key=lambda r: len(r["starts"]))
    ok = {k: dict(c) for k, c in longest["ok"].items()}
    for k, c in ok.items():
        c["ms"] = min(r["ok"][k]["ms"] for r in runs if k in r["ok"])
    return {**longest, "ok": ok}


def kind(source):
    """The keyword of a command, without its documentation, attributes, modifiers and `... in`."""
    while source := source.lstrip():
        word = re.match(r"\S+", source)[0]
        if source.startswith("/-"):
            source = source[source.index("-/") + 2:]
        elif source.startswith("--"):
            source = source.partition("\n")[2]
        elif source.startswith("@["):
            depth, end = 0, 0
            for end, c in enumerate(source):
                depth += (c == "[") - (c == "]")
                if c == "]" and depth == 0:
                    break
            source = source[end + 1:]
        elif word in MODIFIERS or word.startswith("scoped["):
            source = source[len(word):]
        elif word in ("set_option", "open", "universe", "variable", "include", "omit") and \
                (scope := re.match(r"[^\n]*?\bin\b", source)):
            source = source[scope.end():]
        else:
            return word
    return ""


def search(commits, slow):
    """The first commit for which `slow` holds. The last one is known to be slow."""
    low, high = 0, len(commits) - 1
    while low < high:
        middle = (low + high) // 2
        low, high = (low, middle) if slow(commits[middle]) else (middle + 1, high)
    return commits[low]


class Bases:
    def __init__(self, args):
        self.args, self.env, self.merged = args, environment(args.mathlib), {}
        prefix = Path(subprocess.check_output([*TOOLCHAIN, "--print-prefix"], text=True).strip())
        self.lean, self.source = str(prefix / "bin/lean"), prefix / "src/lean"
        self.modules = json.loads((HERE / "speed-bases.json").read_text())["modules"]
        args.work.mkdir(parents=True, exist_ok=True)

    def file(self, module):
        package = self.args.mathlib if module.startswith("Mathlib.") else None
        return (package or self.source) / (module.replace(".", "/") + ".lean"), package

    def build(self, commit):
        home, src = self.args.work / commit, self.args.work / "src"
        if (home / "runtime").exists():
            return home
        if not src.exists():
            git("worktree", "add", "--detach", str(src), commit)
        git("checkout", "--quiet", "--detach", commit, cwd=src)
        home.mkdir(exist_ok=True)
        subprocess.run(["blood", "build", "loeb.elab.main", "--release", "-o", str(home / "loeb-elab")],
                       cwd=src, check=True, capture_output=True)
        shutil.copytree(src / "runtime/compiled", home / "runtime")
        print(f"built {commit}", flush=True)
        return home

    def run(self, commit, module, until=None):
        """The commands that this commit finishes, the starts of all, and why the others do not finish.
        With `until`, the driver is stopped after the command that starts there."""
        home, (file, package) = self.build(commit), self.file(module)
        env, rows = {**self.env, "LOEB_RUNTIME_DIR": str(home / "runtime")}, []
        with subprocess.Popen(frontend(str(home / "loeb-elab"), file, package), stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, env=env) as p:
            timer = threading.Timer(LIMIT, p.kill)
            timer.start()
            for line in p.stdout:
                row = json.loads(line) if line.endswith(b"\n") else {}
                if "status" in row:
                    rows.append(row)
                    if row["start"] == until:
                        p.kill()
                        break
            timer.cancel()
        if p.returncode < 0 and (not rows or rows[-1]["start"] != until):
            print(f"{module}: {commit} died or needs over {LIMIT} s, the rest of the file is missing", flush=True)
        ok = [r for r in rows if r["status"] == "ok" and not r.get("missing_generated")]
        return {"ok": {r["start"]: {"name": r["name"], "ms": round(r["elab_ms"] + r["kernel_ms"], 2)} for r in ok},
                "starts": [r["start"] for r in rows],
                "failed": {r["start"]: r["status"][:200] if r["status"] != "ok" else "missing declaration"
                           for r in rows if r not in ok}}

    def kept(self, path, compute):
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(compute(), ensure_ascii=False) + "\n")
        return json.loads(path.read_text(), object_hook=lambda d: {int(k) if k.isdigit() else k: v for k, v in d.items()})

    def times(self, commit, module):
        """The least time of each command over all kept runs: other load only adds time."""
        if (commit, module) not in self.merged:
            runs = [p for d in [self.args.work / commit / "times", *self.args.work.glob(f"again-*/{commit}")]
                    for p in sorted(d.glob(f"{module}.[0-9]*.json"))]
            self.merged[commit, module] = least([self.kept(p, None) for p in runs])
        return self.merged[commit, module]

    def lean_times(self, module, starts=()):
        def compute():
            file, package = self.file(module)
            command = [self.lean, *(MATHLIB_OPTIONS if package else []), "--json", "-Dprofiler=true",
                       "-Dprofiler.threshold=0", str(file)]
            out = subprocess.run(command, capture_output=True, text=True, env=self.env).stdout
            return {k: round(v["ms"], 2) for k, v in lean_commands(out, file.read_bytes(), starts).items()}
        return self.kept(self.args.work / "lean" / f"{module}.json", compute)

    def measure(self, module):
        """A further run per commit, and the first one in Lean."""
        for commit in self.args.commits:
            path = self.args.work / commit / "times" / f"{module}.{self.args.run}.json"
            starts = self.kept(path, lambda: self.run(commit, module))["starts"]
        self.lean_times(module, starts)

    def alone(self, name, commits, module, repeats, until):
        """The least time of each command over runs in turns, one program at a time. Every run is
        kept, as a quiet period can end before the last one."""
        best = {c: {} for c in commits}
        for i in range(repeats):
            for c in commits:
                path = self.args.work / name / c / f"{module}.{i}.json"
                run = self.kept(path, lambda: self.run(c, module, until))
                if until not in run["starts"]:  # kept from a shorter run
                    path.unlink()
                    run = self.kept(path, lambda: self.run(c, module, until))
                for k, row in run["ok"].items():
                    best[c][k] = min(row["ms"], best[c].get(k, row["ms"]))
        return best

    def row(self, commit, module, start, **more):
        source = self.file(module)[0].read_bytes()
        name = self.times(commit, module)["ok"][start]["name"].split(".0.")[-1]
        return {"module": module, "line": source[:start].count(b"\n") + 1, "start": start, "name": name,
                "kind": kind(source[start:start + 8000].decode(errors="ignore")),
                "lean_ms": self.lean_times(module).get(start), **more}

    def compare(self, old, new):
        slower, added, lost, common = [], [], [], 0
        def again(module):
            if first := flagged(*(self.times(c, module)["ok"] for c in (old, new))):
                self.alone(f"again-{old}-{new}", (old, new), module, self.args.repeats, max(first))
        with ThreadPoolExecutor(min(self.args.jobs, 3)) as pool:
            list(pool.map(again, self.modules))
        for module in self.modules:
            a, b = (self.times(c, module)["ok"] for c in (old, new))
            common += len(a.keys() & b.keys())
            lost += [self.row(old, module, k, old_ms=a[k]["ms"]) for k in a.keys() - b.keys()]
            added += [self.row(new, module, k, new_ms=b[k]["ms"]) for k in b.keys() - a.keys()]
            if first := flagged(a, b):
                best = self.alone(f"again-{old}-{new}", (old, new), module, self.args.repeats, max(first))
                again = flagged(*({k: {"ms": ms} for k, ms in best[c].items()} for c in (old, new)))
                total = [round(sum(best[c][k] for k in best[old].keys() & best[new].keys())) for c in (old, new)]
                slower += [self.row(new, module, k, old_ms=again[k][0], new_ms=again[k][1], file_ms=total)
                           for k in first.keys() & again.keys()]
        slower.sort(key=lambda r: r["old_ms"] - r["new_ms"])
        added.sort(key=lambda r: (r["lean_ms"] or 0) - r["new_ms"])
        return {"old": old, "new": new, "both": common, "slower": slower, "lost": lost, "added": added}

    def blame(self, report):
        """Every step runs the old and the new commit too, so a busy machine slows down all three."""
        old, new = report["old"], report["new"]
        merges = git("rev-list", "--first-parent", "--reverse", f"{old}..{new}").splitlines()
        until = {}
        for r in report["slower"] + report["lost"]:
            until[r["module"]] = max(r["start"], until.get(r["module"], 0))
        for r in report["slower"]:
            def slow(commit):
                commit = git("rev-parse", "--short=7", commit)
                best = self.alone(f"blame-{old}-{new}-{commit}", (old, commit, new), r["module"], 2, until[r["module"]])
                at = [best[c].get(r["start"]) for c in (old, commit, new)]
                # A commit that does not finish the command has not made it slower yet.
                return at[1] is not None and at[1] ** 2 > at[0] * at[2]
            r["merge"] = git("log", "-1", "--format=%h %s", search(merges, slow))
        for r in report["lost"]:
            def fails(commit):
                # Not in `times`: that a command finishes does not need a quiet machine, its time does.
                commit = git("rev-parse", "--short=7", commit)
                run = self.kept(self.args.work / f"blame-{old}-{new}" / commit / f"{r['module']}.json",
                                lambda: self.run(commit, r["module"], until[r["module"]]))
                if r["start"] not in run["starts"]:
                    raise SystemExit(f"{r['module']}: {commit} did not reach {r['name']}")
                r["why"] = run["failed"].get(r["start"], r.get("why", ""))
                return r["start"] in run["failed"]
            first = search(merges, fails)
            fails(first)
            r["merge"] = git("log", "-1", "--format=%h %s", first)

    def slower(self, commit):
        rows = []
        for module in self.modules:
            lean, ok = self.lean_times(module), self.times(commit, module)["ok"]
            parts = self.args.causes / f"{module}.json" if self.args.causes else None
            parts = json.loads(parts.read_text()) if parts and parts.exists() else {}
            for k, c in ok.items():
                if k in lean and c["ms"] > LEAN * lean[k]:
                    part = parts.get(str(k))
                    rows.append(self.row(commit, module, k, new_ms=c["ms"], cause=max(part, key=part.get) if part else ""))
        return sorted(rows, key=lambda r: r["lean_ms"] - r["new_ms"])


def ms(value):
    return "" if value is None else f"{value:.0f}" if value >= 10 else f"{value:.1f}"


def table(rows, columns):
    lines = ["| Command | Kind | " + " | ".join(columns) + " |", "| --- | --- |" + " --- |" * len(columns)]
    for r in rows:
        lines.append(f"| `{r['name']}` ({r['module']}:{r['line']}) | {r['kind']} | "
                     + " | ".join(str(f(r)) for f in columns.values()) + " |")
    return "\n".join(lines) + "\n"


def show(report):
    marked = [r for r in report["added"] if r["lean_ms"] is not None and r["new_ms"] > max(LEAN * r["lean_ms"], FLOOR_MS)]
    out = f"# {report['old']} to {report['new']}, milliseconds\n\n{report['both']} commands finish on both.\n"
    out += f"\n## Slower: {len(report['slower'])}\n\n"
    if report["slower"]:
        out += table(report["slower"], {
            "Before": lambda r: ms(r["old_ms"]), "Now": lambda r: ms(r["new_ms"]), "Lean": lambda r: ms(r["lean_ms"]),
            "File": lambda r: "{} → {}".format(*r["file_ms"]), "Merge": lambda r: r.get("merge", "")})
    out += (f"\n## Finish only now: {len(report['added'])}, of them {len(marked)} over {FLOOR_MS} ms and over "
            f"{LEAN} times Lean\n\n")
    if marked:
        out += table(marked, {"Now": lambda r: ms(r["new_ms"]), "Lean": lambda r: ms(r["lean_ms"])})
    out += f"\n## Do not finish any more: {len(report['lost'])}\n\n"
    if report["lost"]:
        out += table(report["lost"], {"Before": lambda r: ms(r["old_ms"]), "Why": lambda r: r.get("why", "").replace("|", "\\|"),
                                       "Merge": lambda r: r.get("merge", "")})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("build", "measure", "compare", "blame", "slower"))
    ap.add_argument("commits", nargs="+", type=lambda c: git("rev-parse", "--short=7", c + "^{commit}"))
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--work", type=lambda s: Path(s).resolve(), default=ROOT / ".build/bases")
    ap.add_argument("--jobs", type=int, default=4, help="for measure and compare")
    ap.add_argument("--run", type=int, default=0, help="for measure: 1, 2, ... add a run to the kept ones")
    ap.add_argument("--repeats", type=int, default=3, help="for compare")
    ap.add_argument("--causes", type=Path, help="results of speed_trace.py for this commit, for slower")
    args = ap.parse_args()
    bases = Bases(args)
    if args.action in ("compare", "blame") and len(args.commits) != 2:
        ap.error("compare and blame need two commits")
    if args.action == "build":
        for commit in args.commits:
            bases.build(commit)
    elif args.action == "measure":
        print("load", os.getloadavg())
        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(bases.measure, bases.modules))
    elif args.action == "slower":
        rows = bases.slower(args.commits[0])
        (args.work / args.commits[0] / "slower.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
        columns = {"Löb": lambda r: ms(r["new_ms"]), "Lean": lambda r: ms(r["lean_ms"])}
        if args.causes:
            columns["Largest part"] = lambda r: r["cause"]
        print(f"# {len(rows)} commands over {LEAN} times Lean on {args.commits[0]}, milliseconds\n\n" + table(rows, columns))
    else:
        saved = args.work / "{}-{}.json".format(*args.commits)
        if args.action == "compare":
            report = bases.compare(*args.commits)
        else:
            report = json.loads(saved.read_text())
            bases.blame(report)
        saved.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
        print(show(report))
        raise SystemExit(bool(report["slower"] or report["lost"]))


if __name__ == "__main__":
    main()
