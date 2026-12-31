-- lean: accept
theorem probe (f : Nat → Nat) (h : ∀ {a b : Nat}, f a = f b ↔ a = b) (a b : Nat) : f a = f b ↔ a = b := by simp [h]
