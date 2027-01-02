#!/usr/bin/env python3
"""Dependency closures in the NDJSON format of lean4export (format 3.1.0), one file per declaration.

    python3 bench/export/closures.py build
    python3 bench/export/closures.py mathlib --out DIR --mathlib DIR
    python3 bench/export/closures.py core --out DIR

`build` runs bench/export/setup.sh (lean4export v4.35.0 into .build/lean4export) and compiles
bench/export/Closures.lean into the program .build/closures (a lake package that requires
lean4export). The other two commands run that program: ONE Lean process loads the modules once
and writes the closure of every selected declaration to OUT/<name>.ndjson through the `Export`
library of lean4export. This script then reads every file back, checks it and writes
OUT/manifest.json. The mathlib corpus is never written to: Lean only reads its .olean files.

mathlib  the public theorems of the 12 modules of bench/mathlib/benchmark.py, selected exactly
         as bench/mathlib/Benchmark.lean selects them: 1,139 theorems of Mathlib v4.35.0
core     the declarations of bench/export/core.txt: Lean core, chosen to cover the kernel rules

Every file holds the metadata line, then every constant the declaration uses directly or
indirectly, dependencies first, with the names, universe levels and expressions they refer to.
Nothing is restated.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLCHAIN = "leanprover/lean4:v4.35.0"
LEAN4EXPORT_COMMIT = "5a9a355dc6c5fd82b69058d433e2ae2e8dfbf8fe"
PACKAGE = "loeb-closures"
DECLARATIONS = ("axiom", "def", "thm", "opaque", "quot", "inductive")
EXPECTED_MATHLIB_THEOREMS = 1139
CORE_NAMES = HERE / "core.txt"


def mathlib_benchmark():
    """bench/mathlib/benchmark.py as a module: its module list is the selection of the corpus."""
    path = HERE.parent / "mathlib" / "benchmark.py"
    spec = importlib.util.spec_from_file_location("loeb_mathlib_benchmark", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Failure(Exception):
    pass


def run(cmd, **kwargs):
    print("$ " + " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, text=True, **kwargs)


def build(build_dir: Path) -> Path:
    """lean4export v4.35.0 and the closures program; both steps are incremental."""
    lean4export = build_dir / "lean4export"
    setup = run(["sh", HERE / "setup.sh", lean4export], capture_output=True)
    if setup.returncode != 0:
        raise Failure(f"setup.sh failed (exit {setup.returncode}):\n{setup.stdout}{setup.stderr}")
    head = run(["git", "-C", lean4export, "rev-parse", "HEAD"], capture_output=True).stdout.strip()
    if head != LEAN4EXPORT_COMMIT:
        raise Failure(f"lean4export is at {head}, not {LEAN4EXPORT_COMMIT}")
    package = build_dir / "closures"
    package.mkdir(parents=True, exist_ok=True)
    (package / "lakefile.toml").write_text(
        f'name = "{PACKAGE}"\n'
        'defaultTargets = ["closures"]\n\n'
        '[[require]]\nname = "lean4export"\npath = "../lean4export"\n\n'
        '[[lean_exe]]\nname = "closures"\nroot = "Closures"\nsupportInterpreter = true\n',
        encoding="utf-8")
    (package / "lean-toolchain").write_text(TOOLCHAIN + "\n", encoding="utf-8")
    shutil.copy(HERE / "Closures.lean", package / "Closures.lean")
    built = run(["elan", "run", TOOLCHAIN, "lake", "build"], cwd=package, capture_output=True)
    if built.returncode != 0:
        raise Failure(f"lake build failed (exit {built.returncode}):\n{built.stdout}{built.stderr}")
    return package / ".lake" / "build" / "bin" / "closures"


def lean_export_path(build_dir: Path) -> str:
    return str(build_dir / "lean4export" / ".lake" / "build" / "lib" / "lean")


def export(exe: Path, out: Path, modules: list[str], selection: str, lean_path: list[str]) -> list[dict]:
    """Run the closures program; return its entry lines (the summary line last). The directory is
    rebuilt: files of an earlier run do not stay."""
    out.mkdir(parents=True, exist_ok=True)
    for stale in out.glob("*.ndjson"):
        stale.unlink()
    (out / "manifest.json").unlink(missing_ok=True)
    env = {**os.environ, "LEAN_PATH": os.pathsep.join(lean_path)}
    proc = run(["elan", "run", TOOLCHAIN, exe, str(out), *modules, "--", selection],
               env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    entries = []
    for line in proc.stdout.splitlines():
        if line.startswith("{"):
            entries.append(json.loads(line))
        elif line.strip():
            print("  " + line, file=sys.stderr)
    if proc.returncode != 0 or not entries or "summary" not in entries[-1]:
        tail = (proc.stdout + proc.stderr)[-3000:]
        raise Failure(f"the closures program failed (exit {proc.returncode}):\n{tail}")
    for line in proc.stderr.splitlines()[-20:]:
        print("  " + line, file=sys.stderr)
    return entries


def name_table(lines):
    """Resolve the `in` lines of a file into dotted names by index, as Lean prints a name:
    components joined with `.`, a numeric component as its number."""
    names = {0: ""}
    for raw in lines:
        obj = json.loads(raw)
        if "in" not in obj:
            continue
        idx, pre = obj["in"], (obj.get("str") or obj.get("num"))["pre"]
        component = obj["str"]["str"] if "str" in obj else str(obj["num"]["i"])
        names[idx] = component if pre == 0 else names[pre] + "." + component
    return names


def inspect(path: Path, expected_last: str) -> dict:
    """Read one closure back: format, size, declaration counts and the last declaration."""
    with path.open("rb") as f:
        raw = f.read()
    lines = raw.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    info = {"bytes": len(raw), "lines": len(lines), "kinds": collections.Counter()}
    if not lines:
        raise Failure(f"{path}: empty")
    meta = json.loads(lines[0])
    if meta.get("meta", {}).get("format", {}).get("version") != "3.1.0":
        raise Failure(f"{path}: the first line is not the metadata of format 3.1.0")
    last, decl_kinds, objs = None, [], []
    for n, raw_line in enumerate(lines[1:], start=2):
        obj = json.loads(raw_line)
        kind = [k for k in obj if k in DECLARATIONS]
        if kind:
            decl_kinds.append(kind[0])
            objs.append(obj)
            if len(obj) != 1:
                raise Failure(f"{path}:{n}: a declaration line with extra keys {sorted(obj)}")
            info["kinds"][kind[0]] += 1
            last = obj[kind[0]] if kind[0] != "inductive" else obj["inductive"]["types"] + obj["inductive"]["ctors"] + obj["inductive"]["recs"]
        elif not ({"in", "il", "ie"} & set(obj)) or len(obj) != 2:
            raise Failure(f"{path}:{n}: not a primitive line: {sorted(obj)}")
    if last is None:
        raise Failure(f"{path}: no declaration")
    # The closure ends with its declaration. A recursor or constructor is part of the `inductive`
    # line of its block and a quotient constant of the block of four `quot` lines, so there the
    # name must be among those of the block.
    declared = last if isinstance(last, list) else [last]
    if not declared or "name" not in declared[0]:
        declared = []
    if decl_kinds and decl_kinds[-1] == "quot":
        for obj in reversed(objs):
            if "quot" not in obj:
                break
            declared.append(obj["quot"])
    names = name_table(lines)
    dotted = {names[d["name"]] for d in declared if isinstance(d, dict) and "name" in d}
    if expected_last not in dotted:
        raise Failure(f"{path}: the last declaration is {sorted(dotted)}, not {expected_last!r}")
    info["kinds"] = dict(info["kinds"])
    return info


def manifest(out: Path, entries: list[dict], summary: dict, extra: dict) -> dict:
    files, problems = [], []
    for entry in entries[:-1]:
        if entry["status"] != "written":
            problems.append(entry)
            continue
        path = Path(entry["file"])
        info = inspect(path, entry["name"])
        files.append({**entry, **info})
    sizes = sorted(files, key=lambda f: f["bytes"], reverse=True)
    return {
        "schema": "loeb-closures-manifest-1",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lean": TOOLCHAIN,
        "lean4export": LEAN4EXPORT_COMMIT,
        **extra,
        "import_ms": summary["import_ms"],
        "export_ms": summary["export_ms"],
        "totals": {
            "files": len(files),
            "bytes": sum(f["bytes"] for f in files),
            "lines": sum(f["lines"] for f in files),
            "declarations": sum(sum(f["kinds"].values()) for f in files),
            "kinds": dict(sum((collections.Counter(f["kinds"]) for f in files), collections.Counter())),
            "not_written": len(problems),
            "with_axioms": sum(1 for f in files if f.get("axioms")),
            "level_params": sum(1 for f in files if f.get("levelParams")),
        },
        "largest": [{"name": f["name"], "bytes": f["bytes"], "lines": f["lines"]} for f in sizes[:5]],
        "problems": problems,
        "files": files,
    }


def report(text: str, out: Path) -> None:
    print(text)
    print(f"manifest: {out / 'manifest.json'}")


def corpus_mathlib(args) -> int:
    bench = mathlib_benchmark()
    exe = build(args.build_dir)
    mathlib = args.mathlib.resolve()
    rev = bench.git_rev(mathlib)
    if rev != bench.MATHLIB_REV:
        raise Failure(f"Mathlib checkout is at {rev}, not {bench.MATHLIB_REV}")
    modules = list(bench.DEFAULT_MODULES)
    entries = export(exe, args.out, modules, "mathlib",
                     [lean_export_path(args.build_dir), *bench.lean_path(mathlib)])
    files = entries[:-1]
    written = [e for e in files if e["status"] == "written"]
    per_module = collections.Counter(e["module"] for e in written)
    data = manifest(args.out, entries, entries[-1]["summary"], {
        "corpus": "mathlib", "selection": "mathlib", "modules": modules,
        "mathlib": {"path": str(mathlib), "git_rev": rev}, "expected_theorems": EXPECTED_MATHLIB_THEOREMS,
        "per_module": dict(per_module)})
    (args.out / "manifest.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    t = data["totals"]
    report(f"Mathlib closures: {t['files']} files written (expected {EXPECTED_MATHLIB_THEOREMS}), "
           f"{t['bytes'] / 1e6:.1f} MB, {t['lines']} lines, {t['declarations']} declarations, "
           f"import {data['import_ms']} ms, export {data['export_ms']} ms; "
           f"{t['with_axioms']} use axioms, {t['level_params']} have universe parameters; "
           f"largest: " + ", ".join(f"{f['name']} {f['bytes'] / 1e3:.0f} kB" for f in data["largest"][:3]), args.out)
    for module, n in per_module.items():
        print(f"  {module}: {n}")
    for p in data["problems"]:
        print(f"  not written: {p['name']}: {p['status']}", file=sys.stderr)
    return 0 if t["files"] == EXPECTED_MATHLIB_THEOREMS and not data["problems"] else 1


def corpus_core(args) -> int:
    exe = build(args.build_dir)
    entries = export(exe, args.out, ["Lean"], f"names:{CORE_NAMES}",
                     [lean_export_path(args.build_dir)])
    data = manifest(args.out, entries, entries[-1]["summary"], {
        "corpus": "core", "selection": f"names:{CORE_NAMES.name}", "modules": ["Lean"]})
    (args.out / "manifest.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    t = data["totals"]
    report(f"Lean core closures: {t['files']} files written, {t['bytes'] / 1e6:.1f} MB, {t['lines']} lines, "
           f"{t['declarations']} declarations, import {data['import_ms']} ms, export {data['export_ms']} ms; "
           f"{t['with_axioms']} use axioms; declarations by kind: "
           + ", ".join(f"{k} {n}" for k, n in sorted(t["kinds"].items())), args.out)
    for category, n in collections.Counter(f["category"] for f in data["files"]).items():
        print(f"  {category or 'uncategorised'}: {n}")
    for p in data["problems"]:
        print(f"  not written: {p['name']}: {p['status']}", file=sys.stderr)
    return 0 if not data["problems"] else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--build-dir", type=Path, default=ROOT / ".build")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="fetch lean4export and compile the closures program")
    for name, helper in (("mathlib", "the 1,139 public theorems of the 12 benchmark modules"),
                         ("core", "the declarations of bench/export/core.txt")):
        p = sub.add_parser(name, help=helper)
        p.add_argument("--out", type=Path, default=ROOT / ".build" / "corpus" / name)
        if name == "mathlib":
            p.add_argument("--mathlib", type=Path, required=True, help="built Mathlib v4.35.0 checkout")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            print(f"closures program: {build(args.build_dir)}")
            return 0
        if args.command == "mathlib":
            return corpus_mathlib(args)
        return corpus_core(args)
    except Failure as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
