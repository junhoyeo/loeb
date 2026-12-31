module
public import Init
theorem omegaDiv (n : Nat) (h : n < 100) : n / 7 < 15 := by omega
theorem grindText (s : String) (h : s = "abc") : "abc" = s := by grind
-- The first attempt makes the matcher too, and is undone when `omega` is called.
theorem matchOmega (n : Nat) (h : n < 5) : n < (match n with | 0 => 6 | _+1 => 6) ∨ n < 6 := by
  right; omega
-- The compiled session makes `casesOn` of this type before `grind` runs.
inductive Reach (r : Nat → Nat → Prop) (a : Nat) : Nat → Prop
  | refl : Reach r a a
  | tail {b c : Nat} : Reach r a b → r b c → Reach r a c
theorem grindReach (r : Nat → Nat → Prop) (a b : Nat) (h : a = b) : b = a := by grind
