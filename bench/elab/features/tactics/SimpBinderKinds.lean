-- lean: accept
theorem probe (p q r : Nat → Prop) (h1 : ∀ n, p n ↔ ∀ {a : Nat}, a ≤ n → r a) (h2 : ∀ n, q n ↔ ∀ b : Nat, b ≤ n → r b) (n : Nat) : p n ↔ q n := by simp only [h1, h2]
