-- lean: accept
-- `have h := e` with a universe that unification finds
theorem t1 {α : Type u} (f : α → Nat) (k : ∀ a, f a = 0 + 1) (a : α) : f a = 1 := by
  have h := k a
  simp_all
theorem t2 (p q : Prop) (h : p ∧ q) : q := by
  have h' := id h
  clear h
  simp_all
theorem t3 (x y z : Nat) (f : Nat → Nat) (h₁ : f x = y) (h₂ : y = z + 0) (h₃ : z = f (x + 0)) : f (f x) = f z := by simp_all
theorem t4 (p q r : Prop) (h₁ : p ↔ q) (h₂ : q ↔ r) (h₃ : r) : p := by simp_all
theorem t5 (a b c : Nat) (h₁ : a = b) (h₂ : b = c) (h₃ : c = 0) (h₄ : a + b + c = d) : d = 0 := by simp_all
theorem t6 (p q r s : Prop) (h₁ : p ∧ (q ∨ r)) (h₂ : ¬ q) (h₃ : r → s) : s ∧ r := by simp_all
theorem t7 (p q : Nat → Prop) (h₁ : ∀ x, p x → q x) (h₂ : p 0) (h₃ : p 1 ∧ True) : q 0 ∧ q 1 := by simp_all
theorem t8 (a b : Nat) (h₁ : a = b) (h₂ : b = 2 ∧ a = 2) (P : Nat → Prop) (h₃ : P (a + b)) : P 4 := by simp_all
theorem w5 (x : Nat) (h : 0 < x) : x.pred.succ = x := by
  have := Nat.succ_pred_eq_of_pos h
  simp_all
