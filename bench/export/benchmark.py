#!/usr/bin/env python3
"""Löb benchmark on dependency closures in the lean4export NDJSON format, with Lean's kernel as the oracle.

    python3 bench/export/closures.py mathlib --out .build/corpus/mathlib --mathlib DIR
    python3 bench/export/benchmark.py --corpus .build/corpus/mathlib --loeb .build/loeb
    python3 bench/export/benchmark.py --self-test [--loeb .build/loeb]

Every *.ndjson file of the corpus goes through `loeb import FILE` (one process per file, with a
time limit, in parallel) and through bench/export/Replay.lean, which gives every declaration to
the kernel of Lean 4.35.0. The report keeps the outcomes apart: accepted, rejected (with the
`Error.X` and the declaration Löb names), timeouts, crashes, the wall time and peak memory of
each run, and the verdict of the oracle. With --nanoda BIN a third checker reads every file too.

`--self-test` runs the hand-written files of bench/export/selftest through both checkers and
checks the expected verdict of each. The same cases run before every benchmark.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLCHAIN = "leanprover/lean4:v4.35.0"
REPLAY = HERE / "Replay.lean"
SELFTEST_DIR = HERE / "selftest"
LEAN = ["elan", "run", TOOLCHAIN, "lean"]

ERROR = re.compile(r"Error\.([A-Za-z0-9_]+)")
# Löb is stricter than the kernel on purpose: an axiom other than propext, Classical.choice and
# Quot.sound, a constant that the kernel knows by name and that is not Lean's own declaration,
# and an unsafe or partial declaration are refused by policy. The kernel accepting such a file
# is not a verdict difference: it is the class `policy`.
POLICY_ERRORS = ("Error.AxiomNotAllowed", "Error.PrimitiveMismatch", "Error.Unsupported")
VERDICT = re.compile(r"^(accept|reject: ?(?P<reason>.*))$")

# file in bench/export/selftest, what Lean's kernel does, what Löb must do, the error code Löb must
# print (None: any). An axiom other than propext, Classical.choice or Quot.sound is rejected by
# Löb's axiom policy before anything after it in the file is read.
SELF_TESTS = [
    ("axiom_and_theorem.ndjson", "accept", "rejected", "Error.AxiomNotAllowed"),
    ("def_identity.ndjson", "accept", "accepted", None),
    ("nat_rec.ndjson", "accept", "accepted", None),
    ("theorem_type_not_prop.ndjson", "reject", "rejected", None),
    ("unbound_variable.ndjson", "reject", "rejected", None),
    ("type_mismatch.ndjson", "reject", "rejected", None),
    ("forward_reference.ndjson", "reject", "rejected", None),
    ("duplicate_name.ndjson", "reject", "rejected", "Error.AxiomNotAllowed"),
    ("not_json.ndjson", "reject", "rejected", "Error.BadFormat"),
    ("nat_rec_bad_k.ndjson", "reject", "rejected", None),
    ("nat_rec_bad_rule.ndjson", "reject", "rejected", None),
    ("nat_rec_bad_num_indices.ndjson", "reject", "rejected", None),
    ("missing_file.ndjson", None, "crashed", None),
]


class HarnessError(RuntimeError):
    """The harness itself failed (no oracle, no checker): never a verdict."""


def tail(text: str, limit: int = 500) -> str:
    return text[-limit:]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_timed(cmd, env=None, timeout: float = 60.0) -> dict:
    """Run `cmd` to the end: exit code, output, wall time and the peak RSS of the process
    (ru_maxrss of the child, from wait4). A process killed by the time limit has `timed_out`."""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        proc = subprocess.Popen(cmd, stdout=out, stderr=err, stdin=subprocess.DEVNULL, env=env)
        timed_out = []

        def kill():
            timed_out.append(True)
            try:
                proc.kill()
            except OSError:
                pass  # it exited between the timer firing and the kill

        timer = threading.Timer(timeout, kill)
        timer.start()
        started = time.perf_counter()
        try:
            _, status, usage = os.wait4(proc.pid, 0)
        finally:
            timer.cancel()
        ms = round((time.perf_counter() - started) * 1000, 1)
        proc.returncode = os.waitstatus_to_exitcode(status)
        out.seek(0)
        err.seek(0)
        rss = usage.ru_maxrss / 1024 if platform.system() == "Darwin" else usage.ru_maxrss
        return {"code": proc.returncode, "stdout": out.read().decode(errors="replace"),
                "stderr": err.read().decode(errors="replace"), "ms": ms, "maxrss_kb": round(rss),
                "timed_out": bool(timed_out)}


# --------------------------------------------------------------------------- Löb

def run_loeb(loeb: str, path: Path, timeout: float) -> dict:
    """`loeb import FILE`: accepted, rejected (error code, declaration), timeout or crashed."""
    r = run_timed([loeb, "import", str(path)], timeout=timeout)
    result = {"ms": r["ms"], "maxrss_kb": r["maxrss_kb"]}
    if r["timed_out"]:
        return {**result, "status": "timeout", "error": f"timeout after {timeout:g}s", "decl": None, "detail": ""}
    if r["code"] == 0 and r["stdout"].startswith("checked:"):
        return {**result, "status": "accepted", "error": None, "decl": None, "detail": ""}
    lines = r["stderr"].strip().split("\n") if r["stderr"].strip() else []
    found = ERROR.search(lines[0]) if lines and r["code"] == 1 else None
    if found:
        # The CLI names the failing declaration on the second line of stderr.
        decl = lines[1].strip() if len(lines) > 1 and lines[1].strip() else None
        return {**result, "status": "rejected", "error": "Error." + found.group(1), "decl": decl,
                "detail": tail(r["stderr"], 300)}
    why = f"exit {r['code']}" if r["code"] >= 0 else f"killed by signal {-r['code']}"
    return {**result, "status": "crashed", "error": why, "decl": None, "detail": tail(r["stderr"] + r["stdout"])}


# --------------------------------------------------------------------------- Lean

def lean4export_lib(build_dir: Path) -> Path:
    return build_dir / "lean4export" / ".lake" / "build" / "lib" / "lean"


def oracle_command(paths, build_dir: Path) -> tuple[list[str], dict]:
    lib = lean4export_lib(build_dir)
    if not (lib / "Export").is_dir() and not (lib / "Export.olean").is_file():
        raise HarnessError(f"{lib} has no lean4export: run `python3 bench/export/closures.py build`")
    return [*LEAN, "--run", str(REPLAY), *map(str, paths)], {**os.environ, "LEAN_PATH": str(lib)}


def parse_verdict_line(line: str, multi: bool) -> tuple[str | None, str]:
    """`(path, verdict)` from one output line of the oracle; the path is None for a single file."""
    if multi:
        path, _, line = line.partition(": ")
        if not _:
            return None, line
        return path, line
    return None, line


def run_oracle_chunk(cmd, env, timeout: float, paths) -> dict | None:
    r = run_timed(cmd, env=env, timeout=timeout)
    if r["timed_out"]:
        return None
    lines = r["stdout"].splitlines()
    # One verdict line per path; anything else (a compile error, a crash) is not a verdict.
    verdicts = [parse_verdict_line(line, len(paths) > 1)[1] for line in lines]
    if r["code"] not in (0, 1) or len(lines) != len(paths) or not all(VERDICT.match(v) for v in verdicts):
        raise HarnessError(f"the oracle did not run (exit {r['code']}):\n{tail(r['stdout'] + r['stderr'], 2000)}")
    return {"lines": lines, "ms": r["ms"], "maxrss_kb": r["maxrss_kb"]}


def run_oracle(paths, build_dir: Path, timeout: float = 600.0, procs: int = 4, chunk: int = 1) -> tuple[dict, list]:
    """Verdict of Lean's kernel on every path: {path: {verdict, reason, ms, maxrss_kb}}.

    One Lean process per chunk of paths; a chunk that times out or dies is split and run again,
    down to single files. A single file without a verdict is an infrastructure error for it."""
    paths = [Path(p) for p in paths]
    results, infra = {}, []
    chunks = [paths[i:i + chunk] for i in range(0, len(paths), chunk)]

    def work(group):
        cmd, env = oracle_command(group, build_dir)
        return group, run_oracle_chunk(cmd, env, timeout, group)

    with cf.ThreadPoolExecutor(procs) as ex:
        futures = {ex.submit(work, c): c for c in chunks}
        while futures:
            done, _ = cf.wait(list(futures), return_when=cf.FIRST_COMPLETED)
            for f in done:
                group = futures.pop(f)
                _, out = f.result()  # propagates HarnessError
                if out:
                    multi = len(group) > 1
                    for line in out["lines"]:
                        path, verdict = parse_verdict_line(line, multi)
                        if path is None:
                            path = str(group[0])
                        results[path] = {"verdict": "accept" if verdict == "accept" else "reject",
                                         "reason": None if verdict == "accept" else verdict.removeprefix("reject: "),
                                         "ms": out["ms"] if not multi else None,
                                         "maxrss_kb": out["maxrss_kb"] if not multi else None}
                missing = [p for p in group if str(p) not in results]
                if not missing:
                    continue
                if len(group) == 1:
                    infra.append({"path": str(missing[0]), "reason": f"the oracle gave no verdict within {timeout:g}s"})
                    continue
                half = (len(missing) + 1) // 2
                for part in (missing[:half], missing[half:]):
                    if part:
                        futures[ex.submit(work, part)] = part
    return results, infra


# --------------------------------------------------------------------------- nanoda

NANODA_CONFIG = {"permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
                 "unpermitted_axiom_hard_error": False, "nat_extension": True, "string_extension": True,
                 "print_axioms": False, "num_threads": 1}


def run_nanoda(nanoda: str, path: Path, timeout: float, tmp: Path) -> dict:
    """nanoda_lib's verdict: accepted when it exits with 0, rejected with its first message otherwise."""
    # One configuration file per call: the workers run at the same time.
    with tempfile.NamedTemporaryFile("w", prefix="nanoda-", suffix=".json", dir=tmp, delete=False) as config:
        config.write(json.dumps({**NANODA_CONFIG, "export_file_path": str(path)}))
    try:
        r = run_timed([nanoda, config.name], timeout=timeout)
    finally:
        os.unlink(config.name)
    if r["timed_out"]:
        return {"status": "timeout", "detail": "", "ms": r["ms"], "maxrss_kb": r["maxrss_kb"]}
    if r["code"] == 0:
        return {"status": "accepted", "detail": "", "ms": r["ms"], "maxrss_kb": r["maxrss_kb"]}
    text = (r["stderr"] + r["stdout"]).strip().split("\n")
    return {"status": "rejected", "detail": text[0][:300] if text else f"exit {r['code']}",
            "ms": r["ms"], "maxrss_kb": r["maxrss_kb"]}


