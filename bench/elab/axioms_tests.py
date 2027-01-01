#!/usr/bin/env python3
"""What `loeb check` says about files that rest on axioms and unchecked proofs of their imports.

usage: python3 bench/elab/axioms_tests.py LOEB LOEB_REPLAY_OLEAN [LEAN], where LEAN is Lean 4.35.0
Lean 4.35.0 compiles the imports to a temporary folder. No other test has compiled files of its own.
"""
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

LEAN = sys.argv[3:] or ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
IMPORTS = {
    "PubSorry": "module\npublic theorem PubSorry.bad : False := sorry\n",
    "PubAx": "module\npublic axiom PubAx.bad : False\n",
    "OldAx": "axiom OldAx.bad : False\n",
    "OldSorry": "theorem OldSorry.bad : False := sorry\n",
    "AxProv": "module\npublic axiom AxProv.bad : 1 = 2\n",
    "AxMid": "module\npublic import AxProv\npublic theorem AxMid.t : 1 = 2 := AxProv.bad\n",
    # The import of the axiom is private, so a file that imports this one does not see it.
    "AxHid": "module\nimport AxProv\npublic theorem AxHid.t : 1 = 2 := AxProv.bad\n",
    "Opq": "module\npublic opaque Opq.n : Nat := 3\npublic theorem Opq.t : Opq.n = Opq.n := rfl\n",
    # Lean's kernel does not see these two, and only a check of the private part finds them.
    "Unchecked": """module
public meta import Lean
public import Init
open Lean Elab Command
set_option debug.skipKernelTC true
run_cmd liftCoreM do
  addDecl (.opaqueDecl { name := `Unchecked.n, levelParams := [], type := mkConst ``Nat, value := mkConst ``True.intro, isUnsafe := false, all := [`Unchecked.n] })
  addDecl (.thmDecl { name := `Unchecked.t, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro, all := [`Unchecked.t] })
""",
    "Literal": "module\npublic theorem Literal.t : \"ab\".length = \"ab\".length := rfl\n",
    "LiteralMid": "module\nimport Literal\npublic theorem LiteralMid.t : True := (fun _ => trivial) Literal.t\n",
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
    "AxTop": ("module\nimport AxMid\ntheorem top : 1 = 2 := AxMid.t\n", 0, ["AxProv.bad is used by: top", "not checked again: 1 theorem ("], []),
    "AxTopHid": ("module\nimport AxHid\ntheorem top : 1 = 2 := AxHid.t\n", 0, ["AxProv.bad is used by: top"], []),
    "UseOpq": ("module\nimport Opq\ntheorem t : Opq.n = Opq.n := Opq.t\n", 0, ["not checked again: 1 theorem, 1 opaque constant ("], []),
    "UseUncheckedTheorem": ("module\nimport Unchecked\ntheorem t : False := Unchecked.t\n", (0, 1), ["not checked again: 1 theorem ("], []),
    "UseUncheckedOpaque": ("module\nimport Unchecked\ntheorem t : Unchecked.n = Unchecked.n := rfl\n", (0, 1), ["not checked again: 1 opaque constant ("], []),
    # Only --deep reads the literal, in a module that the file does not see. No term there names `String`.
    "UseLiteral": ("module\nimport LiteralMid\ntheorem t : True := LiteralMid.t\n", 0, ["not checked again: "], ["axioms:"]),
    "UseFake": ("prelude\nimport FakePropext\naxiom F : Prop\ntheorem t : F := propext F\n", 0, ["propext (not known to be Lean's) is used by: t"], []),
    "OwnAxiom": ("axiom own : False\ntheorem t : False := own\ntheorem u : True := trivial\n", 0, ["own is used by: t\n"], []),
    "Standard": ("theorem t (p q : Prop) (h : p ↔ q) : p = q := propext h\n", 0, [], ["axioms:", "not checked again"]),
    # A command that fails ends the check, wherever it is and whatever comes after it.
    "FailFirst": ("theorem bad : False := trivial\ntheorem good : True := trivial\n", 1, [], ["checked:"]),
    "FailLast": ("theorem good : True := trivial\ntheorem bad : False := trivial\n", 1, [], ["checked:"]),
    "FailAgain": ("theorem a : False := trivial\ntheorem a : True := trivial\n", 1, [], ["checked:"]),
    "FailTactic": ("theorem bad (n : Nat) : n < 5 := by omega\ntheorem good : True := trivial\n", (1, 3), [], ["checked:"]),
    "FailParse": ("theorem good : True := trivial\ntheorem bad : :=\n", (1, 3), [], ["checked:"]),
    # The kernel checks the proof from `grind` while the command runs. It needs a theorem that two
    # modules of Lean's library prove.
    "TacticTwin": ("theorem t (a b c : Nat) (h : a = b) : a * c + 1 = b * c + 1 := by grind\n", 0, [], ["axioms: "]),
    # The kernel checks what `Nat.land` is made of, which uses this name.
    "SameName": ("module\nprelude\npublic import Init.Prelude\nimport Init.Data.Nat.Bitwise.Basic\n"
                 "theorem a0 : True := True.intro\npublic theorem Nat.zero_lt_of_ne_zero : True := True.intro\n"
                 "theorem a1 : Nat.land 12 10 = 8 := rfl\n", 0, [], ["axioms:"]),
}


