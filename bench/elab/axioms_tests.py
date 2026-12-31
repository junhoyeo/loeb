#!/usr/bin/env python3
"""What `loeb check` says about files that rest on axioms and unchecked proofs of their imports.

usage: python3 bench/elab/axioms_tests.py LOEB [LEAN], where LEAN is the executable of Lean 4.35.0
Lean 4.35.0 compiles the imports to a temporary folder. No other test has compiled files of its own.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

LEAN = sys.argv[2:] or ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
IMPORTS = {
    "PubSorry": "module\npublic theorem PubSorry.bad : False := sorry\n",
    "PubAx": "module\npublic axiom PubAx.bad : False\n",
    "OldAx": "axiom OldAx.bad : False\n",
    "OldSorry": "theorem OldSorry.bad : False := sorry\n",
    "AxProv": "module\npublic axiom AxProv.bad : 1 = 2\n",
    "AxMid": "module\npublic import AxProv\npublic theorem AxMid.t : 1 = 2 := AxProv.bad\n",
    # The import of the axiom is private, so a file that imports this one does not see it.
    "AxHid": "module\nimport AxProv\npublic theorem AxHid.t : 1 = 2 := AxProv.bad\n",
    "FakePropext": "prelude\nset_option autoImplicit true\naxiom propext : (p : Prop) → p\n",
}
# name: source, exit status, texts that the output has, texts that it does not have
FILES = {
    "UsePubSorry": ("module\nimport PubSorry\ntheorem t : False := PubSorry.bad\n", 1, ["depends on sorryAx: t"], ["checked:"]),
    "UseOldSorry": ("import OldSorry\ntheorem t : False := OldSorry.bad\n", 1, ["sorryAx"], ["checked:"]),
    # Status 3 until the elaborator knows `sorry`.
    "OwnSorry": ("theorem t : False := sorry\n", (1, 3), ["orry"], ["checked:"]),
    "UsePubAx": ("module\nimport PubAx\ntheorem t : False := PubAx.bad\n", 0, ["axioms: PubAx.bad", "PubAx.bad is used by: t"], []),
    "UseOldAx": ("import OldAx\ntheorem t : False := OldAx.bad\n", 0, ["axioms: OldAx.bad", "OldAx.bad is used by: t"], []),
    "AxTop": ("module\nimport AxMid\ntheorem top : 1 = 2 := AxMid.t\n", 0, ["AxProv.bad is used by: top", "that were not checked again"], []),
    "AxTopHid": ("module\nimport AxHid\ntheorem top : 1 = 2 := AxHid.t\n", 0, ["AxProv.bad is used by: top"], []),
    "UseFake": ("prelude\nimport FakePropext\naxiom F : Prop\ntheorem t : F := propext F\n", 0, ["propext (not known to be Lean's) is used by: t"], []),
    "OwnAxiom": ("axiom own : False\ntheorem t : False := own\ntheorem u : True := trivial\n", 0, ["own is used by: t\n"], []),
    "Standard": ("theorem t (p q : Prop) (h : p ↔ q) : p = q := propext h\n", 0, [], ["axioms:", "not checked again"]),
    # A command that fails ends the check, wherever it is and whatever comes after it.
    "FailFirst": ("theorem bad : False := trivial\ntheorem good : True := trivial\n", 1, [], ["checked:"]),
    "FailLast": ("theorem good : True := trivial\ntheorem bad : False := trivial\n", 1, [], ["checked:"]),
    "FailAgain": ("theorem a : False := trivial\ntheorem a : True := trivial\n", 1, [], ["checked:"]),
    "FailTactic": ("theorem bad (n : Nat) : n < 5 := by omega\ntheorem good : True := trivial\n", (1, 3), [], ["checked:"]),
    "FailParse": ("theorem good : True := trivial\ntheorem bad : :=\n", (1, 3), [], ["checked:"]),
    # The kernel checks what `Nat.land` is made of, which uses this name.
    "SameName": ("module\nprelude\npublic import Init.Prelude\nimport Init.Data.Nat.Bitwise.Basic\n"
                 "theorem a0 : True := True.intro\npublic theorem Nat.zero_lt_of_ne_zero : True := True.intro\n"
                 "theorem a1 : Nat.land 12 10 = 8 := rfl\n", 0, [], ["axioms:"]),
}


def main():
    loeb = str(Path(sys.argv[1]).resolve())
    lib = subprocess.run([*LEAN, "--print-libdir"], check=True, capture_output=True, text=True).stdout.strip()
    failed = []
    with tempfile.TemporaryDirectory() as folder:
        for name, text in IMPORTS.items():
            Path(folder, f"{name}.lean").write_text(text)
            subprocess.run([*LEAN, "-o", f"{name}.olean", f"{name}.lean"], check=True, cwd=folder,
                           env={**os.environ, "LEAN_PATH": folder},
                           capture_output=True)
        for name, (text, status, present, absent) in FILES.items():
            path = Path(folder, f"{name}.lean")
            path.write_text(text)
            for deep in [[], ["--deep"]]:
                p = subprocess.run([loeb, "check", str(path), "--search", folder, "--search", lib, *deep],
                                   text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                gone = absent + (["not checked again"] if deep else [])
                want = [x for x in present if x not in gone and not (deep and x == "that were not checked again")]
                if p.returncode not in (status if isinstance(status, tuple) else (status,)) or any(x not in p.stdout for x in want) or any(x in p.stdout for x in gone):
                    failed.append(name)
                    print(f"{name} {deep}: exit {p.returncode}\n{p.stdout}")
    if failed:
        sys.exit(f"failed: {failed}")
    print(f"ok: {len(FILES)} files, each with and without --deep")


if __name__ == "__main__":
    main()
