#!/usr/bin/env python3
"""Löb Mathlib compatibility benchmark.

bench/mathlib/Benchmark.lean exports the public theorems of built Mathlib modules
with Lean 4.35.0 and reference/Bundle.lean. This script assembles that Lean file,
checks every exported bundle with the Löb CLI, and writes a JSON report that keeps
export failures, checker passes, rejections and crashes apart. Every theorem name
is scanned once, nothing is restated, and only a bundle the checker accepted
counts as passed.

    python3 bench/mathlib/benchmark.py --mathlib PATH --loeb .build/loeb --output .build/report.json
    python3 bench/mathlib/benchmark.py --self-test --loeb .build/loeb

`--self-test` runs the focused checker tests only: two hand-written v2 bundles
that must pass, three that must be rejected without crashing, and a missing file
that must count as a crash rather than a rejection. The same tests run before
every benchmark and their result is part of the report.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPORTER = HERE.parents[1] / "reference" / "Bundle.lean"
LEAN_TOOLCHAIN = "leanprover/lean4:v4.35.0"
LEAN = ["elan", "run", LEAN_TOOLCHAIN, "lean"]
LIB = Path(".lake/build/lib/lean")
MATHLIB_REV = "56a005855ea17e0b0958f73ec801ae140b0a1679"
# Built in a Mathlib checkout that has the basics, and full of facts about the
# primitives the v2 bundle format has built in: logic, functions, Nat, Bool, List.
# Mathlib.Tactic.GCongr adds two theorems; one of them, `imp_mono`, already passes
# the v1 checker, so it shows at once whether the whole pipeline still works.
DEFAULT_MODULES = [
    "Mathlib.Basic.Logic.Basic",
    "Mathlib.Basic.ExistsUnique",
    "Mathlib.Logic.Function.Defs",
    "Mathlib.Logic.Function.Basic",
    "Mathlib.Logic.Function.Conjugate",
    "Mathlib.Logic.Relator",
    "Mathlib.Logic.Relation",
    "Mathlib.Logic.Pairwise",
    "Mathlib.Data.Nat.Basic",
    "Mathlib.Data.Bool.Basic",
    "Mathlib.Data.List.Basic",
    "Mathlib.Tactic.GCongr",
]

# case name, v2 bundle (None: no file), what the checker must report
SELF_TESTS = [
    ("identity_on_prop",
     "loeb 2\ndef idProp 0\nzero\nsort\nzero\nsort\npi\nzero\nsort\nvar 0\nlam\nend\n",
     "passed"),
    ("builtin_eq_refl",
     # ∀ (a : Prop), @Eq.{1} Prop a a, proved by fun a => @Eq.refl.{1} Prop a
     "loeb 2\ntheorem eqRefl 0\nzero\nsort\nzero\nsucc\nconst Eq 1\nzero\nsort\napp\nvar 0\napp\nvar 0\napp\npi\n"
     "zero\nsort\nzero\nsucc\nconst Eq.refl 1\nzero\nsort\napp\nvar 0\napp\nlam\nend\n",
     "passed"),
    ("type_mismatch",
     "loeb 2\ndef bad 0\nzero\nsort\nzero\nsort\npi\nzero\nsort\nzero\nsort\nlam\nend\n",
     "rejected"),
    ("constant_outside_whitelist",
     "loeb 2\ndef bad 0\nzero\nsort\nconst Nat.add 0\nend\n",
     "rejected"),
    ("unknown_opcode",
     "loeb 2\ndef bad 0\nzero\ngarbage\nend\n",
     "rejected"),
    ("missing_file", None, "crashed"),
]

REJECTION = re.compile(r": (?P<error>Error\.[A-Za-z0-9_.]+.*)$")
UNSAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]")
INVALID_HEADER = "bundle does not start with the `loeb 2` header"


def tail(text: str, limit: int = 500) -> str:
    return text[-limit:]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_rev(path: Path) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=30).stdout.strip() or None
    except (OSError, subprocess.TimeoutExpired):
        return None


def check(loeb: Path, bundle: Path, timeout: float) -> dict:
    """Run `loeb import` on one bundle and classify the outcome."""
    started = time.perf_counter()
    try:
        proc = subprocess.run([str(loeb), "import", str(bundle)], capture_output=True,
                              text=True, timeout=timeout, errors="replace")
    except subprocess.TimeoutExpired:
        return {"status": "crashed", "error": f"timeout after {timeout:g}s", "detail": "",
                "ms": round((time.perf_counter() - started) * 1000, 3)}
    ms = round((time.perf_counter() - started) * 1000, 3)
    code = proc.returncode
    if code == 0:
        return {"status": "passed", "error": None, "detail": "", "ms": ms}
    rejected = REJECTION.search(proc.stderr.strip().rsplit("\n", 1)[-1]) if code == 1 else None
    if rejected:
        return {"status": "rejected", "error": rejected.group("error"), "detail": "", "ms": ms}
    why = f"exit {code}" if code >= 0 else f"killed by signal {-code}"
    return {"status": "crashed", "error": why, "detail": tail(proc.stderr + proc.stdout), "ms": ms}


def run_self_test(loeb: Path, work: Path, timeout: float) -> list[dict]:
    results = []
    for name, text, expected in SELF_TESTS:
        path = work / f"selftest-{name}.proof"
        if text is not None:
            path.write_text(text, encoding="utf-8")
        outcome = check(loeb, path, timeout)
        results.append({"case": name, "expected": expected, "ok": outcome["status"] == expected, **outcome})
    return results


def lean_path(mathlib: Path) -> list[str]:
    """Lean's module search path: Mathlib first, then the packages next to it."""
    packages = mathlib / ".lake/packages"
    if not packages.is_dir():  # Mathlib as a dependency of another Lake project
        packages = mathlib.parent
    paths = [mathlib / LIB]
    paths += sorted(p / LIB for p in packages.iterdir() if p != mathlib and (p / LIB).is_dir())
    return [os.fspath(p) for p in paths]