# The private part of the module P comes from another module, where `P.t` is something else.
MIXED = {
    "inductive": "inductive P.t : Prop\n",
    "constructor": "inductive P : Prop | t\n",
    "definition": "inductive E : Type | a\ndef P.t : E := E.a\n",
    "theorem": "inductive E : Prop | a\ntheorem P.t : E := E.a\n",
    "opaque": "inductive E : Type | a\nopaque P.t : E := E.a\n",
    "axiom": "inductive E : Prop | a\naxiom P.t : E\n",
    # Everything is the same but the order of the universe parameters of `P.two`.
    "universes": "inductive False : Prop\naxiom P.f : False\ntheorem P.t : False := P.f\n"
                 "theorem P.two.{v, u} (A : Sort u) (B : Sort v) (h : False) : False := h\n",
    # and here only `P.free` became safe.
    "safety": "inductive False : Prop\naxiom P.f : False\ntheorem P.t : False := P.f\n"
              "theorem P.two.{u, v} (A : Sort u) (B : Sort v) (h : False) : False := h\ndef P.free (h : False) : False := h\n",
    # Here only the import of B is missing.
    "imports": "inductive False : Prop\naxiom P.f : False\ntheorem P.t : False := P.f\n"
               "theorem P.two.{u, v} (A : Sort u) (B : Sort v) (h : False) : False := h\n",
    "nothing": "inductive E : Prop | a\n",
}
WRONG = {"universes": "P.two", "safety": "P.free", "imports": "imports"}
# Names that a file shares with modules, seen and not seen. Lean's kernel did not check `Hid.h` and
# one of the two proofs of `Twin.h`.
SKIPPED = """module
public meta import Lean
public import Init
open Lean Elab Command
set_option debug.skipKernelTC true
run_cmd liftCoreM do
  addDecl (.thmDecl {{ name := `{0}, levelParams := [], type := mkConst ``{1}, value := mkConst ``{2}, all := [`{0}] }})
"""
SHARED = {
    "Hid": SKIPPED.format("Hid.h", "False", "True.intro"),
    "HidMid": "module\nimport Hid\npublic theorem HidMid.t : False := Hid.h\n",
    "Good": "module\npublic theorem Good.h : 1 = 1 := rfl\n",
    "GoodMid": "module\nimport Good\npublic theorem GoodMid.t : 1 = 1 := Good.h\n",
    "Other": "module\npublic theorem Good.h : True := trivial\npublic theorem f.g : True := trivial\n"
             "public theorem C.x : True := trivial\npublic theorem D.toC : True := trivial\n",
    "OtherMid": "module\nimport Other\npublic theorem OtherMid.t : True := Good.h\n",
    "Twin1": "module\npublic theorem Twin.h : True := trivial\n",
    "Twin2": SKIPPED.format("Twin.h", "True", "Nat.zero"),
    "Twin3": "module\npublic theorem Twin.h : True := True.intro\n",
    "Twin3Mid": "module\nimport Twin3\npublic theorem Twin3Mid.t : True := Twin.h\n",
    "TwinS1": "module\npublic theorem TwinS.h : True := True.intro\n",
    "TwinS2": "module\npublic theorem TwinS.h : True := sorry\n",
    "Param1": "module\npublic theorem Param.h.{u, v} (A : Sort u) (B : Sort v) : True := trivial\n",
    "Param2": "module\npublic theorem Param.h.{v, u} (A : Sort u) (B : Sort v) : True := trivial\n",
    "Param2Mid": "module\nimport Param2\npublic theorem Param2Mid.t : True := Param.h Nat Nat\n",
    "Type1": "module\npublic theorem SameType.h : 1 = 1 := rfl\n",
    "Type2": "module\npublic theorem SameType.h : 2 = 2 := rfl\n",
    "Type2Mid": "module\nimport Type2\npublic theorem Type2Mid.t : 2 = 2 := SameType.h\n",
    "PropA": "module\npublic axiom SharedP : Prop\n",
    "PropB": "module\npublic axiom SharedP : Prop\n",
    "Nest1": "module\npublic import PropA\npublic theorem Nest.h (h : SharedP) : SharedP := h\n",
    "Nest2": "module\npublic import PropB\npublic theorem Nest.h (h : SharedP) : SharedP := h\n",
    "Nest2Mid": "module\nimport Nest2\npublic theorem Nest2Mid.t : True := (fun _ => trivial) Nest.h\n",
    "LitA": "module\nprelude\npublic axiom Nat : Sort 1\n",
    "LitAMid": "module\nprelude\nimport LitA\npublic inductive LitT : Prop | intro\npublic theorem LitAMid.t : LitT := LitT.intro\n",
    "Lit1": """module
public meta import Lean
public import Init
open Lean Elab Command
set_option debug.skipKernelTC true
run_cmd liftCoreM do
  let ty := Expr.app (Expr.lam `x (Expr.sort .zero) (Expr.const ``True []) .default) (Expr.lit (.natVal 0))
  addDecl (.thmDecl { name := `Lit.h, levelParams := [], type := ty, value := Expr.const ``True.intro [], all := [`Lit.h] })
""",
    "Lit2": """module
public meta import Lean
public import Init
open Lean Elab Command
set_option debug.skipKernelTC true
run_cmd liftCoreM do
  let ty := Expr.app (Expr.lam `x (Expr.sort .zero) (Expr.const ``True []) .default) (Expr.lit (.natVal 0))
  addDecl (.thmDecl { name := `Lit.h, levelParams := [], type := ty, value := Expr.const ``True.intro [], all := [`Lit.h] })
""",
    "Lit2Mid": "module\nimport Lit2\nset_option debug.skipKernelTC true\npublic theorem Lit2Mid.t : True := (fun _ => trivial) Lit.h\n",
}
DUPLICATE = "a non-private declaration `{}` has already been declared"
# name: source, then the exit status and a text of the output, without and with --deep
SHARING = {
    "SourceAxiom": ("module\nimport HidMid\naxiom ax : False\npublic theorem Hid.h : False := ax\ntheorem x : False := HidMid.t\n",
                    (0, "ax is used by: Hid.h\nimported and not checked again: 2 theorems ("), (1, "rejected by the kernel: Hid.h:")),
    "SourceIsAxiom": ("module\nimport HidMid\npublic axiom Hid.h : False\ntheorem x : False := HidMid.t\n",
                      (0, "not checked again: 2 theorems ("), (1, "rejected by the kernel: Hid.h:")),
    "SourceOther": ("module\nimport GoodMid\npublic theorem Good.h : True := trivial\ntheorem x : 1 = 1 := GoodMid.t\n",
                    (0, "not checked again: 2 theorems ("), (0, "checked: ")),
    "SeenOther": ("module\nimport GoodMid\nimport Other\ntheorem x : 1 = 1 := GoodMid.t\ntheorem y : True := Good.h\n",
                  (0, "not checked again: 3 theorems ("), (0, "checked: ")),
    "BothHidden": ("module\nimport GoodMid\nimport OtherMid\ntheorem x : 1 = 1 := GoodMid.t\ntheorem y : True := OtherMid.t\n",
                   (0, "not checked again: 4 theorems ("), (0, "checked: ")),
    # Nothing says which of the two proofs the file rests on.
    "Twins": ("module\nimport Twin1\nimport Twin2\ntheorem x : True := Twin.h\n",
              (0, "not checked again: 2 theorems ("), (1, "rejected by the kernel: Twin.h:")),
    "TwinsTurned": ("module\nimport Twin2\nimport Twin1\ntheorem x : True := Twin.h\n",
                    (0, "not checked again: 2 theorems ("), (1, "rejected by the kernel: Twin.h:")),
    "DuplicateWhere": ("module\nimport Other\ndef f : Nat := g 1 where g (n : Nat) : Nat := n\n", *[(1, DUPLICATE.format("f.g"))] * 2),
    "DuplicateField": ("module\nimport Other\nclass C (n : Nat) where\n  x : Nat\n", *[(1, DUPLICATE.format("C.x"))] * 2),
    "DuplicateParent": ("module\nimport Other\nstructure C where\n  y : Nat\nstructure D extends C where\n  x : Nat\n",
                        *[(1, DUPLICATE.format("D.toC"))] * 2),
    "DuplicatePublic": ("module\nimport Other\npublic theorem f.g : 1 = 1 := rfl\n", *[(1, ": `f.g` has already been declared")] * 2),
}
# The replay has one constant for each name, here `Twin.h` of Twin1.
REPLAYED = {
    "TwinsReplay": "module\nimport Twin1\nimport Twin3\npublic theorem TwinsReplay.t : True := Twin.h\n",
    "TwinsBelow": "module\nimport Twin1\nimport Twin3Mid\npublic theorem TwinsBelow.t : True ∧ True := ⟨Twin.h, Twin3Mid.t⟩\n",
}
REPLAYED_SORRY = {
    "ReplayTwinA": "module\nimport TwinS1\nimport TwinS2\npublic theorem ReplayTwinA.t : True := TwinS.h\n",
    "ReplayTwinB": "module\nimport TwinS2\nimport TwinS1\npublic theorem ReplayTwinB.t : True := TwinS.h\n",
}
REPLAYED_REFUSED = {
    "ReplayDiffParams": "module\nimport Param1\nimport Param2Mid\npublic theorem ReplayDiffParams.t : True ∧ True := ⟨Param.h Nat Nat, Param2Mid.t⟩\n",
    "ReplayDiffTypes": "module\nimport Type1\nimport Type2Mid\npublic theorem ReplayDiffTypes.t : 1 = 1 ∧ 2 = 2 := ⟨SameType.h, Type2Mid.t⟩\n",
    "ReplayDiffNested": "module\nimport Nest1\nimport Nest2Mid\npublic theorem ReplayDiffNested.t : True ∧ True := ⟨(fun _ => trivial) Nest.h, Nest2Mid.t⟩\n",
    "ReplayDiffLiterals": "module\nimport Lit1\nimport Lit2Mid\nimport LitAMid\nset_option debug.skipKernelTC true\npublic theorem ReplayDiffLiterals.t : True ∧ True := ⟨(fun _ => trivial) Lit.h, Lit2Mid.t⟩\n",
}
PARTS = [".olean", ".olean.server", ".olean.private"]