# --------------------------------------------------------------------------- corpus and self-test

def load_corpus(corpus: Path, limit: int = 0) -> list[dict]:
    """The *.ndjson files of a corpus directory, with what its manifest.json knows about them."""
    manifest_path = corpus / "manifest.json"
    known = {}
    if manifest_path.is_file():
        for entry in json.loads(manifest_path.read_text(encoding="utf-8")).get("files", []):
            known[Path(entry["file"]).name] = entry
    files = []
    for path in sorted(corpus.glob("*.ndjson")):
        entry = {"name": path.stem, "path": str(path), "bytes": path.stat().st_size, **{
            k: v for k, v in known.get(path.name, {}).items() if k in ("module", "category", "axioms", "levelParams")}}
        files.append(entry)
    return files[:limit] if limit else files


def self_test(loeb: str | None, build_dir: Path, nanoda: str | None, timeout: float, tmp: Path) -> list[dict]:
    """Run the hand-written cases through the oracle (and Löb and nanoda when given)."""
    paths = [SELFTEST_DIR / name for name, *_ in SELF_TESTS if (SELFTEST_DIR / name).is_file()]
    oracle, infra = run_oracle(paths, build_dir, timeout, procs=1, chunk=len(paths))
    if infra:
        raise HarnessError(f"the oracle gave no verdict on the self-test: {infra}")
    cases = []
    for name, lean_expected, loeb_expected, error in SELF_TESTS:
        path = SELFTEST_DIR / name
        lean = oracle.get(str(path))
        loeb_result = run_loeb(loeb, path, timeout) if loeb else None
        ok = lean is not None and lean["verdict"] == ("accept" if lean_expected == "accept" else "reject") \
            if lean_expected is not None else lean is None
        if loeb_result is not None:
            ok = ok and loeb_result["status"] == loeb_expected \
                and (not error or loeb_result["status"] != "rejected" or loeb_result["error"] == error)
        nanoda_result = run_nanoda(nanoda, path, timeout, tmp) if nanoda and path.is_file() else None
        cases.append({"case": name, "lean_expected": lean_expected, "loeb_expected": loeb_expected,
                      "lean": lean, "loeb": loeb_result, "nanoda": nanoda_result, "ok": bool(ok)})
    return cases