def resolve_modules(mathlib: Path, modules: list[str]) -> tuple[list[str], dict[str, str]]:
    available, missing = [], {}
    for module in modules:
        olean = mathlib / LIB / (module.replace(".", os.sep) + ".olean")
        if olean.is_file():
            if module not in available:
                available.append(module)
        else:
            missing[module] = f"no {olean.relative_to(mathlib)}; build the module first"
    return available, missing


def assemble(work: Path, modules: list[str], limit: int) -> Path:
    """Imports, then reference/Bundle.lean, then bench/mathlib/Benchmark.lean."""
    imports = "".join(f"import {module}\n" for module in modules)
    parts = [imports, EXPORTER.read_text(encoding="utf-8"),
             f"def Loeb.Benchmark.modules : List String := {json.dumps(modules, ensure_ascii=False)}",
             f"def Loeb.Benchmark.limit : Nat := {limit}",
             (HERE / "Benchmark.lean").read_text(encoding="utf-8")]
    source = work / "LoebBenchmark.lean"
    source.write_text("\n".join(parts), encoding="utf-8")
    return source


def run_lean(source: Path, work: Path, env: dict[str, str], timeout: float) -> dict:
    env = {**os.environ, **env}
    started = time.perf_counter()
    try:
        proc = subprocess.run(LEAN + [source.name], cwd=work, env=env, capture_output=True,
                              text=True, timeout=timeout, errors="replace")
        code, out, err = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        code = None
        out = (exc.stdout or b"").decode(errors="replace")
        err = (exc.stderr or b"").decode(errors="replace")
        err += f"\nbenchmark: lean timed out after {timeout:g}s"
    return {"exit_code": code, "seconds": round(time.perf_counter() - started, 2),
            "stdout": tail(out, 2000), "stderr": tail(err, 2000)}


def check_exports(raw: dict, loeb: Path, work: Path, bundles: Path | None, timeout: float) -> list[dict]:
    """Turn Lean's export entries into report entries, checking every bundle."""
    theorems = []
    for item in raw["entries"]:
        entry = {
            "name": item["name"], "module": item["module"], "level_params": item["levelParams"],
            "axioms": item["axioms"],
            "export": {"status": item["status"], "ms": round(item["nanos"] / 1e6, 3), "error": item["error"]},
        }
        text = item["bundle"]
        if text is not None:
            label = UNSAFE_CHARS.sub("_", item["name"])[:160]
            path = (bundles or work) / f"{len(theorems):05d}-{label}.proof"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            entry["bundle"] = {"lines": text.count("\n"), "bytes": len(text.encode("utf-8"))}
            if bundles is not None:
                entry["bundle"]["path"] = os.fspath(path)
            entry["check"] = ({"status": "invalid", "error": INVALID_HEADER, "detail": "", "ms": 0.0}
                              if not text.startswith("loeb 2\n") else check(loeb, path, timeout))
        theorems.append(entry)
    return theorems