def lean(folder, name, text):
    Path(folder, f"{name}.lean").write_text(text)
    subprocess.run([*LEAN, "-o", f"{name}.olean", f"{name}.lean"], check=True, cwd=folder,
                   env={**os.environ, "LEAN_PATH": str(folder)}, capture_output=True)


def run(command, folder):
    env = {k: v for k, v in os.environ.items() if k != "LEAN_PATH"}
    p = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=folder, env=env)
    return p.returncode, p.stdout


def end(path):
    """The address after a part, which a later part must not go below."""
    data = path.read_bytes()
    return struct.unpack_from("<Q", data, 80)[0] + len(data)


def mixed(folder, loeb, replay, lib):
    """A module whose parts are of two builds is refused, whatever the other one says about a name."""
    failed = []
    base = "module\nprelude\npublic inductive False : Prop\n"
    use = "prelude\nimport P\nimport B\ntheorem x : False := P.t\n"
    for kind, text in MIXED.items():
        d = Path(folder, kind)
        d.mkdir()
        lean(d, "B", base)
        lean(d, "P", "module\nprelude\npublic import B\npublic axiom P.f : False\npublic theorem P.t : False := P.f\n"
                     "public theorem P.two.{u, v} (A : Sort u) (B : Sort v) (h : False) : False := h\n"
                     + ("public unsafe def P.free (h : False) : False := h\n" if kind == "safety" else ""))
        lean(d, "U", "module\n" + use)
        Path(d, "Old.lean").write_text(use)
        good = run([loeb, "check", "U.lean", "--search", "."], d)
        # Lean chooses the address of a module by its name, and the parts have to be in order.
        for i in range(200):
            lean(d, f"Q{i}", "prelude\n" + text)
            data = (d / f"Q{i}.olean").read_bytes()
            if struct.unpack_from("<Q", data, 80)[0] >= end(d / "P.olean.server"):
                break
        shutil.copy(d / f"Q{i}.olean", d / "P.olean.private")
        runs = [run([loeb, "check", file, "--search", ".", *deep], d) for file in ("U.lean", "Old.lean") for deep in ([], ["--deep"])]
        runs += [run([replay, "U", "--search", ".", "--search", lib, *view], d) for view in ([], ["--public"])]
        # The name ends there: `P.t` is also the start of `P.two`.
        what = re.compile(re.escape(f"do not belong together: {WRONG.get(kind, 'P.t')}") + r"(?![\w.])")
        bad = [(status, out) for status, out in runs if status not in (1, 2) or not what.search(out)]
        if good[0] != 0 or "P.f is used by: x" not in good[1] or bad:
            failed.append(f"mixed {kind}")
            print(f"mixed {kind}: {good} {bad}")
    return failed


