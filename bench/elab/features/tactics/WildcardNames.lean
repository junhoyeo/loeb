-- lean: accept

-- The wildcard alternative names the fields of every constructor that it covers.
theorem quot {α : Type} {r : α → α → Prop} {p : Quot r → Prop} (h : ∀ a, p (Quot.mk r a)) (q : Quot r) : p q := by
  induction q using Quot.ind with | _ a
  exact h a

theorem succ (n : Nat) (h : n ≠ 0) : 0 < n := by
  cases n with
  | zero => exact absurd rfl h
  | _ m => exact Nat.succ_pos m

theorem recursive (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | _ m ih => rw [← Nat.add_assoc, ih]

theorem either (p q : Prop) (h : p ∨ q) : q ∨ p := by
  cases h with
  | inl hp => exact Or.inr hp
  | _ hq => exact Or.inl hq

theorem both (p : Prop) (h : p ∨ p) : p := by
  cases h with | _ hp => exact hp
