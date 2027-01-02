#!/usr/bin/env python3
"""Compare the time of every command between two bases of Loeb, and with Lean.

    python3 bench/elab/speed_bases.py build OLD NEW --mathlib MATHLIB
    python3 bench/elab/speed_bases.py measure OLD NEW --mathlib MATHLIB      (quiet machine)
    python3 bench/elab/speed_bases.py compare OLD NEW --mathlib MATHLIB      (quiet machine)
    python3 bench/elab/speed_bases.py blame OLD NEW --mathlib MATHLIB
    python3 bench/elab/speed_bases.py slower NEW --mathlib MATHLIB [--causes DIR]

OLD and NEW are commits. speed-bases.json names the files. `build` compiles a commit in a worktree
below --work, with runtime/aot_build.sh like a release. A commit from before that script only has the
interpreter, which is 2 to 3 times slower in compiled tactics: do not compare across it. `measure` runs every file once per commit, and once in Lean, whose times are kept.
The least time over all kept runs counts, because other load only adds time: `--run 1` adds a run.
`compare` flags the commands that both commits finish, that take over 100 ms and at least 1.5 times
as long as before. It runs their files again, both commits in turns and at most three files at a
time, and reports a command only if the least times still say so. It also lists the commands that
only one commit finishes; a new one that takes more than twice Lean's time is marked. `blame` searches
the merges between the commits for the one that made a command slower, or that broke it. `slower` lists
the commands above twice Lean's time.

A command finishes when the driver reports `ok`. If it also reports a generated declaration that Loeb
cannot make yet, the command is listed as a kind of its own. Whether the terms are Lean's is the question
of compare.py. The time of a command that fails is kept too. The first command
of a file that needs compiled tactics pays their start, also if it fails, so a command can get slower
because an earlier one does not need them any more. `compare` therefore adds up the file to the end of
the slower command, failures included; if that grew by less than half as much, the cost has moved.
Every step keeps its results, so an interrupted run continues.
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
    """One result from several runs of a file, of which some can end early, or be older than `failed_ms`."""
    longest = max(runs, key=lambda r: ("failed_ms" in r, len(r["starts"])))
    ok = {k: dict(c) for k, c in longest["ok"].items()}
    for k, c in ok.items():
        c["ms"] = min(r["ok"][k]["ms"] for r in runs if k in r["ok"])
    failed = {k: min(r["failed_ms"][k] for r in runs if k in r.get("failed_ms", {})) for k in longest.get("failed_ms", {})}
    return {**longest, "ok": ok, **({"failed_ms": failed} if "failed_ms" in longest else {})}


def every(run):
    """Finished and failed commands."""
    return {**run["ok"], **{k: {"ms": ms} for k, ms in run["failed_ms"].items()}}


def spent(run, end):
    """The file to the end of the command that starts at `end`."""
    return sum(c["ms"] for k, c in every(run).items() if k <= end)


def moved(r):
    """The file to the end of this command did not get slower like the command itself."""
    return r["spent_ms"][1] - r["spent_ms"][0] < (r["new_ms"] - r["old_ms"]) / 2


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
        command = ["blood", "build", "loeb.elab.main", "--release", "-o"]
        if (src / "runtime/aot_build.sh").exists():
            command = ["sh", "runtime/aot_build.sh", "loeb.elab.main"]
        subprocess.run([*command, str(home / "loeb-elab")], cwd=src, check=True, capture_output=True)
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
        ok = [r for r in rows if r["status"] == "ok"]
        return {"ok": {r["start"]: {"name": r["name"], "ms": round(r["elab_ms"] + r["kernel_ms"], 2)} for r in ok},
                "starts": [r["start"] for r in rows],
                "failed_ms": {r["start"]: round(r["elab_ms"] + r["kernel_ms"], 2) for r in rows if r not in ok},
                "failed": {r["start"]: r["status"][:200] for r in rows if r not in ok},
                "missing": {r["start"]: [m["name"] or "?" for m in r["missing_generated"]]
                            for r in ok if r.get("missing_generated")}}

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
        """The least times over runs in turns, one program at a time. Every run is kept, as a quiet
        period can end before the last one."""
        runs = {c: [] for c in commits}
        for i in range(repeats):
            for c in commits:
                path = self.args.work / name / c / f"{module}.{i}.json"
                run = self.kept(path, lambda: self.run(c, module, until))
                if until not in run["starts"]:  # kept from a shorter run
                    path.unlink()
                    run = self.kept(path, lambda: self.run(c, module, until))
                runs[c].append(run)
        return {c: least(rs) for c, rs in runs.items()}

    def row(self, commit, module, start, **more):
        source = self.file(module)[0].read_bytes()
        name = self.times(commit, module)["ok"].get(start, {"name": ""})["name"].split(".0.")[-1]
        return {"module": module, "line": source[:start].count(b"\n") + 1, "start": start, "name": name,
                "kind": kind(source[start:start + 8000].decode(errors="ignore")),
                "lean_ms": self.lean_times(module).get(start), **more}

    def compare(self, old, new):
        name, sums = f"again-{old}-{new}", {"both": [0, 0], "fail": [0, 0], "all": [0, 0]}
        slower, failing, added, lost, missing, common = [], [], [], [], [], 0
        def suspects(runs):
            a, b = runs[old], runs[new]
            # What fails on the old commit only is in `added`.
            return {k: v for k, v in flagged(every(a), every(b)).items() if k in a["ok"] or k not in b["ok"]}
        def again(module):
            if first := suspects({c: self.times(c, module) for c in (old, new)}):
                self.alone(name, (old, new), module, self.args.repeats, max(first))
        with ThreadPoolExecutor(min(self.args.jobs, 3)) as pool:
            list(pool.map(again, self.modules))
        for module in self.modules:
            runs = {c: self.times(c, module) for c in (old, new)}
            a, b = runs[old]["ok"], runs[new]["ok"]
            common += len(a.keys() & b.keys())
            for i, run in enumerate(runs.values()):
                sums["both"][i] += sum(run["ok"][k]["ms"] for k in a.keys() & b.keys())
                sums["fail"][i] += sum(run["failed_ms"].values())
                sums["all"][i] += sum(c["ms"] for c in every(run).values())
            lost += [self.row(old, module, k, old_ms=a[k]["ms"], why=runs[new]["failed"].get(k, "not reached"))
                     for k in a.keys() - b.keys()]
            added += [self.row(new, module, k, old_ms=runs[old]["failed_ms"].get(k), new_ms=b[k]["ms"])
                      for k in b.keys() - a.keys()]
            missing += [self.row(new, module, k, new_ms=b[k]["ms"], why=", ".join(names))
                        for k, names in runs[new]["missing"].items() if k not in runs[old]["missing"]]
            if first := suspects(runs):
                best = self.alone(name, (old, new), module, self.args.repeats, max(first))
                for k, (x, y) in suspects(best).items():
                    if k in first:
                        r = self.row(new, module, k, old_ms=x, new_ms=y, spent_ms=[round(spent(best[c], k)) for c in (old, new)])
                        if k in b:
                            slower.append(r)
                        else:
                            failing.append({**r, "why": runs[new]["failed"][k]})
        for rows in (slower, failing):
            rows.sort(key=lambda r: r["old_ms"] - r["new_ms"])
        added.sort(key=lambda r: (r["lean_ms"] or 0) - r["new_ms"])
        return {"old": old, "new": new, "both": common, "sums": sums, "slower": slower, "failing": failing,
                "lost": lost, "missing": missing, "added": added}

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
                at = [best[c]["ok"].get(r["start"], {}).get("ms") for c in (old, commit, new)]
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
    before, now, lean = ({name: lambda r, k=k: ms(r[k])} for name, k in
                         (("Before", "old_ms"), ("Now", "new_ms"), ("Lean", "lean_ms")))
    spent = {"File to its end": lambda r: "{} → {}".format(*r["spent_ms"])}
    why = {"Why": lambda r: r.get("why", "").replace("|", "\\|")}
    merge = {"Merge": lambda r: r.get("merge", "")}
    total = {k: "{:.0f} → {:.0f} s".format(*(x / 1000 for x in v)) for k, v in report["sums"].items()}
    out = (f"# {report['old']} to {report['new']}, milliseconds\n\n{report['both']} commands finish on both: {total['both']}. "
           f"The commands that fail: {total['fail']}. All: {total['all']}.\n")
    for title, rows, columns in [
            ("Slower", [r for r in report["slower"] if not moved(r)], {**before, **now, **lean, **spent, **merge}),
            ("Slower, but the cost moved here from an earlier command", [r for r in report["slower"] if moved(r)],
             {**before, **now, **lean, **spent, **merge}),
            ("Fail, and take longer", report["failing"], {**before, **now, **spent, **why}),
            (f"Finish only now: {len(report['added'])}, of them over {FLOOR_MS} ms and over {LEAN} times Lean",
             marked, {**before, **now, **lean}),
            ("Do not finish any more", report["lost"], {**before, **why, **merge}),
            ("Finish, but newly report a generated declaration as missing", report["missing"], {**now, **why})]:
        out += f"\n## {title}: {len(rows)}\n\n" + (table(rows, columns) if rows else "")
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
