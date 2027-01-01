-- lean: accept

-- `simp` uses the theorem `pick.congr_simp` that `grind` has declared.
def pick (n : Nat) (h : 0 < n) : Nat := n
theorem first (a b : Nat) (h : a = b) (p : 0 < a) (q : 0 < b) : pick a p = pick b q := by grind
theorem second (a b : Nat) (h : a = b) (p : 0 < a) : pick a p = pick b (h ▸ p) := by simp [h]
