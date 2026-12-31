theorem lt_of_numbers : 17 < 42 := by decide
theorem not_even : ¬ (7 % 2 = 0) := by decide
theorem all_small : ∀ n : Fin 20, n.val * n.val < 400 := by decide
theorem list_mem : 3 ∈ [1, 2, 3, 4] := by decide
theorem bool_cases : ∀ a b : Bool, (a && b) = (b && a) := by decide
