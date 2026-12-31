-- lean: accept

-- The number in `viaHead._simp_1_4` counts the splitter of the imported matcher and both equations.
theorem sums : 1 + 2 = 2 + 1 := rfl
theorem viaHead (l : List Nat) : List.head? l = List.head? l ∧ 1 + 2 = 2 + 1 := by
  simp only [List.head?, ← sums, and_self]
