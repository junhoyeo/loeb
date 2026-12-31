structure P where
  x : Nat
  y : Nat

inductive Color where
  | red | green

theorem afterStructure (a b : Nat) (h : a < b) : a + 1 ≤ b := by omega
theorem afterInductive (p q : Prop) (hp : p) (h : p → q) : q := by grind
theorem wrongGoal (a b : Nat) (h : a ≤ b) : a < b := by omega
