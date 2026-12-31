#!/usr/bin/env python3
"""The cost of one more theorem for each tactic, in Lean and in Loeb.

usage: runtime/aot_goals.py LOEB_ELAB [GOAL,..], with Lean's library and Mathlib in LEAN_PATH.
Each goal is proved 4 times and many times in a file of its own; the difference has no start in it.
Compare the instructions: the CPU time needs a machine without other work.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
GOALS = [
    ("aesop1", "Aesop Mathlib.Tactic.Common",
     "(p q r : Prop) (h1 : p → q) (h2 : q → r) (hp : p) : r ∧ q ∧ p := by\n  aesop"),
    ("aesop2", "Aesop Mathlib.Tactic.Common",
     "{α : Type} (l : List α) (h : l ≠ []) : ∃ x, x ∈ l := by\n  cases l <;> aesop"),
    ("fieldsimp1", "Mathlib.Tactic.FieldSimp Mathlib.Tactic.Ring Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     "(x y : ℚ) (hx : x ≠ 0) (hy : y ≠ 0) : 1/x + 1/y = (x + y)/(x*y) := by\n  field_simp\n  ring"),
    ("gcongr1", "Mathlib.Tactic.GCongr Mathlib.Tactic.Positivity Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     "(a b c d x : ℚ) (hx : 0 ≤ x) (h1 : a ≤ b) (h2 : c ≤ d) : x*a + c ≤ x*b + d := by\n  gcongr"),
    ("gcongr2", "Mathlib.Tactic.GCongr Mathlib.Tactic.Positivity Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     "(a b n : ℕ) (h : a ≤ b) : (a + 3)^n * 2 ≤ (b + 3)^n * 2 := by\n  gcongr"),
    ("grind1", "Batteries.Data.List.Lemmas Mathlib.Data.List.Defs Mathlib.Tactic.Common",
     "{ι : Type*} [BEq ι] [LawfulBEq ι] {l : List ι} {i : ℕ} (hi : i < l.length) :\n"
     "    List.Perm (l.erase l[i]) (l.eraseIdx i) := by\n  induction l generalizing i with\n"
     "  | nil => simp\n  | cons a l IH => cases i with grind"),
    ("grind2", "Mathlib.Logic.Relation",
     "{α : Type*} {r : α → α → Prop} [IsTrans α r]\n"
     "    (h : ∀ a b c, r a b → r a c → Relation.Join r b c) : IsTrans α (Relation.Join r) := by\n"
     "  grind [isTrans_def, Relation.Join]"),
    ("linarith1", "Mathlib.Tactic.Linarith Mathlib.Algebra.Order.Ring.Rat",
     "(x y z : ℚ) (h1 : 2*x + y ≤ 4) (h2 : x - y ≤ 2) (h3 : z ≤ 0) : 3*x + z ≤ 6 := by\n  linarith"),
    ("linarith2", "Mathlib.Tactic.Linarith Mathlib.Algebra.Order.Ring.Rat",
     "(a b c d : ℚ) (h1 : a < b) (h2 : b < c) (h3 : c < d) (h4 : 0 < a) : 0 < a + b + c + d := by\n  linarith"),
    ("nlinarith1", "Mathlib.Tactic.Linarith Mathlib.Algebra.Order.Ring.Rat",
     "(a b : ℚ) : 2*a*b ≤ a^2 + b^2 := by\n  nlinarith [sq_nonneg (a - b)]"),
    ("nlinarith2", "Mathlib.Tactic.Linarith Mathlib.Algebra.Order.Ring.Rat",
     "(a b c : ℚ) : a*b + b*c + c*a ≤ a^2 + b^2 + c^2 := by\n  nlinarith [sq_nonneg (a - b), sq_nonneg (b - c), sq_nonneg (c - a)]"),
    ("nlinarith3", "Mathlib.Tactic.Linarith Mathlib.Algebra.Order.Ring.Rat",
     "(x y : ℚ) (hx : 0 < x) (hy : 0 < y) (h : x < y) : x^2 < y^2 := by\n  nlinarith"),
    ("normnum1", "Mathlib.Tactic.NormNum Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     ": (1234567 * 7654321 : ℤ) = 9449772114007 := by\n  norm_num"),
    ("normnum2", "Mathlib.Tactic.NormNum Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     ": (3/7 + 2/5 : ℚ) < 29/34 + 1 := by\n  norm_num"),
    ("normnum3", "Mathlib.Tactic.NormNum.Prime",
     ": Nat.Prime 10007 := by\n  norm_num"),
    ("omega1", "Mathlib.Tactic.Common Mathlib.Data.Nat.Notation",
     "(a b c : ℕ) (h : a + b < c) (h2 : c < 2*a) : b < a := by\n  omega"),
    ("positivity1", "Mathlib.Tactic.Positivity Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     "(a b : ℚ) (ha : 0 < a) : 0 < a^2 + b^2 + 3*a := by\n  positivity"),
    ("positivity2", "Mathlib.Tactic.Positivity Mathlib.Algebra.Order.Ring.Rat Mathlib.Algebra.Order.Field.Basic",
     "(x y : ℚ) (hx : 0 < x) (hy : 0 ≤ y) : 0 ≤ x*y/(x + y) + |x - y| := by\n  positivity"),
    ("ring1", "Mathlib.Tactic.Ring Mathlib.Algebra.Order.Ring.Rat",
     "(a b c : ℤ) : (a + b + c)^3 = a^3 + b^3 + c^3 + 3*(a+b)*(b+c)*(c+a) := by\n  ring"),
    ("ring2", "Mathlib.Tactic.Ring Mathlib.Algebra.Order.Ring.Rat",
     "{R : Type*} [CommRing R] (x y : R) : (x + y)^4 - (x - y)^4 = 8*x^3*y + 8*x*y^3 := by\n  ring"),
    ("ring3", "Mathlib.Tactic.Ring Mathlib.Algebra.Order.Ring.Rat",
     "(a b c d : ℚ) : (a*c - b*d)^2 + (a*d + b*c)^2 = (a^2 + b^2)*(c^2 + d^2) := by\n  ring"),
    ("simp1", "Mathlib.Tactic.Common Mathlib.Data.Nat.Notation",
     "(a b : ℕ) (l : List ℕ) (h : a = b) : (a :: l).length + 0 = (b :: l).length := by\n  simp [h]"),
]


def run(command, text, directory):
    path = Path(directory) / "Goal.lean"
    path.write_text(text)
    p = subprocess.run(["/usr/bin/time", "-l", *command, str(path)], text=True, capture_output=True)
    if command == LEAN:
        failed = p.returncode != 0
    else:
        rows = [json.loads(line) for line in p.stdout.splitlines()][1:]
        failed = not rows or any(c["status"] != "ok" for c in rows)
    if failed:
        sys.exit(f"{command[-1]} does not prove the goal: {text[:300]}")
    user, system = map(float, re.search(r"([\d.]+) user\s+([\d.]+) sys", p.stderr).groups())
    return int(re.search(r"(\d+)\s+instructions retired", p.stderr)[1]), user + system


def cost(command, name, imports, body, many, directory):
    header = "".join(f"import {m}\n" for m in imports.split())
    few, all_ = (run(command, header + "".join(f"theorem {name}_{i} {body}\n" for i in range(n)), directory)
                 for n in (4, many))
    return (all_[0] - few[0]) / (many - 4) / 1e6, (all_[1] - few[1]) / (many - 4) * 1000


def main():
    wanted = sys.argv[2].split(",") if len(sys.argv) > 2 else [g[0] for g in GOALS]
    loeb = [os.path.abspath(sys.argv[1])]
    print("| Goal | Lean | L\u00f6b | Ratio |\n| --- | --- | --- | --- |")
    with tempfile.TemporaryDirectory() as directory:
        for name, imports, body in GOALS:
            if name in wanted:
                a, b = cost(LEAN, name, imports, body, 100, directory), cost(loeb, name, imports, body, 12, directory)
                print(f"| {name} | {a[0]:.0f} M, {a[1]:.0f} ms | {b[0]:.0f} M, {b[1]:.0f} ms | {b[0] / a[0]:.1f} |", flush=True)


if __name__ == "__main__":
    main()
