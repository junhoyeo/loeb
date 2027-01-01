theorem one : ∀ a b : Nat, a < b → a + 1 ≤ b := by
  intro a b
  intro
  omega

theorem named : ∀ a b : Nat, a < b → a + 1 ≤ b := by
  intro a b h
  omega

theorem two : ∀ a b : Nat, a < b → (a + 1 ≤ b ∧ a ≤ b) := by
  intro a b
  intro
  constructor
  · omega
  · omega
