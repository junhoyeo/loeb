-- lean: accept
module
public import Mathlib.Data.List.TFAE
public import Mathlib.Data.Fin.Basic
public section
theorem a1 : 3 ≠ 0 := by decide +kernel
theorem a2 : 3 ≠ 0 ∧ 2 < 5 := ⟨by decide +kernel, by decide +kernel⟩
theorem a3 : 2 < 5 := by first | decide +kernel | fail "no"
theorem a4 (h : 0 ≠ 0 → False) : True := by first | (exfalso; revert h; decide +kernel) | trivial
theorem a5 (x : Fin 5) : x.val < 5 := by decide +revert
theorem a6 (x y : Fin 3) (z : Nat) (h : x < y) : y ≠ 0 := by decide +revert
theorem a7 (x y : Fin 3) (h : x < y) : y ≠ 0 := by decide +revert +kernel
theorem a8 (b : Bool) : let c := !b; c ≠ b := by intro c; decide +revert
theorem a9 (b : Bool) : True ∧ b = b := by have c := b; constructor; trivial; decide +revert
theorem b1 (a b : Bool) (h : a = true) (k : b = true) : (a && b) = true := by decide +revert
theorem b2 : 2 + 2 = 4 := by decide -kernel
theorem b3 : 2 + 2 = 4 := by decide (kernel := true)
def b4 : {n : Nat // n < 9} := ⟨3, by decide +kernel⟩
def b5 : Fin 9 := ⟨4, by decide +kernel⟩
theorem b6 {p q r : Prop} (h : [p, q, r].TFAE) : p ↔ r := h.out 1 3
theorem b7 {p q r : Prop} (h : [p, q, r].TFAE) : q ↔ r := h.out 2 3
theorem b8 {p q r : Prop} (h : [p, q, r].TFAE) : (q ↔ r) ∧ (p ↔ r) := ⟨h.out 2 3, h.out 1 3⟩
theorem b9 : ∃ n : Nat, n < 3 := by refine ⟨2, ?_⟩; decide +kernel
theorem c1 : Nat.gcd 12 18 = 6 := by decide +kernel
theorem c2 : (List.range 20).length = 20 := by decide +kernel
theorem c3 : ∀ x : Fin 7, x.val < 8 := by decide +kernel
instance c4 : Inhabited {n : Nat // n ≠ 7} := ⟨⟨3, by decide +kernel⟩⟩