def classify(loeb: dict | None, lean: dict | None) -> str:
    """both-accept, both-reject, LOEB-ONLY-ACCEPT, LEAN-ONLY-ACCEPT, policy (Lean accepts, Löb
    refuses by its axiom policy), crash, or no-verdict."""
    if loeb is None or lean is None:
        return "no-verdict"
    if loeb["status"] in ("timeout", "crashed"):
        return "crash"
    if loeb["status"] == "accepted" and lean["verdict"] == "accept":
        return "both-accept"
    if loeb["status"] == "accepted":
        return "LOEB-ONLY-ACCEPT"
    if lean["verdict"] == "accept":
        return "policy" if loeb["error"] in POLICY_ERRORS else "LEAN-ONLY-ACCEPT"
    return "both-reject"


# --------------------------------------------------------------------------- main

def summarize(files: list[dict], selftest: list[dict], has_oracle: bool, has_loeb: bool) -> dict:
    def count(pred):
        return sum(1 for f in files if pred(f))

    loeb_rows = [f for f in files if f.get("loeb")]
    lean_rows = [f for f in files if f.get("oracle")]
    rejected = [f for f in loeb_rows if f["loeb"]["status"] == "rejected"]
    by_error = collections.Counter(f["loeb"]["error"] for f in rejected)
    by_decl = collections.Counter(f["loeb"]["decl"] or "?" for f in rejected)
    crashes = [f for f in loeb_rows if f["loeb"]["status"] in ("crashed", "timeout")]
    crash_reasons = collections.Counter(f["loeb"]["error"] for f in crashes)
    by_module = {}
    for module in sorted({f.get("module", "") for f in files}):
        rows = [f for f in files if f.get("module", "") == module]
        by_module[module] = {
            "scanned": len(rows),
            **{s: sum(1 for f in rows if (f.get("loeb") or {}).get("status") == s) for s in ("accepted", "rejected")},
            "crashes": sum(1 for f in rows if (f.get("loeb") or {}).get("status") in ("crashed", "timeout")),
            "lean_accept": sum(1 for f in rows if (f.get("oracle") or {}).get("verdict") == "accept"),
        }
    classes = collections.Counter(classify(f["loeb"], f["oracle"]) for f in files if f.get("loeb") and f.get("oracle"))

    def stats(rows, key):
        values = sorted((key(r), r["name"]) for r in rows)
        return {"total_ms": round(sum(v for v, _ in values), 1),
                "mean_ms": round(sum(v for v, _ in values) / len(values), 1) if values else 0,
                "max_ms": values[-1][0] if values else 0, "max_file": values[-1][1] if values else None}

    return {
        "scanned": len(files),
        "exported_by_lean": sum(1 for f in lean_rows if f["oracle"]["verdict"] == "accept") if has_oracle else len(files),
        "accepted": count(lambda f: (f.get("loeb") or {}).get("status") == "accepted"),
        "rejected": len(rejected),
        "crashes": len(crashes),
        "timeouts": count(lambda f: (f.get("loeb") or {}).get("status") == "timeout"),
        "rejections_by_error": dict(by_error.most_common()),
        "rejections_by_decl": dict(by_decl.most_common(15)),
        "crash_reasons": dict(crash_reasons.most_common()),
        "by_module": by_module,
        "classes": dict(classes),
        "self_test_ok": all(c["ok"] for c in selftest),
        "axioms": {
            "files_with_axioms": sum(1 for f in files if f.get("axioms")),
            "axioms_used": dict(collections.Counter(a for f in files for a in (f.get("axioms") or [])).most_common()),
        },
        "loeb_time": stats(loeb_rows, lambda r: r["loeb"]["ms"]) if loeb_rows else None,
        "loeb_memory": {
            "max_kb": max((f["loeb"]["maxrss_kb"] for f in loeb_rows), default=0),
            "max_file": max(loeb_rows, key=lambda f: f["loeb"]["maxrss_kb"])["name"] if loeb_rows else None,
            "mean_kb": round(sum(f["loeb"]["maxrss_kb"] for f in loeb_rows) / len(loeb_rows)) if loeb_rows else 0,
        },
        "oracle_time": {"total_ms": round(sum(f["oracle"]["ms"] or 0 for f in lean_rows), 1),
                        "max_ms": max((f["oracle"]["ms"] or 0 for f in lean_rows), default=0),
                        "max_file": max(lean_rows, key=lambda f: f["oracle"]["ms"] or 0)["name"] if lean_rows else None,
                        "mean_ms": round(sum(f["oracle"]["ms"] or 0 for f in lean_rows) / len(lean_rows), 1) if lean_rows else 0},
        "oracle_memory": {"max_kb": max((f["oracle"]["maxrss_kb"] or 0 for f in lean_rows), default=0)},
    }


