theorem lt_succ (a b : Nat) (h : a < b) : a + 1 ≤ b := by omega
theorem between (a b c : Int) (h₁ : a < b) (h₂ : b < c) : a + 2 ≤ c := by omega
theorem half (n : Nat) (h : n % 2 = 1) : 2 * (n / 2) + 1 = n := by omega
theorem cases_of_le (n : Nat) (h : n ≤ 2) : n = 0 ∨ n = 1 ∨ n = 2 := by omega
theorem no_solution (x y : Int) (h : 4 * x + 6 * y = 5) : False := by omega
