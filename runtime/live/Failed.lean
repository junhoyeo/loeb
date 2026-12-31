axiom P : Nat → Prop
axiom Q : Nat → Prop
axiom base : P 0

-- Each failed command is followed by a `grind` that does not need it and by one that does.
theorem failedTheorem : P 1 := by grind
theorem afterTheorem (h : P 2) : P 2 := by grind
theorem needsTheorem : P 1 := by grind
theorem usesTheorem : P 1 := failedTheorem

@[simp, grind] theorem failedSimp (n : Nat) : Q n := by grind
theorem afterSimp (p q : Prop) (h : p ∧ q) : q ∧ p := by grind
theorem needsSimp : Q 3 := by grind

class Good (α : Type) : Prop where
  all : ∀ n, P n
instance failedInstance : Good Nat := ⟨by grind⟩
theorem afterInstance (a b : Nat) (h : a = b) : b = a := by grind
theorem needsInstance : Good Nat := by grind

-- Nothing can need this one: a use of it does not parse.
notation "" x => Nat.succ x
theorem afterNotation (p : Prop) (h : p) : p := by grind