def shared(folder, loeb, lib):
    """A name means what the module sees that uses it, and a file cannot take a name that it sees."""
    failed = []
    for name, text in SHARED.items():
        lean(folder, name, text)
    for name, (text, *expected) in SHARING.items():
        Path(folder, f"{name}.lean").write_text(text)
        for deep, (status, what) in zip([[], ["--deep"]], expected):
            code, out = run([loeb, "check", f"{name}.lean", "--search", ".", "--search", lib, *deep], folder)
            if code != status or what not in out or (code == 0) != ("checked: " in out):
                failed.append(name)
                print(f"{name} {deep}: exit {code}\n{out}")
    return failed


def missing(folder, loeb):
    """A module without one of its parts is refused. Its theorem would look like an axiom."""
    failed = []
    for part in PARTS[1:]:
        d = Path(folder, f"missing{part}")
        d.mkdir()
        lean(d, "P", "module\nprelude\npublic inductive True : Prop | intro\npublic theorem P.t : True := True.intro\n")
        (d / f"P{part}").unlink()
        (d / "U.lean").write_text("module\nprelude\nimport P\ntheorem x : True := P.t\n")
        for deep in [[], ["--deep"]]:
            code, out = run([loeb, "check", "U.lean", "--search", ".", *deep], d)
            if code != 1 or "checked: " in out or "P.olean" not in out:
                failed.append(f"missing {part}")
                print(f"missing {part} {deep}: exit {code}\n{out}")
    return failed


