-- The commands behind `irreducible_def`. The hidden names show the macro scope that Lean takes.
import Mathlib.Tactic.IrreducibleDef
irreducible_def plus (a b : Nat) : Nat := a + b
/-- doc -/
irreducible_def konst : Nat := 42
theorem use (a : Nat) : plus a 0 = a := by simp [plus_def]
theorem use2 (a b : Nat) : plus a b = a + b := by rw [plus_def]
section
variable {T : Type} [Add T] (x : T) {n m : Nat}
set_option linter.unusedVariables false in
/-- doc -/
irreducible_def one (a : T) : T := a + x
variable (n) (q : Nat) in
irreducible_def three : Nat := n + q
variable [Mul T] in
irreducible_def times (a : T) : T := a * a
open Nat in
set_option linter.unusedVariables false in
@[simp] protected irreducible_def Foo.two.{u} (lemma := bar) (α : Type u) : Type u := α
private irreducible_def hid : Nat := 3
noncomputable irreducible_def nc (h : Nonempty T) : T := Classical.choice h
irreducible_def byCases : Nat → Nat
  | 0 => 1
  | k+1 => k
theorem use3 (a : T) : one x a = a + x := by rw [one_def]
end
-- The equation of `simp`, `rw` and `unfold` for such a name.
theorem bySimp (a b : Nat) : plus a b = a + b := by simp only [plus]
theorem byRw (a b : Nat) : plus a b = a + b := by rw [plus]
