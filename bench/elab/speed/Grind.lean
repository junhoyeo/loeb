theorem trans_eq (a b c : Nat) (f : Nat → Nat) (h₁ : a = b) (h₂ : b = c) : f a = f c := by grind
theorem modus (p q r : Prop) (h₁ : p → q) (h₂ : q → r) (hp : p) : r := by grind
theorem split_or (p q : Prop) (h : p ∨ q) (hp : ¬p) : q := by grind
theorem congr_two (f : Nat → Nat → Nat) (a b : Nat) (h : a = b) : f a b = f b a := by grind
theorem if_same (c : Prop) [Decidable c] (a : Nat) : (if c then a else a) = a := by grind
