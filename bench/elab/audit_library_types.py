#!/usr/bin/env python3
"""Recheck only the old structural type mismatches, without repeating the library survey."""
import argparse
import json
import os
import subprocess
from pathlib import Path

from compare import HERE, LEAN, absolute, report
from library import digest
from library_report import render


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoints", required=True, type=Path)
    ap.add_argument("--loeb-elab", required=True, type=absolute)
    ap.add_argument("--mathlib", required=True, type=absolute)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--base", required=True)
    args = ap.parse_args()
    sig = json.loads((args.checkpoints/"run.json").read_text())["inputs"]
    if digest(args.loeb_elab) != sig["binary"]:
        ap.error("use the exact binary from the measured run")
    manifest = json.loads((HERE/"library-sample.json").read_text())
    if sig["modules"] != manifest["modules"]:
        ap.error("this audit is only for the frozen discovery sample")
    if os.environ.get("LEAN_PATH","") != sig["search"]:
        ap.error("LEAN_PATH differs from the measured run")
    if subprocess.check_output(["git","-C",args.mathlib,"rev-parse","HEAD"],text=True).strip() != sig["mathlib"]:
        ap.error("Mathlib revision differs from the measured run")
    if subprocess.check_output([*LEAN,"--version"],text=True).strip() != sig["lean"]:
        ap.error("Lean version differs from the measured run")
    src = Path(subprocess.check_output([*LEAN,"--print-prefix"],text=True).strip())/"src/lean"
    rows = []
    for mod,sha in zip(sig["modules"],sig["sources"],strict=True):
        cached = json.loads((args.checkpoints/(mod+".json")).read_text())
        if cached["wrong_types"]:
            math = args.mathlib if mod.startswith("Mathlib.") else None
            file = (math or src).joinpath(*mod.split(".")).with_suffix(".lean")
            if digest(file) != sha:
                ap.error(f"source differs: {mod}")
            result = report(file,str(args.loeb_elab),math)
            if result["counts"] != cached["counts"] or {r["name"] for r in result["type_audit"]} != set(cached["wrong_types"]):
                ap.error(f"strict structural results changed: {mod}")
            cached["type_audit"] = result["type_audit"]
        rows.append(cached)
    args.report.write_text(render(rows,manifest,dict(sig,base=args.base)))


if __name__=="__main__":
    main()