def objects(data):
    """The offset of each object of a part."""
    at = 96
    while at < len(data):
        size, n, tag = struct.unpack_from("<HBB", data, at + 4)
        yield at
        if tag in (246, 248, 249):
            count = struct.unpack_from("<Q", data, at + 8)[0]
            size = {246: 24 + 8 * count, 248: 24 + n * count, 249: 32 + count}[tag]
        at += (size + 7) & ~7


def damaged(folder, loeb):
    """The default mode does not look at an object that nothing needs. `--deep` looks at all of them."""
    d = Path(folder, "damaged")
    d.mkdir()
    lean(d, "B", "module\nprelude\npublic inductive False : Prop\npublic inductive True : Prop | intro\n")
    # No one sees `Hid` but `P`, and nothing here uses `hid`.
    lean(d, "Hid", "module\nprelude\npublic import B\npublic theorem hid : True := True.intro\n")
    lean(d, "P", "module\nprelude\npublic import B\nimport Hid\npublic theorem P.t : True := True.intro\npublic theorem P.u : True := hid\n")
    (d / "U.lean").write_text("module\nprelude\nimport P\nimport B\ntheorem x : True := P.t\n")
    command = [loeb, "check", "U.lean", "--search", "."]
    failed = [f"undamaged {mode}" for mode in ([], ["--deep"]) if run([*command, *mode], d)[0] != 0]
    for name in ("P", "Hid"):
        unread = 0
        for part in PARTS:
            path = d / (name + part)
            good = path.read_bytes()
            for at in objects(good):
                # 245 is no tag of an object in a file.
                path.write_bytes(good[:at + 7] + b"\xf5" + good[at + 8:])
                status, out = run(command, d)
                deep, said = run([*command, "--deep"], d)
                unread += status == 0
                if deep != 1 or "checked:" in said or status not in (0, 1):
                    failed.append(f"damaged {name}{part} at {at}")
                    print(f"damaged {name}{part} at {at}: {status} {out} --deep {deep} {said}")
            path.write_bytes(good)
        if unread == 0:
            failed.append(f"damaged {name}: every object is read, which makes this no test of --deep")
    return failed


