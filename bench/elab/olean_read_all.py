#!/usr/bin/env python3
"""Show that the default mode refuses no valid .olean file. Run it after every change of the reader.

    blood build loeb.olean_read_all.main --release -o .build/olean-read-all
    python3 bench/elab/olean_read_all.py --program .build/olean-read-all --mathlib MATHLIB --jobs 4 --import Mathlib

It takes every .olean of Lean, Mathlib and its packages, with the .server and .private parts. The
program reads each object with the checks of the default mode (pointers, strings, large numbers), then
decodes the constants and the extension entries that an import reads, in both views. With --import it
also imports the named modules together and runs the readers that wait for their first use: the simp
index, the simp sets, the eliminators and the noncomputable names.

REFUSED is a fault of the reader: Lean wrote all these files. UNSUPPORTED is something that Loeb does
not do yet. The .ir files are not read here; the macro loader checks each of them as a whole.
Exit code 0: nothing refused, and every batch finished.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from compare import LEAN, absolute

COUNTS = re.compile(r"^(\d+) modules, (\d+) parts, (\d+) objects, (\d+) constants decoded$", re.M)


def roots(mathlib):
    """The library folders, Lean first."""
    lib = Path(subprocess.check_output([*LEAN, "--print-libdir"], text=True).strip())
    packages = sorted([*mathlib.glob(".lake/packages/*/.lake/build/lib/lean"),
                       *mathlib.parent.glob("*/.lake/build/lib/lean")])
    extra = [Path(p) for p in os.environ.get("LEAN_PATH", "").split(":") if p]
    found = {}
    for root in [lib, mathlib / ".lake/build/lib/lean", *packages, *extra]:
        if root.is_dir():
            found.setdefault(root.resolve(), root)
    return list(found.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--program", required=True, type=lambda p: str(Path(p).resolve()))
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--batch", type=int, default=150, help="modules per process")
    ap.add_argument("--import", dest="names", action="append", default=[], metavar="MODULE")
    ap.add_argument("--limit", type=int, help="read only the first modules, for a trial")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    folders = roots(args.mathlib)
    files = [str(f) for root in folders for f in sorted(root.rglob("*.olean"))][:args.limit]
    parts = Counter(part for f in files for part in ("", ".server", ".private") if os.path.exists(f + part))
    for root in folders:
        print(f"{sum(f.startswith(str(root) + '/') for f in files):6} modules in {root}")
    print(f"{len(files):6} modules, {sum(parts.values())} files: " + ", ".join(f"{n} .olean{p}" for p, n in parts.items()), flush=True)

    def run(command):
        p = subprocess.run([args.program, *command], capture_output=True, text=True)
        return p.returncode, p.stderr

    def batch(at):
        with tempfile.NamedTemporaryFile("w", suffix=".txt") as paths:
            paths.write("\n".join(files[at:at + args.batch]) + "\n")
            paths.flush()
            return at, *run(["files", paths.name])
    total, lines, broken = Counter(), [], []
    with ThreadPoolExecutor(args.jobs) as pool:
        for at, code, text in pool.map(batch, range(0, len(files), args.batch)):
            found = COUNTS.search(text)
            if code not in (0, 1) or not found or int(found[1]) != len(files[at:at + args.batch]):
                broken.append({"first": files[at], "exit": code, "output": text[-500:]})
                continue
            total.update(dict(zip(("modules", "parts", "objects", "constants"), map(int, found.groups()))))
            lines += [line for line in text.splitlines() if line.startswith(("REFUSED", "UNSUPPORTED"))]
    print("read:", dict(total), flush=True)
    for name in args.names:
        code, text = run(["import", ":".join(map(str, folders)), name])
        print(f"import {name}: exit {code}, {text.splitlines()[0] if text else 'no output'}", flush=True)
        lines += [line for line in text.splitlines() if line.startswith(("REFUSED", "UNSUPPORTED"))]
        if code not in (0, 1) or "modules imported" not in text:
            broken.append({"first": name, "exit": code, "output": text[-500:]})
    refused = [line for line in lines if line.startswith("REFUSED")]
    other = [line for line in lines if line.startswith("UNSUPPORTED")]
    print(f"{len(refused)} refused, {len(other)} unsupported, {len(broken)} batches that did not finish")
    for line in refused + other[:60]:
        print("  ", line[:400])
    for b in broken:
        print("  ", json.dumps(b))
    if args.out:
        args.out.write_text(json.dumps({"total": total, "refused": refused, "unsupported": other, "broken": broken}, indent=1) + "\n")
    raise SystemExit(bool(refused or broken or total["modules"] != len(files) or total["parts"] != sum(parts.values())))


if __name__ == "__main__":
    main()
