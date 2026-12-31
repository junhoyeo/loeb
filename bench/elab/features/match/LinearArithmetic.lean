/-! `simp +arith` on natural numbers: normal forms of relations and sums. -/

theorem le_var (a b n : Nat) : a + 2 ≤ n + b + a + 3 := by simp +arith only
theorem le_open (ts n : Nat) : ts ≤ 1 + n + ts := by simp +arith
theorem lt_next (a b : Nat) (h : a ≤ b) : a + 1 < b + 2 := by simp +arith; exact h
theorem not_le (a b : Nat) (h : ¬ a + 1 ≤ b) : b + 3 ≤ a + 3 := by simp +arith at h; simp +arith; exact h
theorem not_lt (a b : Nat) (h : ¬ a < b) : b ≤ a := by simp +arith only at h; exact h
theorem not_gt (a b : Nat) (h : ¬ a + 0 > b) : a ≤ b := by simp +arith at h; exact h
theorem unsat (a : Nat) : ¬ a + 2 ≤ a := by simp +arith
theorem eq_unsat (a b : Nat) (h : a + b + 1 = b + a) : False := by simp +arith at h
theorem eq_cancel (a b c : Nat) (h : a + b = c) : a + b + 3 = 1 + c + 2 := by simp +arith; exact h
theorem scaled (a b : Nat) (h : 2 * b = a) : 3 * a + 2 * b + 1 = a + 1 + b * 2 + 2 * (b * 2) := by simp +arith; omega
theorem sum (f : Nat → Nat) (a b : Nat) : f (a + 1 + b + a) = f (b + 2 * a + 1) := by simp +arith
theorem nested (f : Nat → Nat) (a b : Nat) : f (a + (b + a) * 2) + f (b + b) = f (b + b) + f (3 * a + 2 * b) := by simp +arith
theorem succ (a b : Nat) (h : b ≤ a) : Nat.succ b ≤ a.succ := by simp +arith; exact h
theorem product (a b c : Nat) (h : a * b ≤ c) : a * b + a * b ≤ c + b * a := by
  simp +arith [Nat.mul_comm b a]; exact h
theorem many (a b c d e f g : Nat) (h : a + c ≤ e + g) : g + f + e + d + c + b + a ≤ 2 * g + f + 2 * e + d + b := by
  simp +arith; exact h
theorem size (xs : List Nat) (x : Nat) : sizeOf xs < sizeOf (x :: xs) := by simp +arith
theorem size_of (a : Nat) (as : List Nat) : sizeOf a < 1 + sizeOf a + sizeOf as := by simp +arith
theorem ands (a b : Nat) (h : a ≤ b) : a < b + 1 ∧ (a + 1 = 1 + a ∨ b = 0) := by simp +arith; exact h
theorem under (P : Nat → Prop) (h : ∀ n, P (2 * n + 1)) : ∀ n, 0 < n + 1 → P (n + 1 + n) := by simp +arith; exact h