def summarize(theorems: list[dict], modules: list[str], self_test: list[dict]) -> dict:
    def count(rows: list[dict], status: str) -> int:
        return sum(1 for t in rows if t.get("check", {}).get("status") == status)

    exported = [t for t in theorems if t["export"]["status"] == "exported"]
    checked = [t for t in exported if t["check"]["status"] != "invalid"]
    per_module = {}
    for module in modules:
        rows = [t for t in theorems if t["module"] == module]
        per_module[module] = {
            "candidates": len(rows), "exported": sum(1 for t in rows if t["export"]["status"] == "exported"),
            **{s: count(rows, s) for s in ("passed", "rejected", "crashed")},
        }

    def reasons(status: str) -> dict:
        return dict(Counter(t["check"]["error"] for t in checked if t["check"]["status"] == status).most_common())

    return {
        "modules_scanned": len(modules),
        "candidates": len(theorems),
        "distinct_theorems": len({t["name"] for t in theorems}),
        "exported": len(exported),
        "export_failed": len(theorems) - len(exported),
        "checked": len(checked),
        "passed": count(checked, "passed"),
        "rejected": count(checked, "rejected"),
        "crashed": count(checked, "crashed"),
        "invalid": len(exported) - len(checked),
        "self_test_ok": all(case["ok"] for case in self_test),
        "export_ms": round(sum(t["export"]["ms"] for t in theorems), 1),
        "check_ms": round(sum(t["check"]["ms"] for t in checked), 1),
        "rejection_reasons": reasons("rejected"),
        "crash_reasons": reasons("crashed"),
        "export_errors": dict(Counter(t["export"]["error"] for t in theorems if t["export"]["error"]).most_common(20)),
        "per_module": per_module,
    }


def print_summary(report: dict, output: Path) -> None:
    s = report["summary"]
    print(f"Löb Mathlib benchmark: {s['modules_scanned']} modules, {s['distinct_theorems']} distinct theorems")
    print(f"  export: {s['exported']} exported, {s['export_failed']} failed")
    print(f"  check:  {s['passed']} passed, {s['rejected']} rejected, {s['crashed']} crashed"
          + (f", {s['invalid']} without a loeb 2 header" if s["invalid"] else ""))
    for reason, n in list(s["rejection_reasons"].items())[:8]:
        print(f"  rejected: {n:>4} {reason}")
    for reason, n in list(s["crash_reasons"].items())[:8]:
        print(f"  crashed:  {n:>4} {reason}")
    failed = [f"{case['case']} (expected {case['expected']}, got {case['status']})"
             for case in report["self_test"] if not case["ok"]]
    print(f"  self-test: {'ok' if not failed else 'FAILED ' + '; '.join(failed)}")
    for module, m in s["per_module"].items():
        print(f"  {module}: {m['candidates']} candidates, {m['exported']} exported, "
              f"{m['passed']} passed, {m['rejected']} rejected, {m['crashed']} crashed")
    passed = [t["name"] for t in report["theorems"] if t.get("check", {}).get("status") == "passed"]
    for name in passed[:40]:
        print(f"  passed: {name}")
    if len(passed) > 40:
        print(f"  ... and {len(passed) - 40} more in {output}")
    print(f"report: {output}")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mathlib", type=Path, help="Mathlib checkout with built .olean files")
    parser.add_argument("--loeb", type=Path, default=Path(".build/loeb"), help="Löb CLI (default: %(default)s)")
    parser.add_argument("--output", type=Path, default=Path(".build/report.json"), help="JSON report (default: %(default)s)")
    parser.add_argument("--modules", nargs="+", default=DEFAULT_MODULES, metavar="MODULE",
                        help="Mathlib modules to scan (default: %(default)s)")
    parser.add_argument("--limit-per-module", type=int, default=0, metavar="N",
                        help="scan at most N theorems per module, 0 for all (default: %(default)s)")
    parser.add_argument("--timeout", type=float, default=30.0, help="seconds per checker run (default: %(default)s)")
    parser.add_argument("--lean-timeout", type=float, default=900.0, help="seconds for the Lean export (default: %(default)s)")
    parser.add_argument("--self-test", action="store_true", help="only run the focused checker tests")
    parser.add_argument("--no-bundles", action="store_true", help="do not keep the exported .proof files")
    parser.add_argument("--keep-work", action="store_true", help="keep the temporary Lean file and export")
    return parser.parse_args(argv)


