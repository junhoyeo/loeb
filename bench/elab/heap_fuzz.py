#!/usr/bin/env python3
"""Damage the saved heap of the initializers and run a file with a compiled tactic.

    python3 bench/elab/heap_fuzz.py --loeb .build/loeb-elab --out .build/heap-fuzz.json

A run changes one byte or cuts the end. With the hash of the file left alone, the program must give
the output for the good heap and write a good heap again. With a hash that fits the damage, only the
checks of the reader are left: the run must end with the good output or with a command that is not
accepted, never with a trap, a signal or a timeout, and never by accepting the false theorem.

`--ir N` damages the compiled code of Lean instead, in N runs: Lean's library is a folder of links in
which one `.ir` file is a damaged copy. The code is checked when it is read, so a run can end in any
way but the ones above.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import tempfile
import time

SOURCE = """import Init

theorem good (n : Nat) (h : 3 < n) : 2 < n := by omega
theorem wrong (n : Nat) (h : 3 < n) : 4 < n := by omega
"""
M = (1 << 64) - 1
P1, P2, P3, P4, P5 = (0x9E3779B185EBCA87, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9,
                      0x85EBCA77C2B2AE63, 0x27D4EB2F165667C5)


def rotl(x, r):
    return ((x << r) | (x >> (64 - r))) & M


def mix(acc, w):
    return rotl((acc + w * P2) & M, 31) * P1 & M


def xxh64(data):
    n, at = len(data), 0
    if n >= 32:
        a, b, c, d = (P1 + P2) & M, P2, 0, -P1 & M
        for w0, w1, w2, w3 in struct.iter_unpack("<4Q", data[:n // 32 * 32]):
            a, b, c, d = mix(a, w0), mix(b, w1), mix(c, w2), mix(d, w3)
        at = n // 32 * 32
        h = (rotl(a, 1) + rotl(b, 7) + rotl(c, 12) + rotl(d, 18)) & M
        for v in (a, b, c, d):
            h = ((h ^ mix(0, v)) * P1 + P4) & M
    else:
        h = P5
    h = (h + n) & M
    while at + 8 <= n:
        h = (rotl(h ^ mix(0, struct.unpack_from("<Q", data, at)[0]), 27) * P1 + P4) & M
        at += 8
    if at + 4 <= n:
        h = (rotl(h ^ (struct.unpack_from("<I", data, at)[0] * P1 & M), 23) * P2 + P3) & M
        at += 4
    for x in data[at:]:
        h = rotl(h ^ (x * P5 & M), 11) * P1 & M
    h = (h ^ (h >> 33)) * P2 & M
    h = (h ^ (h >> 29)) * P3 & M
    return h ^ (h >> 32)


def run(loeb, source, cache, limit, lean_path=None):
    env = dict(os.environ, XDG_CACHE_HOME=str(cache))
    if lean_path:
        env["LEAN_PATH"] = str(lean_path)
    try:
        p = subprocess.run([loeb, str(source)], env=env, capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return {"code": "timeout", "status": {}, "out": "", "err": ""}
    status = {}
    for line in p.stdout.splitlines():
        row = json.loads(line)
        if "status" in row:
            status[row["name"].split(".")[0]] = row["status"]
    return {"code": p.returncode, "status": status, "err": p.stderr[-400:],
            "out": re.sub(r'_ms": ?[0-9.e+-]+', '_ms":0', p.stdout)}


# Files that the tactic reads, and files that most runs never touch.
CODE = ["Init/Prelude", "Init/Data/Array/Basic", "Lean/Expr", "Lean/Environment", "Lean/Meta/Basic", "Lean/Meta/InferType",
        "Lean/Elab/Tactic/Basic", "Lean/Elab/Tactic/Omega/Frontend", "Lean/Elab/Tactic/Omega/Core", "Lean/Elab/Term/TermElabM",
        "Lean/Elab/Do/Basic", "Lean/Server/Completion"]


def finish(args, result):
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
    faults = [r for r in result["rows"] if r["fault"]]
    for r in faults[:10]:
        print("FAULT", r)
    raise SystemExit(1 if faults else 0)


def damage_code(args, rng, tmp):
    lib = Path(subprocess.run(["lean", "--print-prefix"], capture_output=True, text=True, check=True).stdout.strip()) / "lib/lean"
    source = tmp / "Fuzz.lean"
    source.write_text(SOURCE)
    # A changed constant or variable can still be well-formed code. Then no check can name the file.
    unnamed = []

    def case(i, name, pos, bit):
        root = tmp / f"lib{i}"
        for folder, _, names in os.walk(lib):
            to = root / Path(folder).relative_to(lib)
            to.mkdir(parents=True)
            for n in names:
                if ".olean" in n or ".ir" in n:
                    (to / n).symlink_to(Path(folder) / n)
        file = root / f"{name}.ir"
        data = bytearray(file.read_bytes())
        at = 96 + int(pos * (len(data) - 96))
        data[at] ^= bit
        file.unlink()
        file.write_bytes(data)
        r = run(args.loeb, source, "/dev/null", args.timeout, root)
        shutil.rmtree(root)
        fault = None
        if r["code"] == "timeout" or r["code"] not in (0, 1) or "trap" in r["err"]:
            fault = "crash or timeout"
        elif r["status"].get("wrong") == "ok":
            fault = "accepted the false theorem"
        elif "VM panic" in (r["status"].get("good") or ""):
            unnamed.append(name)
        return {"file": name, "at": at, "bit": bit, "good": r["status"].get("good"), "fault": fault, "code": r["code"],
                "err": r["err"] if fault else ""}

    plan = [(i, rng.choice(CODE), rng.random(), 1 << rng.randrange(8)) for i in range(args.ir)]
    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(lambda c: case(*c), plan))
    print(f"{len(rows)} damaged code files:", dict(Counter("accepted" if r["good"] == "ok" else "refused" for r in rows)),
          f"{len(unnamed)} of them without the name of a file")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", required=True, type=lambda p: str(Path(p).resolve()))
    ap.add_argument("--out", required=True)
    ap.add_argument("--runs", type=int, default=60, help="damaged files with the old hash and with a new one, each")
    ap.add_argument("--ir", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--timeout", type=float, default=180)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    with tempfile.TemporaryDirectory(prefix="loeb-heap-fuzz-") as tmp:
        tmp = Path(tmp)
        if args.ir:
            return finish(args, {"rows": damage_code(args, rng, tmp)})
        source = tmp / "Fuzz.lean"
        source.write_text(SOURCE)
        # No heap is saved while the program is younger than two seconds.
        time.sleep(max(0, 3 - (time.time() - os.stat(args.loeb).st_ctime)))
        fresh = run(args.loeb, source, tmp / "good", args.timeout)
        files = list((tmp / "good" / "loeb").glob("heap-*"))
        assert len(files) == 1, ("no saved heap", files, fresh["status"])
        name, data = files[0].name, files[0].read_bytes()
        good = run(args.loeb, source, tmp / "good", args.timeout)
        assert good["out"] == fresh["out"] and good["status"]["good"] == "ok" and good["status"]["wrong"] != "ok", good
        assert xxh64(data[32:]) == struct.unpack_from("<Q", data, 24)[0]

        def case(i, kind, at, bit, hashed):
            bad = bytearray(data[:at] if kind == "cut" else data)
            if kind == "byte":
                bad[at] ^= bit
            if hashed and len(bad) >= 32:
                struct.pack_into("<Q", bad, 16, len(bad) - 32)
                struct.pack_into("<Q", bad, 24, xxh64(bytes(bad[32:])))
            cache = tmp / f"case{i}"
            (cache / "loeb").mkdir(parents=True, mode=0o700)
            file = cache / "loeb" / name
            file.write_bytes(bad)
            r = run(args.loeb, source, cache, args.timeout)
            same = r["out"] == good["out"]
            fault = None
            if r["code"] == "timeout" or r["code"] not in (0, 1) or "trap" in r["err"]:
                fault = "crash or timeout"
            elif r["status"].get("wrong") == "ok":
                fault = "accepted the false theorem"
            elif not hashed and not same:
                fault = "other output"
            elif not hashed and file.read_bytes()[32:] != data[32:] and run(args.loeb, source, cache, args.timeout)["out"] != good["out"]:
                fault = "bad heap written"
            file.unlink()
            return {"kind": kind, "at": at, "bit": bit, "hashed": hashed, "same": same, "fault": fault,
                    "code": r["code"], "status": r["status"], "err": r["err"] if fault else ""}

        plan = []
        for hashed in (False, True):
            for _ in range(args.runs):
                kind = "cut" if rng.random() < 0.2 else "byte"
                # Half of the bytes are in the key and the names, which are read first.
                end = len(data) if rng.random() < 0.5 else len(data) // 8
                plan.append((len(plan), kind, rng.randrange(32 if hashed else 0, end), 1 << rng.randrange(8), hashed))
        with ThreadPoolExecutor(args.jobs) as pool:
            rows = list(pool.map(lambda c: case(*c), plan))
    print(f"{len(rows)} damaged files of {len(data)} bytes:",
          dict(Counter((("new hash" if r["hashed"] else "old hash") + (", same output" if r["same"] else ", refused")) for r in rows)))
    finish(args, {"size": len(data), "rows": rows})


if __name__ == "__main__":
    main()
