-- lean: accept
theorem s1 (p q r : Prop) (h : p → q → r) (hp : p) (hq : q) : r := by
  specialize h _ hq
  · exact hp
  · exact h
theorem s2 (p q r : Prop) (h : p → q → r) (hp : p) (hq : q) : r := by
  specialize h ?a ?b
  · exact hp
  · exact hq
  · exact h
theorem s3 (h : ∀ x y : Nat, x = y → y = 3 → x = 3) (a : Nat) (ha : a = 3) : a = 3 := by
  specialize h _ _ ha rfl
  exact h
theorem s4 (h : ∀ x y : Nat, x < y → x ≤ y) : 1 ≤ 2 := by
  specialize h _ _ (by exact Nat.lt_succ_self 1)
  exact h
theorem s5 (h : ∀ x y : Nat, x = y → y = x) (a b : Nat) (k : a = b) : b = a := by
  specialize h a _ k
  exact h
theorem s6 (h : ∀ x y : Nat, x = y ∨ x ≠ y) : ∀ a : Nat, a = a := by
  specialize h _ 3
  · exact 4
  intro a; rfl
theorem s7 (f : ∀ n : Nat, n = n → Nat → n = n) : 2 = 2 := by
  specialize f 2 (by rfl)
  exact f 3
theorem r1 (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  refine' ⟨_, _⟩
  · exact hp
  · exact hq
theorem r2 (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  refine' And.intro _ hq
  exact hp
def r3 (α : Type) (f : ∀ β : Type, β → β) (a : α) : α := by
  refine' f _ a
theorem r4 : ∀ n : Nat, n = n := by
  refine' fun n => _
  rfl
theorem r5 : ∃ n : Nat, n = 3 := by
  refine' ⟨_, _⟩
  exact 3
  rfl
theorem r6 (a b : Nat) (h : a = b) : b = a := by
  refine' Eq.trans _ (Eq.refl _)
  refine' h.symm
theorem r7 (a b : Nat) (h : a = b) : b = a ∧ a = b := by
  refine' ⟨?x, _⟩
  case x => exact h.symm
  exact h
