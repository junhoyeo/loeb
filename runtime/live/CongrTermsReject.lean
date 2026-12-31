import Mathlib.Tactic.TermCongr
-- Lean refuses each of these.
theorem x1 {a b c d : Nat} (h : a = b) (hc : b + 1 = d) : c + 1 = d := Eq.trans congr($h + 1) hc
theorem x2 {a b : Nat} (h : a = b) (hc : b + 2 = 5) : a + 1 = 5 := Eq.trans congr($h + 1) hc
theorem x3 {a b : Nat} (hc : b = 5) : a = 5 := Eq.trans congr($a) hc
