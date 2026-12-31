theorem a1 (n : Nat) (h : n = 2) : n + 3 = 5 := by simp [h]
theorem a2 (n : Nat) (h : n = 2) : n + 3 = 5 := by simp; exact h
theorem a3 (n : Nat) : ¬ (n + 7 = 5) := by simp
theorem a4 (n m : Nat) (h : n = m + 2) : n + 3 = m + 5 := by simp; exact h
theorem a5 (n m : Nat) (h : n + 2 = m) : n + 5 = m + 3 := by simp; exact h
theorem b1 (n : Nat) (h : n ≤ 2) : n + 3 ≤ 5 := by simp; exact h
theorem b2 (n : Nat) : ¬ (n + 7 ≤ 5) := by simp
theorem b3 (n : Nat) (h : 2 ≤ n) : 5 ≤ n + 3 := by simp; exact h
theorem b4 (n m : Nat) (h : n ≤ m + 2) : n + 3 ≤ m + 5 := by simp; exact h
theorem c1 : (2 : Nat) ^ 10 = 1024 := by simp
theorem c2 (n m : Nat) (h : n = m) : n + 5 - 5 = m := by simp; exact h
theorem c3 (n m : Nat) (h : n + 2 = m) : n + 5 - 3 = m := by simp; exact h
theorem d1 : ((3 : Nat) : Int) = 3 := by simp
theorem d2 (x : Int) (h : x = 5) : x = 2 + 3 := by simp; exact h
theorem d3 : ¬ ((2 : Int) = 3) := by simp
theorem d4 (x : Int) (h : x = -5) : x = 2 * (-3) + 1 := by simp; exact h
