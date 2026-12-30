#!/usr/bin/env python3
"""Assemble the optional Mathlib comparison and return its Lean module path."""

import argparse
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ("Mathlib.Basic.Logic.Basic", "Mathlib.Tactic.GCongr")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mathlib", type=Path, help="pinned Mathlib checkout with built modules")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    mathlib = args.mathlib.absolute()
    lib = Path(".lake/build/lib/lean")
    for module in MODULES:
        olean = (mathlib / lib / module.replace(".", "/")).with_suffix(".olean")
        if not olean.is_file():
            parser.error(f"missing {olean}; build {module} first")

    # Mathlib can be a standalone Lake project or a dependency of another one.
    packages = mathlib / ".lake/packages"
    if not packages.is_dir():
        packages = mathlib.parent
    paths = [mathlib / lib]
    paths.extend(p / lib for p in sorted(packages.iterdir())
                 if p != mathlib and (p / lib).is_dir())
    imports = "".join(f"import {name}\n" for name in MODULES)
    exporter = (HERE / "Export.lean").read_text(encoding="utf-8")
    examples = (HERE / "Mathlib.lean").read_text(encoding="utf-8")
    args.output.write_text(imports + exporter + "\n" + examples, encoding="utf-8")
    print(os.pathsep.join(map(str, paths)))


if __name__ == "__main__":
    main()
