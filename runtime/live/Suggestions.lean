/-! Tactics that suggest a replacement read the source at the positions of their syntax. -/
theorem searched : 1 = 1 := by
  exact?
-- é moves the bytes that follow.
theorem «é» (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
    constructor <;> exact?
theorem simplified (xs : List Nat) : xs ++ [] = xs := by simp?