def write_report(output: Path, report: dict) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    loeb = Path(args.loeb).resolve()
    if not (loeb.is_file() and os.access(loeb, os.X_OK)):
        print(f"error: --loeb {loeb} is not an executable file", file=sys.stderr)
        return 2
    if not args.self_test and shutil.which(LEAN[0]) is None:
        print(f"error: `{LEAN[0]}` is not on PATH; it runs {LEAN_TOOLCHAIN}", file=sys.stderr)
        return 2
    work = Path(tempfile.mkdtemp(prefix="loeb-benchmark-"))
    try:
        self_test = run_self_test(loeb, work, args.timeout)
        if args.self_test:
            for case in self_test:
                print(f"{case['case']}: expected {case['expected']}, got {case['status']}"
                      + (f" ({case['error']})" if case["error"] else ""))
            return 0 if all(case["ok"] for case in self_test) else 1

        for path in (EXPORTER, HERE / "Benchmark.lean"):
            if not path.is_file():
                print(f"error: missing {path}", file=sys.stderr)
                return 2
        mathlib = args.mathlib.resolve() if args.mathlib else None
        if mathlib is None or not mathlib.is_dir():
            print(f"error: --mathlib {args.mathlib} is not a directory", file=sys.stderr)
            return 2
        if not all(m.startswith("Mathlib.") and all(p.isidentifier() for p in m.split(".")) for m in args.modules):
            print("error: expected Mathlib module names", file=sys.stderr)
            return 2
        if args.limit_per_module < 0:
            print("error: --limit-per-module must be at least 0", file=sys.stderr)
            return 2
        modules, missing = resolve_modules(mathlib, args.modules)
        for module, reason in missing.items():
            print(f"warning: skipping {module}: {reason}", file=sys.stderr)
        if not modules:
            print("error: no requested module is built", file=sys.stderr)
            return 2
        rev = git_rev(mathlib)
        if rev != MATHLIB_REV:
            print(f"warning: Mathlib checkout is at {rev}, not the pinned {MATHLIB_REV}", file=sys.stderr)

        source = assemble(work, modules, args.limit_per_module)
        export = work / "export.json"
        lean = run_lean(source, work, {
            "LEAN_PATH": os.pathsep.join(lean_path(mathlib)),
        }, args.lean_timeout)
        report: dict = {
            "schema": "loeb-benchmark-report-1",
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "lean": {"toolchain": LEAN_TOOLCHAIN, "source_sha256": sha256(source),
                     "module_path": lean_path(mathlib), "run": lean},
            "loeb": {"path": str(loeb), "sha256": sha256(loeb)},
            "mathlib": {"path": str(mathlib), "git_rev": rev, "expected_git_rev": MATHLIB_REV},
            "config": {"modules": modules, "skipped_modules": missing,
                       "limit_per_module": args.limit_per_module, "timeout_s": args.timeout},
            "self_test": self_test,
        }
        if lean["exit_code"] != 0 or not export.is_file():
            report.update(status="lean_failed", summary=None, theorems=[])
            write_report(args.output, report)
            print(f"error: Lean export failed (exit {lean['exit_code']}); see {args.output}", file=sys.stderr)
            print(tail(lean["stdout"] + lean["stderr"], 2000), file=sys.stderr)
            return 2

        raw = json.loads(export.read_text(encoding="utf-8"))
        bundles = None if args.no_bundles else args.output.with_name(args.output.stem + ".bundles")
        theorems = check_exports(raw, loeb, work, bundles, args.timeout)
        report["lean"].update(version=raw["lean"], modules=raw["modules"])
        report.update(status="ok", theorems=theorems, summary=summarize(theorems, modules, self_test))
        write_report(args.output, report)
        print_summary(report, args.output)
        s = report["summary"]
        return 0 if s["self_test_ok"] and not (s["crashed"] or s["invalid"]) else 1
    finally:
        if args.keep_work:
            print(f"work dir kept: {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
