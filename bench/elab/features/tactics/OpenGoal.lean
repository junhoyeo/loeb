-- lean: reject
theorem probe (p q : Prop) (h : p) : p ∧ q := by constructor; exact h
