#!/usr/bin/env python3
"""`loeb check FILE`, the command that users run, against `lean FILE`: time, instructions and memory.

    python3 bench/elab/speed_check.py try --loeb LOEB --mathlib MATHLIB --out DIR
    python3 bench/elab/speed_check.py measure --loeb LOEB --mathlib MATHLIB --out DIR      (quiet machine)
    python3 bench/elab/speed_check.py report --out DIR
    python3 bench/elab/speed_check.py reasons --before DIR --out DIR

`try` runs `loeb check` on every candidate. A file counts as accepted only if the exit status is 0 and
the output says `checked`. An accepted file is checked again without the code of Lean's compiled
tactics: if that fails, the file needs them. `measure` times the accepted files, from the start of the
program to its exit. Loeb and Lean run in turns and swap their order each time, after one run of each that is
not counted. The medians count. A file that takes over 4 s is measured once in each order. `report` prints the tables.
`reasons` counts what stops the files that are not accepted, for two binaries side by side. Lean runs on
every file that `loeb check` rejects with exit status 1: if Lean accepts it, the rejection is wrong.

The candidates are the small files of speed-check.json and the 180 library files that speed_sample.py
draws with a fixed seed, so the share that is accepted is that of a sample. The long files of speed.json
were chosen because `loeb-elab` finishes them; they are tried and counted apart.

Both programs get only the name of the file. For a file of Mathlib both also get the two options of Mathlib that
change the meaning of a file (`loeb check` does not read lakefile.lean); Lean runs without the linters of Mathlib,
and `loeb check` needs `--old` for a Mathlib from the cache. Without it, it checks the imports too.

In a Lake project like Mathlib, `loeb check` starts itself again for the file. Time, CPU and the peak of the resident
memory (with the pages of mapped files) include that process, but macOS counts the instructions of the first one
only, so they are missing there.

Use the build that is shipped, runtime/aot_build.sh loeb.main LOEB, with runtime/compiled beside it.
Every step keeps its results in DIR, so an interrupted run continues. Use a new one for each binary.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from compare import HERE, MATHLIB_OPTIONS, absolute
from speed import TOOLCHAIN, alternate, environment, medians
from speed_report import mean

LIMIT = 600  # seconds
LABELS = {"wall_s": "Wall", "cpu_s": "CPU", "resident": "Peak memory", "instructions": "Instructions"}


def candidates():
    small = json.loads((HERE / "speed-check.json").read_text())
    library = [json.loads((HERE / f).read_text())["modules"] for f in ("library-sample.json", "speed-sample.json")]
    chosen = json.loads((HERE / "speed.json").read_text())
    return {"small": small["plain"] + small["tactics"], "sample": sorted({m for ms in library for m in ms}),
            "long": chosen["long"] + chosen["long_tactics"]}


def accepted(code, output):
    return code == 0 and any(line.startswith("checked") for line in output.splitlines())


def reason(output):
    """(exit status, what stopped the check, line), without the names that differ from file to file."""
    found = re.match(r"exit (\d+): (.*)", output, re.S)
    if not found:
        return None, output, None
    code, text = int(found[1]), found[2]
    if at := re.match(r"\S+?\.lean:(\d+):\d+: (.*)", text, re.S):
        return code, re.sub(r"[`'][^`']*[`']", "…", at[2]), int(at[1])
    at = re.search(r" at (\d+):\d+$", text)
    what = re.sub(r" at \d+:\d+$", "", text.split("not supported yet: ", 1)[-1])
    # What a generated declaration lacks is the reason, not its name.
    what = re.sub(r"^missing .*?: unsupported: ", "", what)
    what = re.sub(r"^(registration of linter option|kernel admission of unsafe implementation:|simproc:|"
                  r"file runtime: declaration mismatch:) .*", lambda m: m[1].rstrip(":"), what)
    what = re.sub(r"^\(deterministic\) timeout.*", "heartbeat limit", what)
    return code, what, int(at[1]) if at else None


class Check:
    def __init__(self, args):
        self.args = args
        self.prefix = Path(subprocess.check_output([*TOOLCHAIN, "--print-prefix"], text=True).strip())
        self.env = {k: v for k, v in environment(args.mathlib).items() if k != "LOEB_RUNTIME_DIR"}

    def file(self, entry):
        if entry.endswith(".lean"):
            return (HERE / entry).resolve()
        root = self.args.mathlib if entry.startswith("Mathlib.") else self.prefix / "src/lean"
        return root / (entry.replace(".", "/") + ".lean")

    def programs(self, entry):
        options = MATHLIB_OPTIONS if entry.startswith("Mathlib.") else []
        ours = ["--old", *(x for o in options for x in ("-D", o.removeprefix("-D")))] if options else []
        file = str(self.file(entry))
        return {"loeb_check": [self.args.loeb, "check", *ours, file],
                "lean": [str(self.prefix / "bin/lean"), *options, file]}

    def once(self, entry, env):
        try:
            p = subprocess.run(self.programs(entry)["loeb_check"], capture_output=True, text=True, env=env, timeout=LIMIT)
        except subprocess.TimeoutExpired:
            return False, f"over {LIMIT} s"
        lines = (p.stderr + p.stdout).strip().splitlines() or [""]
        return accepted(p.returncode, p.stdout + p.stderr), f"exit {p.returncode}: {lines[-1]}".replace(str(self.prefix), "")[:300]

    def attempt(self, entry):
        saved = self.args.out / "tried" / f"{Path(entry).name}.json"
        if not saved.exists():
            start = time.monotonic()
            ok, last = self.once(entry, self.env)
            row = {"file": entry, "accepted": ok, "output": last, "seconds": round(time.monotonic() - start, 2)}
            if ok:
                with tempfile.TemporaryDirectory() as nothing:
                    row["tactics"] = not self.once(entry, {**self.env, "LOEB_RUNTIME_DIR": nothing})[0]
            elif reason(last)[0] == 1:
                p = subprocess.run(self.programs(entry)["lean"], capture_output=True, env=self.env)
                row["lean_accepts"] = p.returncode == 0
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_text(json.dumps(row, ensure_ascii=False) + "\n")
        return json.loads(saved.read_text())

    def measure(self, entry, seconds):
        saved = self.args.out / "measured" / f"{Path(entry).name}.json"
        if saved.exists():
            return
        load = os.getloadavg()
        samples, outputs = alternate(self.programs(entry), self.env, self.args.repeats if seconds < 4 else 2)
        codes = {k: runs[0]["exit"] for k, runs in samples.items()}
        if not accepted(codes["loeb_check"], outputs["loeb_check"]) or codes["lean"] != 0:
            raise SystemExit(f"{entry}: not accepted by both: {codes}")
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_text(json.dumps({"file": entry, "load": [load, os.getloadavg()], "finished": time.time(),
                                     "median": medians(samples), "samples": samples}) + "\n")


def ratio(row, k):
    """Loeb against Lean, or None where a second process hides what the command needs."""
    if k == "instructions" and row["file"].startswith("Mathlib."):
        return None
    return row["median"]["loeb_check"][k] / row["median"]["lean"][k]


def five(rows):
    """The numbers for the website, from measured rows with `group`, `plain` and `tactics`."""
    by = lambda r: ratio(r, "wall_s")
    tactics = sorted((r for r in rows if r["tactics"]), key=by)
    library = [r for r in rows if r["group"] == "sample" and not r["tactics"]]
    return {"small": next((r for r in rows if r.get("first")), None), "tactics_least": tactics[0] if tactics else None,
            "tactics_most": tactics[-1] if tactics else None, "library": library}


def table(rows):
    show = lambda values: f"{mean(values):.2f}" if (values := [v for v in values if v is not None]) else ""
    out = "| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | " + " | ".join(LABELS.values()) + " |\n"
    out += "| --- " * (3 + len(LABELS)) + "|\n"
    for r in sorted(rows, key=lambda r: ratio(r, "wall_s")):
        cell = lambda m: f"{m['wall_s']:.2f} s, {m['cpu_s']:.2f} s, {m['resident'] / 1e6:.0f} MB"
        out += (f"| {Path(r['file']).name} | {cell(r['median']['loeb_check'])} | {cell(r['median']['lean'])} | "
                + " | ".join(show([ratio(r, k)]) for k in LABELS) + " |\n")
    if len(rows) > 1:
        out += "| **Geometric mean** | | | " + " | ".join(show([ratio(r, k) for r in rows]) for k in LABELS) + " |\n"
    return out


def reasons(before, out):
    """What stops the files, the wrong rejections first."""
    groups, dirs = candidates(), (before, out)
    def read(d, entry):
        p = d / "tried" / f"{Path(entry).name}.json"
        return json.loads(p.read_text()) if p.exists() else None
    tried = {e: [read(d, e) for d in dirs] for es in groups.values() for e in es}
    names = [d.parent.name for d in dirs]
    text = f"| Files | Accepted on {names[0]} | Accepted on {names[1]} |\n| --- | --- | --- |\n"
    for g, es in groups.items():
        n = [[t["accepted"] for e in es if (t := tried[e][i])] for i in (0, 1)]
        text += f"| {g} | " + " | ".join(f"{sum(x)} of {len(x)}" for x in n) + " |\n"
    rows = {}
    for g in ("sample", "small", "long"):
        for e in groups[g]:
            for i, t in enumerate(tried[e]):
                if t and not t["accepted"]:
                    code, what, line = reason(t["output"])
                    wrong = bool(t.get("lean_accepts"))
                    row = rows.setdefault((code, wrong, what), {"n": {(h, j): 0 for h in groups for j in (0, 1)}, "at": {}})
                    row["n"][g, i] += 1
                    row["at"].setdefault(i, f"{Path(e).name}:{line}" if line else Path(e).name)
    order = lambda item: (not item[0][1], item[0][0] != 1, -item[1]["n"]["sample", 1], -sum(item[1]["n"].values()), item[0][2])
    text += f"\n| Reason | Exit | Sample {names[0]} | Sample {names[1]} | Other files {names[0]} | Other files {names[1]} | Example |\n"
    text += "| --- " * 7 + "|\n"
    for (code, wrong, what), row in sorted(rows.items(), key=order):
        n, label = row["n"], f"{'**Wrong rejection:** ' if wrong else ''}{what}".replace("|", "\\|").replace("\n", " ")
        cells = [n["sample", 0], n["sample", 1], *(n["small", i] + n["long", i] for i in (0, 1))]
        text += f"| {label} | {code} | " + " | ".join(map(str, cells)) + f" | {row['at'].get(1, row['at'].get(0))} |\n"
    text += f"\n## The files\n\n| File | {names[0]} | {names[1]} |\n| --- | --- | --- |\n"
    for g in groups:
        for e in groups[g]:
            cell = lambda t: "" if t is None else "accepted" if t["accepted"] else "{1}, line {2}".format(*reason(t["output"]))
            text += f"| {Path(e).name} | " + " | ".join(cell(t).replace("|", "\\|").replace("\n", " ") for t in tried[e]) + " |\n"
    return text


def report(out):
    groups, small = candidates(), json.loads((HERE / "speed-check.json").read_text())
    read = lambda kind, entry: json.loads(p.read_text()) if (p := out / kind / f"{Path(entry).name}.json").exists() else None
    tried = {g: [r for e in es if (r := read("tried", e))] for g, es in groups.items()}
    rows = [{**t, **m, "group": g, "first": t["file"] == small["plain"][0]}
            for g, ts in tried.items() for t in ts if t["accepted"] and (m := read("measured", t["file"]))]
    n, text = five(rows), "# `loeb check` against `lean`, ratio of the wall time\n\n"
    line = lambda r: "not measured" if r is None else f"{ratio(r, 'wall_s'):.2f} ({Path(r['file']).name}, CPU {ratio(r, 'cpu_s'):.2f})"
    text += f"- A, a small plain file: {line(n['small'])}\n- B, compiled tactics, least: {line(n['tactics_least'])}\n"
    text += f"- C, compiled tactics, most: {line(n['tactics_most'])}\n"
    if n["library"]:
        text += f"- D, library files without compiled tactics, geometric mean: {mean([ratio(r, 'wall_s') for r in n['library']]):.2f}\n"
    text += f"- E, number of these files: {len(n['library'])}\n\n"
    for g, ts in tried.items():
        text += f"Accepted, {g}: {sum(t['accepted'] for t in ts)} of {len(ts)} tried ({len(groups[g])} candidates).\n"
    for title, keep in [("Small files", lambda r: r["group"] == "small" and not r["tactics"]),
                        ("Files with compiled tactics", lambda r: r["tactics"]),
                        ("Library files of the sample, without compiled tactics", lambda r: r["group"] == "sample" and not r["tactics"]),
                        ("Long library files, without compiled tactics", lambda r: r["group"] == "long" and not r["tactics"])]:
        if some := [r for r in rows if keep(r)]:
            text += f"\n## {title}\n\n{table(some)}"
    text += "\n## Not accepted by `loeb check`\n\n| File | Output |\n| --- | --- |\n"
    for ts in tried.values():
        for t in ts:
            if not t["accepted"]:
                text += f"| {t['file']} | {t['output'].replace('|', chr(92) + '|')} |\n"
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("try", "measure", "report", "reasons"))
    ap.add_argument("--loeb", type=lambda s: str(Path(s).resolve()))
    ap.add_argument("--mathlib", type=absolute)
    ap.add_argument("--out", required=True, type=lambda s: Path(s).resolve())
    ap.add_argument("--group", choices=("small", "sample", "long"), action="append", help="all when left out")
    ap.add_argument("--before", type=lambda s: Path(s).resolve(), help="for reasons: DIR of the older binary")
    ap.add_argument("--jobs", type=int, default=4, help="for try")
    ap.add_argument("--repeats", type=int, default=6, help="for measure; an even number runs both orders equally often")
    args = ap.parse_args()
    if args.action == "report":
        print(report(args.out), end="")
        return
    if args.action == "reasons":
        print(reasons(args.before or args.out, args.out), end="")
        return
    if not args.loeb or not args.mathlib or args.repeats % 2:
        ap.error("needs --loeb, --mathlib and an even number of repeats")
    check, entries = Check(args), [e for g, es in candidates().items() if g in (args.group or [g]) for e in es]
    with ThreadPoolExecutor(args.jobs) as pool:
        tried = list(pool.map(check.attempt, entries))
    print(f"{sum(t['accepted'] for t in tried)} of {len(tried)} accepted", flush=True)
    if args.action == "measure":
        # Short files first: an interrupted run then has most of them.
        for t in sorted((t for t in tried if t["accepted"]), key=lambda t: t["seconds"]):
            check.measure(t["file"], t["seconds"])


if __name__ == "__main__":
    main()
