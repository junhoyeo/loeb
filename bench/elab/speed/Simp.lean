theorem add_zero_mul (a : Nat) : (a + 0) * 1 = a := by simp
theorem append_nil_length (xs : List Nat) : (xs ++ []).length = xs.length := by simp
theorem and_true_iff (p : Prop) : (p ∧ True) ↔ p := by simp
theorem map_id_length (xs : List Nat) : (xs.map id).length = xs.length := by simp
theorem use_hypothesis (a b : Nat) (h : a = b) : a + 0 = b := by simp [h]
