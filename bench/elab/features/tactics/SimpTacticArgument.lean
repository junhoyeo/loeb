-- lean: accept
theorem probe (p : Nat → Prop) (h : ∀ (n : Nat) (_ : 0 ≤ n := by exact Nat.zero_le _), p n) : p 3 := by simp [h 3]
