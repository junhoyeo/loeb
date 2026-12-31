module
public import Init
theorem omegaDiv (n : Nat) (h : n < 100) : n / 7 < 15 := by omega
theorem grindText (s : String) (h : s = "abc") : "abc" = s := by grind
-- The first attempt makes the matcher too, and is undone when `omega` is called.
theorem matchOmega (n : Nat) (h : n < 5) : n < (match n with | 0 => 6 | _+1 => 6) ∨ n < 6 := by
  right; omega