def several(folder, loeb, lib):
    """Several files are checked in processes of their own, which have to know about `--deep`."""
    failed = []
    for deep in [[], ["--deep"]]:
        status, out = run([loeb, "check", "UseUncheckedTheorem.lean", "Standard.lean", "--search", ".", "--search", lib, *deep], folder)
        good = "checked: Standard.lean" in out and ("rejected by the kernel: Unchecked.t" in out) == bool(deep)
        if status != len(deep) or not good:
            failed.append(f"several files {deep}")
            print(f"several files {deep}: exit {status}\n{out}")
    return failed


def public_view(folder, replay, lib):
    """`--public` takes each import below a module as it is, and says which ones."""
    failed = []
    for module, trusted in {"UseUncheckedTheorem": ["Unchecked.t"], "AxTop": ["AxMid.t"]}.items():
        lean(folder, module, FILES[module][0])
        status, out = run([replay, module, "--search", ".", "--search", lib, "--public"], folder)
        rows = [json.loads(line) for line in out.splitlines()]
        found = [r["trusted_imports"] for r in rows if "trusted_imports" in r]
        if status != 0 or found != [trusted] or rows[-1]["totals"]["imports"]["trusted"] != len(trusted):
            failed.append(f"--public {module}")
            print(f"--public {module}: exit {status}\n{out}")
    return failed


def replayed(folder, replay, lib):
    """A theorem that several modules prove is one theorem for the replay, and its axioms combine."""
    failed = []
    for module, text in REPLAYED.items():
        lean(folder, module, text)
        for view in ([], ["--public"], ["--deep"]):
            status, out = run([replay, module, "--search", ".", "--search", lib, *view], folder)
            if status != 0:
                failed.append(f"replay {module}")
                print(f"replay {module} {view}: exit {status}\n{out}")
    for module, text in REPLAYED_SORRY.items():
        lean(folder, module, text)
        for view in ([], ["--public"], ["--deep"]):
            status, out = run([replay, module, "--search", ".", "--search", lib, *view], folder)
            rows = [json.loads(line) for line in out.splitlines()]
            totals = rows[-1]["totals"]["axioms"] if rows and "totals" in rows[-1] else {}
            if status != 0 or totals.get("sorryAx", 0) < 1:
                failed.append(f"replay sorry {module} {view}")
                print(f"replay sorry {module} {view}: exit {status}\n{out}")
    for module, text in REPLAYED_REFUSED.items():
        lean(folder, module, text)
        for view in ([], ["--public"], ["--deep"]):
            status, out = run([replay, module, "--search", ".", "--search", lib, *view], folder)
            if status == 0:
                failed.append(f"replay refused {module} {view}")
                print(f"replay refused {module} {view}: exit {status}\n{out}")
    return failed


def main():
    loeb, replay = str(Path(sys.argv[1]).resolve()), str(Path(sys.argv[2]).resolve())
    lib = subprocess.run([*LEAN, "--print-libdir"], check=True, capture_output=True, text=True).stdout.strip()
    failed = []
    with tempfile.TemporaryDirectory() as folder:
        for name, text in IMPORTS.items():
            lean(folder, name, text)
        for name, (text, status, present, absent) in FILES.items():
            Path(folder, f"{name}.lean").write_text(text)
            for deep in [[], ["--deep"]]:
                code, out = run([loeb, "check", f"{name}.lean", "--search", ".", "--search", lib, *deep], folder)
                expected = status if isinstance(status, tuple) else (status,)
                want, gone = present, absent
                if name.startswith("UseUnchecked"):
                    expected = (1,) if deep else (0,)
                if deep:
                    want = [x for x in present if "not checked again" not in x]
                    gone = absent + ["not checked again"]
                    if name.startswith("UseUnchecked"):
                        want = ["rejected by the kernel: Unchecked."]
                if code not in expected or any(x not in out for x in want) or any(x in out for x in gone):
                    failed.append(name)
                    print(f"{name} {deep}: exit {code}\n{out}")
        failed += shared(folder, loeb, lib) + missing(folder, loeb) + several(folder, loeb, lib) + public_view(folder, replay, lib) + replayed(folder, replay, lib) + mixed(folder, loeb, replay, lib) + damaged(folder, loeb)
    if failed:
        sys.exit(f"failed: {failed}")
    print(f"ok: {len(FILES)} files, each with and without --deep, {len(SHARING)} with shared names, {len(MIXED)} mixed modules, damaged ones, several files, the public view and {len(REPLAYED)} replays")


if __name__ == "__main__":
    main()