def print_summary(report: dict) -> None:
    s = report["summary"]
    print(f"Löb benchmark on {report['corpus']['dir']}: {s['scanned']} files")
    print(f"  Scanned            {s['scanned']}")
    print(f"  Exported by Lean   {s['exported_by_lean']}")
    print(f"  Accepted           {s['accepted']}" + ("" if report["loeb"] else "   (no --loeb: not run)"))
    print(f"  Rejected           {s['rejected']}")
    print(f"  Crashes            {s['crashes']}" + (f"  ({s['timeouts']} timeouts)" if s["timeouts"] else ""))
    for error, n in list(s["rejections_by_error"].items())[:10]:
        print(f"  rejected: {n:>5} {error}")
    for decl, n in list(s["rejections_by_decl"].items())[:8]:
        print(f"  rejected at: {n:>4} {decl}")
    for reason, n in list(s["crash_reasons"].items())[:5]:
        print(f"  crashed:  {n:>5} {reason}")
    if report["oracle"] and report["loeb"]:
        print(f"  Lean's kernel: {s['classes'].get('both-accept', 0)} accepted by both, "
              f"{s['classes'].get('both-reject', 0)} rejected by both, "
              f"{s['classes'].get('LOEB-ONLY-ACCEPT', 0)} accepted by Löb only, "
              f"{s['classes'].get('LEAN-ONLY-ACCEPT', 0)} accepted by Lean only, "
              f"{s['classes'].get('policy', 0)} refused by Löb's axiom policy")
    if s["loeb_time"]:
        print(f"  Löb time: total {s['loeb_time']['total_ms'] / 1000:.1f} s, mean {s['loeb_time']['mean_ms']:.0f} ms, "
              f"max {s['loeb_time']['max_ms']:.0f} ms ({s['loeb_time']['max_file']}); "
              f"peak memory max {s['loeb_memory']['max_kb'] / 1024:.0f} MB ({s['loeb_memory']['max_file']})")
    if report["oracle"]:
        print(f"  Lean time: total {s['oracle_time']['total_ms'] / 1000:.1f} s, mean {s['oracle_time']['mean_ms']:.0f} ms, "
              f"max {s['oracle_time']['max_ms']:.0f} ms ({s['oracle_time']['max_file']}); "
              f"peak memory max {s['oracle_memory']['max_kb'] / 1024:.0f} MB")
    failed = [c for c in report["self_test"] if not c["ok"]]
    print(f"  self-test: {'ok' if not failed else 'FAILED'}"
          + "".join(f"\n    {c['case']}: expected lean={c['lean_expected']} loeb={c['loeb_expected']}, "
                    f"got lean={c['lean']} loeb={c['loeb']}" for c in failed))
    if any(f.get("nanoda") for f in report["files"]):
        nc = collections.Counter((f["class"], f["nanoda"]["status"]) for f in report["files"] if f.get("nanoda"))
        print("  nanoda (class x nanoda): " + ", ".join(f"{k[0]}/{k[1]} {v}" for k, v in sorted(nc.items())))
    if len(s["by_module"]) > 1:
        for module, m in s["by_module"].items():
            print(f"  {module}: {m['scanned']} scanned, {m['lean_accept']} accepted by Lean, "
                  f"{m['accepted']} accepted, {m['rejected']} rejected, {m['crashes']} crashes")
    print(f"report: {report['path']}")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", type=Path, help="directory of *.ndjson closures (closures.py wrote it)")
    parser.add_argument("--loeb", type=Path, help="Löb CLI; without it only the oracle runs")
    parser.add_argument("--nanoda", type=Path, help="nanoda_bin, a third opinion")
    parser.add_argument("--output", type=Path, default=ROOT / ".build" / "export-report.json")
    parser.add_argument("--build-dir", type=Path, default=ROOT / ".build", help="where setup.sh put lean4export")
    parser.add_argument("--limit", type=int, default=0, help="only the first N files (0 = all)")
    parser.add_argument("--timeout", type=float, default=60.0, help="seconds per `loeb import` (default: %(default)s)")
    parser.add_argument("--oracle-timeout", type=float, default=600.0, help="seconds per Lean process")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4), help="parallel Löb processes")
    parser.add_argument("--lean-procs", type=int, default=4, help="parallel Lean processes")
    parser.add_argument("--lean-chunk", type=int, default=1, help="files per Lean process (1 times each file)")
    parser.add_argument("--no-oracle", action="store_true", help="do not run Lean's kernel")
    parser.add_argument("--self-test", action="store_true", help="only run the hand-written cases")
    args = parser.parse_args(argv)
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    tmp = Path(tempfile.mkdtemp(prefix="loeb-export-benchmark-"))
    loeb = str(args.loeb.resolve()) if args.loeb else None
    if loeb and not (os.path.isfile(loeb) and os.access(loeb, os.X_OK)):
        print(f"error: --loeb {loeb} is not an executable file", file=sys.stderr)
        return 2
    nanoda = str(args.nanoda.resolve()) if args.nanoda else None
    started = time.time()
    try:
        selftest = self_test(loeb, args.build_dir, nanoda, args.timeout, tmp)
        if args.self_test:
            for c in selftest:
                print(f"{c['case']}: lean {c['lean_expected']}, loeb {c['loeb_expected']}: "
                      f"{'ok' if c['ok'] else 'FAILED'}")
                if not c["ok"]:
                    print(f"    lean={c['lean']} loeb={c['loeb']}")
            return 0 if all(c["ok"] for c in selftest) else 1
        if not args.corpus:
            print("error: --corpus DIR or --self-test", file=sys.stderr)
            return 2
        files = load_corpus(args.corpus, args.limit)
        if not files:
            print(f"error: no *.ndjson files in {args.corpus}", file=sys.stderr)
            return 2
        if loeb:
            with cf.ThreadPoolExecutor(args.workers) as ex:
                for f, r in zip(files, ex.map(lambda f: run_loeb(loeb, Path(f["path"]), args.timeout), files)):
                    f["loeb"] = r
        if not args.no_oracle:
            verdicts, infra = run_oracle([f["path"] for f in files], args.build_dir, args.oracle_timeout,
                                         args.lean_procs, chunk=args.lean_chunk)
            for f in files:
                f["oracle"] = verdicts.get(f["path"])
                if f["oracle"] is None:
                    f["infra"] = infra
            if infra:
                print(f"warning: {len(infra)} file(s) without an oracle verdict: {infra[:3]}", file=sys.stderr)
        if nanoda:
            with cf.ThreadPoolExecutor(args.workers) as ex:
                for f, r in zip(files, ex.map(lambda f: run_nanoda(nanoda, Path(f["path"]), args.timeout, tmp), files)):
                    f["nanoda"] = r
        for f in files:
            f["class"] = classify(f.get("loeb"), f.get("oracle"))
        summary = summarize(files, selftest, not args.no_oracle, bool(loeb))
        report = {
            "schema": "loeb-export-benchmark-report-1",
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "path": str(args.output),
            "loeb": {"path": loeb, "sha256": sha256(Path(loeb))} if loeb else None,
            "nanoda": {"path": nanoda, "sha256": sha256(Path(nanoda))} if nanoda else None,
            "oracle": None if args.no_oracle else {"toolchain": TOOLCHAIN, "replay": str(REPLAY), "sha256": sha256(REPLAY)},
            "corpus": {"dir": str(args.corpus), "files": len(files)},
            "config": {"timeout_s": args.timeout, "workers": args.workers, "limit": args.limit},
            "self_test": selftest,
            "summary": summary,
            "files": files,
            "elapsed_s": round(time.time() - started, 1),
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print_summary(report)
        differences = [f for f in files if f["class"] in ("LOEB-ONLY-ACCEPT", "LEAN-ONLY-ACCEPT")]
        print(f"  verdict differences: {len(differences)}" + "".join(f"\n    {f['name']}: {f['class']}" for f in differences[:10]))
        ok = summary["self_test_ok"] and not (summary["crashes"] or differences or any(f.get("infra") for f in files))
        return 0 if ok else 1
    except HarnessError as e:
        print(f"INFRASTRUCTURE ERROR: {e}", file=sys.stderr)
        return 3
    finally:
        try:
            tmp.rmdir()
        except OSError:
            pass


if __name__ == "__main__":
    sys.exit(main())
