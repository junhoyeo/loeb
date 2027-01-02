#!/usr/bin/env python3
"""Export the corpus of the differential test for the built-in constants.

Lean 4.35.0 elaborates reference/Bundle.lean followed by Primitives.lean, and
`Loeb.Bundle.exportDecl` exports each definition and theorem of the namespace `Primitives`
with its dependencies. Each becomes one file in --out, for fuzz.py --corpus.

    python3 bench/differential/corpus.py --out DIR

--known-gaps adds the namespace `Primitives.KnownGaps`: declarations that Lean accepts and on
which Löb and Lean are known to disagree. Exits with 1 when Lean rejects the file, when a
declaration cannot be exported, or when the declarations do not use every built-in constant.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from fuzz import BUILTIN_ARITY, const_refs, parse_bundle

HERE = Path(__file__).resolve().parent
EXPORTER = HERE.parents[1] / "reference" / "Bundle.lean"
LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]

# `map₂` holds the constants of this file, without the imported ones. Internal names are the
# auxiliary declarations that Lean adds by itself.
EXPORT = """
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let mut entries : Array Json := #[]
  for (name, info) in env.constants.map₂.toList do
    if !(`Primitives).isPrefixOf name || name.isInternal then continue
    unless info matches .defnInfo _ | .thmInfo _ do throwError "`{name}` is not a definition or theorem"
    let (key, text) := match Loeb.Bundle.exportDecl env name with
      | .ok lines => ("bundle", String.join (lines.toList.map (· ++ "\\n")))
      | .error reason => ("error", reason)
    entries := entries.push (Json.mkObj [("name", toJson name.toString), (key, toJson text)])
  IO.FS.writeFile "export.json" (toJson entries).compress
"""


def export():
    """Lean's export of every declaration: [{name, bundle | error}], sorted by name."""
    with tempfile.TemporaryDirectory(prefix="loeb-corpus-") as work:
        source = Path(work) / "Corpus.lean"
        source.write_text(EXPORTER.read_text() + (HERE / "Primitives.lean").read_text() + EXPORT)
        lean = subprocess.run(LEAN + [source.name], cwd=work, capture_output=True, text=True)
        if lean.returncode != 0:
            sys.exit(f"error: Lean rejected the corpus\n{lean.stdout}{lean.stderr}")
        return sorted(json.loads((Path(work) / "export.json").read_text()), key=lambda e: e["name"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True, type=Path, help="directory for the *.proof bundles")
    ap.add_argument("--known-gaps", action="store_true", help="include the namespace Primitives.KnownGaps")
    args = ap.parse_args()

    entries = export()
    gaps = sum(e["name"].startswith("Primitives.KnownGaps.") for e in entries)
    if not args.known_gaps:
        entries = [e for e in entries if not e["name"].startswith("Primitives.KnownGaps.")]
    failed = [e for e in entries if "error" in e]
    for e in failed:
        print(f"cannot export {e['name']}: {e['error']}", file=sys.stderr)
    used = set()
    for e in entries:
        if "bundle" in e:
            used |= const_refs(parse_bundle(e["bundle"])).keys()
    unused = BUILTIN_ARITY.keys() - used
    if unused:
        print(f"built-in constants that no declaration uses: {', '.join(sorted(unused))}", file=sys.stderr)
    if failed or unused:
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    names = {f"{e['name']}.proof" for e in entries}
    stale = sorted(p.name for p in args.out.glob("*.proof") if p.name not in names)
    if stale:
        print(f"error: {args.out} has bundles of another corpus: {', '.join(stale[:5])}", file=sys.stderr)
        return 1
    for e in entries:
        (args.out / f"{e['name']}.proof").write_text(e["bundle"])
    print(f"{len(entries)} declarations exported to {args.out}, all {len(BUILTIN_ARITY)} built-in constants used; "
          f"known gaps {'included' if args.known_gaps else 'left out'}: {gaps}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
