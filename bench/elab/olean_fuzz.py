#!/usr/bin/env python3
"""Damage imported .olean files and run `loeb check`, which checks an object when it reads it.

    python3 bench/elab/olean_fuzz.py --loeb .build/loeb --out .build/olean-fuzz.json

Three modules: a small one with a private proof, Init.Prelude, and Init.Notation, whose syntax and
macros the check of a user file reads. A run changes one byte or cuts one part, and must end with the
output for the good file or with an error (exit code 1 or 3) that is no crash. A changed byte can
also be content, such as a letter of a name; the file is then well-formed and has other content, and
the program prints what it did.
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
import subprocess
import tempfile

LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
PARTS = (".olean", ".olean.server", ".olean.private")
SMALL = """module
prelude
public inductive False : Prop
public inductive True : Prop | intro
public theorem Small.t : True := True.intro
public theorem Small.u : True := Small.t
public inductive Small.Two : Prop | left | right
public theorem Small.id {a : Prop} (h : a) : a := h
"""
CASES = {
    "Small": """prelude
import Small
theorem x : True := Small.u
theorem y : True := Small.id x
theorem z : Small.Two := Small.Two.right
""",
    "Init.Prelude": """prelude
import Init.Prelude
theorem x (a b : Nat) (h : Eq a b) : Eq b a := h.symm
def two : Nat := Nat.succ (Nat.succ Nat.zero)
theorem y (p q : Prop) (h : And p q) : And q p := And.intro h.right h.left
instance : Inhabited Nat := Inhabited.mk two
""",
    "Init.Notation": """prelude
import Init.Notation
theorem x (p q : Prop) (h : p ∧ q) : q ∧ p := And.intro h.right h.left
theorem y (a b : Nat) (h : a = b) : b = a := h.symm
theorem z (a : Nat) : a + 1 = a + 1 := rfl
""",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", required=True, type=lambda p: str(Path(p).resolve()))
    ap.add_argument("--bytes", type=int, default=10500)
    ap.add_argument("--cuts", type=int, default=1050)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    lib = Path(subprocess.check_output([*LEAN, "--print-libdir"], text=True).strip())
    env = {k: v for k, v in os.environ.items() if k != "LEAN_PATH"}
    rng, rows = random.Random(args.seed), []
    with tempfile.TemporaryDirectory(prefix="olean-fuzz-") as tmp:
        good = Path(tmp) / "good"
        good.mkdir()
        (good / "Small.lean").write_text(SMALL)
        subprocess.run([*LEAN, "-o", "Small.olean", "Small.lean"], cwd=good, check=True)
        for module, source in CASES.items():
            stem = module.replace(".", "/")
            root = Path(tmp) / module
            (root / "0" / stem).parent.mkdir(parents=True)
            origin = good if module == "Small" else lib
            for part in PARTS:
                shutil.copy(origin / (stem + part), root / "0" / (stem + part))
            for worker in range(1, args.jobs):
                shutil.copytree(root / "0", root / str(worker))
            parts = {p: (root / "0" / (stem + p)).read_bytes() for p in PARTS}

            def check(worker):
                # The damaged module hides the good one; its imports come from Lean.
                user = root / str(worker) / "User.lean"
                user.write_text(source)
                command = [args.loeb, "check", str(user), "--search", str(root / str(worker))]
                command += [] if module == "Small" else ["--search", str(lib)]
                try:
                    p = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=args.timeout, env=env)
                except subprocess.TimeoutExpired:
                    return "timeout", ""
                return p.returncode, (p.stdout + p.stderr).replace(str(root / str(worker)) + "/", "")
            want = check(0)
            print(module, "good file:", want, {p: len(b) for p, b in parts.items()}, flush=True)
            if want[0] != 0:
                raise SystemExit("the good file is not accepted")
            jobs = []
            for i in range(args.bytes // len(CASES)):
                part = PARTS[i % len(PARTS)]
                data = parts[part]
                # Half of the changes hit the end of the part, where its tables are: most other objects are
                # not read in a run.
                at = rng.randrange(len(data) * 9 // 10 if i % 2 else 0, len(data))
                old = data[at]
                new = rng.choice([v for v in {old ^ 1, old ^ 8, old ^ 128, (old + 1) % 256, 0, 255} if v != old])
                jobs.append(("byte", part, at, new))
            for i in range(args.cuts // len(CASES)):
                part = PARTS[i % len(PARTS)]
                at = rng.randrange(len(parts[part]))
                jobs.append(("cut", part, at - at % 8 if i % 2 else at, 0))

            def work(worker):
                out = []
                for kind, part, at, new in jobs[worker::args.jobs]:
                    path, data = root / str(worker) / (stem + part), parts[part]
                    path.write_bytes(data[:at] if kind == "cut" else data[:at] + bytes([new]) + data[at + 1:])
                    code, text = check(worker)
                    path.write_bytes(data)
                    result = "same" if (code, text) == want else "other output" if code == 0 else \
                        "error" if code in (1, 3) else "crash" if code != "timeout" else "timeout"
                    out.append({"module": module, "kind": kind, "part": part, "at": at, "new": new,
                                "result": result, "exit": code, "named": stem in text, "text": text[:300]})
                return out
            with ThreadPoolExecutor(args.jobs) as pool:
                found = [r for rs in pool.map(work, range(args.jobs)) for r in rs]
            rows += found
            for kind in ("byte", "cut"):
                own = [r for r in found if r["kind"] == kind]
                print(" ", kind, len(own), dict(Counter(r["result"] for r in own)), "errors that name the file:",
                      sum(r["named"] for r in own if r["result"] == "error"), flush=True)
            unnamed = Counter(re.sub(r"\d+", "N", r["text"]) for r in found if r["result"] == "error" and not r["named"])
            for text, n in unnamed.most_common(12):
                print("    without a name:", n, text.strip()[:200])
            for r in [r for r in found if r["result"] not in ("same", "error")][:20]:
                print("    ", r["result"], json.dumps(r)[:500])
    if args.out:
        args.out.write_text("\n".join(map(json.dumps, rows)) + "\n")
    raise SystemExit(any(r["result"] in ("crash", "timeout", "other output") for r in rows))


if __name__ == "__main__":
    main()
