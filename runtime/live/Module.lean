module
public import Init
theorem omegaDiv (n : Nat) (h : n < 100) : n / 7 < 15 := by omega
theorem grindText (s : String) (h : s = "abc") : "abc" = s := by grind
