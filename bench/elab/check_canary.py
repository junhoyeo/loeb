#!/usr/bin/env python3
"""Exit codes of `loeb check`, in its default mode, on real library files that Lean accepts.

    check_canary.sh                          compare with check_canary.json
    check_canary.sh --strict                 a loss fails too: for a candidate for main
    check_canary.py --list FILE --record     measure the files of a list and write check_canary.json

Codes of `loeb check`: 0 accepted, 1 rejected, 3 cannot tell. Lean accepts every file, so 1 is a wrong verdict.
Exit 0: no new rejection. Exit 1: a file went from 0 or 3 to 1. Exit 2: a file was not measured (killed, over the
time limit, another exit code); this says nothing about the change, so run it again. A new rejection wins over 2.
0 to 3 is printed as a loss, which fails (1) only with --strict. 1 or 3 to 0 and 1 to 3 are gains.

An entry is ROOT:PATH. The roots are `case` (check_canary/ beside this file), `lean` (the sources of the toolchain)
and `mathlib` ($MATHLIB, with its packages).
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time

from compare import HERE, LEAN

RECORD = HERE / "check_canary.json"
VERDICTS = (0, 1, 3)


def locate(entry, roots):
    root, _, path = entry.partition(":")
    return roots[root] / path


def check(exe, file, limit):
    """Exit code (None when it was ended), seconds, peak in MB and the end of the messages."""
    with tempfile.TemporaryFile() as out:
        begin = time.monotonic()
        p = subprocess.Popen([exe, "check", str(file), "--old", "-j", "1"], stdout=out, stderr=out, start_new_session=True,
                             env={**os.environ, "LOEB_RUNTIME_DIR": str(HERE.parent.parent / "runtime/compiled")})
        timer = threading.Timer(limit, lambda: os.killpg(p.pid, signal.SIGKILL))
        timer.start()
        _, status, usage = os.wait4(p.pid, 0)
        timer.cancel()
        p.returncode = code = os.waitstatus_to_exitcode(status)
        out.seek(0)
        text = out.read().decode(errors="replace").strip()
    return dict(code=code if code in VERDICTS else None, raw=code, seconds=round(time.monotonic() - begin, 1),
                mb=usage.ru_maxrss // (1 << 20 if sys.platform == "darwin" else 1 << 10), text=text[-400:])


def measure(exe, entries, known, roots, memory, limit):
    """All files, the largest first, while the sum of their recorded peaks stays below `memory` MB."""
    def size(e):
        return min(known.get(e, {}).get("mb", 5500) * 1.1 + 50, memory)
    left, results, used = sorted(entries, key=size, reverse=True), {}, [0.0]
    change = threading.Condition()

    def run(e):
        file = locate(e, roots)
        # A program that cannot read its file can end with the code of a rejection.
        row = dict(code=None, raw=None, seconds=0, mb=0, text=f"no file {file}")
        try:
            if file.is_file():
                row = check(exe, file, limit)
        except OSError as error:
            row["text"] = str(error)
        with change:
            results[e] = row
            used[0] -= size(e)
            change.notify()

    threads = []
    with change:
        while left:
            e = next((e for e in left if used[0] + size(e) <= memory and threading.active_count() <= os.cpu_count()), None)
            if e is None:
                change.wait()
                continue
            left.remove(e)
            used[0] += size(e)
            threads.append(threading.Thread(target=run, args=(e,)))
            threads[-1].start()
    for t in threads:
        t.join()
    return results


def judge(old, new):
    """Lists of (entry, old code, new code)."""
    found = dict(rejected=[], lost=[], gained=[], unmeasured=[])
    for e, row in new.items():
        a, b = old[e]["code"], row["code"]
        if b is None:
            found["unmeasured"].append((e, a, row["raw"]))
        elif b == 1 and a != 1:
            found["rejected"].append((e, a, b))
        elif (a, b) == (0, 3):
            found["lost"].append((e, a, b))
        elif a != b:
            found["gained"].append((e, a, b))
    return found


def verdict(found, strict=False):
    return 1 if found["rejected"] or strict and found["lost"] else 2 if found["unmeasured"] else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", default=".build/loeb")
    ap.add_argument("--list", type=Path, help="one entry per line, in place of those of check_canary.json")
    ap.add_argument("--record", action="store_true", help="write check_canary.json; refused when a file was not measured")
    ap.add_argument("--strict", action="store_true", help="exit 1 also when an accepted file is not supported any more")
    ap.add_argument("--base", default="", help="the revision to name in the record")
    ap.add_argument("--memory", type=float, default=13, help="GB for the checks that run at the same time")
    ap.add_argument("--limit", type=float, default=120, help="seconds for a file")
    ap.add_argument("--out", type=Path, default=Path(".build/check_canary.json"))
    args = ap.parse_args()
    exe = Path(args.loeb).resolve()
    if not exe.is_file():
        sys.exit(f"no program at {args.loeb}")
    record = json.loads(RECORD.read_text()) if RECORD.exists() else dict(files={})
    entries = args.list.read_text().split() if args.list else list(record["files"])
    if not args.record and (not entries or set(entries) - record["files"].keys()):
        sys.exit("no record for these files: use --record")
    prefix = subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip()
    roots = {"case": HERE / "check_canary", "lean": Path(prefix) / "src/lean", "mathlib": Path(os.environ["MATHLIB"])}
    begin = time.monotonic()
    new = measure(str(exe), entries, record["files"], roots, args.memory * 1024, args.limit)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n")
    codes = Counter(r["code"] for r in new.values())
    print(f"{len(new)} files in {time.monotonic() - begin:.0f} s: {codes[0]} accepted, {codes[1]} rejected, "
          f"{codes[3]} cannot tell, {codes[None]} not measured")
    if args.record:
        if codes[None]:
            sys.exit("not recorded: " + ", ".join(e for e, r in new.items() if r["code"] is None))
        files = {e: {k: new[e][k] for k in ("code", "mb", "seconds")} for e in sorted(new)}
        RECORD.write_text(json.dumps(dict(base=args.base, files=files), ensure_ascii=False, indent=1) + "\n")
        return 0
    found = judge(record["files"], new)
    for kind, title in (("rejected", "NEWLY REJECTED"), ("unmeasured", "NOT MEASURED"), ("lost", "LOSS"), ("gained", "GAIN, to confirm")):
        for e, a, b in found[kind]:
            print(f"{title} {a} -> {b} {e}" + (f"\n    {new[e]['text']}" if kind != "gained" else ""))
    return verdict(found, args.strict)


if __name__ == "__main__":
    sys.exit(main())
