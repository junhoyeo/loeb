-- lean: accept
theorem probe (l : List Nat) (a : Nat) (h : List.Sublist l [a]) : l.length ≤ 1 := by
  rcases h with (_ | _)
  · rename_i h; cases h; exact Nat.zero_le _
  · rename_i h; cases h; exact Nat.le_refl _
