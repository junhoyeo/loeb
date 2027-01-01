-- lean: accept
theorem x1 (h : 0 = 2) : 3 = 4 := by cases h
theorem x2 (h : 2 = 0) : 3 = 4 := by cases h
theorem x3 (n : Nat) (h : n + 1 = 0) : 3 = 4 := by cases h
theorem x4 (n : Nat) (h : 0 = Nat.succ n) : 3 = 4 := by cases h
theorem x5 (n : Nat) (h : (fun x => x + 1) n = 0) : 3 = 4 := by cases h
theorem x6 (h : some 1 = none) : 3 = 4 := by cases h
theorem x7 (h : id (some 1) = none) : 3 = 4 := by cases h
theorem x8 (h : true = false) : 3 = 4 := by cases h
theorem x9 (l : List Nat) (h : [] = 1 :: l) : 3 = 4 := by cases h
theorem x10 (l : List Nat) (h : [] = [1] ++ l) : 3 = 4 := by cases h
theorem x11 (h : 3 = 5) : 3 = 4 := by cases h
theorem x12 (h : ¬ 0 = 2) (k : 0 = 2) : 3 = 4 := by rcases k
theorem x13 (n : Nat) (h : some (n + 1) = some 0) : 3 = 4 := by cases h
theorem x14 (h : ∃ x, x = 0 ∧ x = 2) : 3 = 4 := by obtain ⟨x, rfl, h⟩ := h; cases h
inductive Ev : Nat → Prop | z : Ev 0 | s (n) : Ev n → Ev (n + 2)
theorem x15 (h : Ev 1) : 3 = 4 := by cases h
theorem x16 (h : Ev 3) : 3 = 4 := by cases h with | s n h => cases h
