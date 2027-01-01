-- lean: accept
theorem n1 : Nat.log2 8 = 3 := by simp
theorem n2 (x : Bool) (h : x = true) : ((3 : Nat) == 3) = x := by simp [h]
theorem n3 (x : Bool) (h : x = false) : ((3 : Nat) == 4) = x := by simp [h]
theorem n4 (x : Bool) (h : x = true) : ((3 : Nat) != 4) = x := by simp [h]
theorem n5 (x : Bool) (h : x = false) : ((3 : Nat) != 3) = x := by simp [h]
theorem n6 (f : Nat → Nat) (h : f 2 = 1) : f (Nat.log2 5) = 1 := by simp [h]
theorem n7 (f : Bool → Nat) (h : f true = 1) : f ((3 : Nat) == 3) = 1 := by dsimp; exact h
theorem n8 (f : Bool → Nat) (h : f false = 1) : f ((3 : Nat) != 3) = 1 := by dsimp only [Nat.reduceBNe]; exact h
theorem n9 (a : Nat) (f : Bool → Nat) (h : f false = 1) : f ((a+1 : Nat) == 0) = 1 := by simp [h]
theorem o1 (a : Nat) : Nat.succ 4 = 5 := by simp
theorem o2 (a : Nat) (f : Bool → Nat) (h : ∀ b, f b = 1) : f ((a+3 : Nat) == 5) = 1 := by simp; exact h _
theorem o3 (a : Nat) (f : Bool → Nat) (h : ∀ b, f b = 1) : f ((a+3 : Nat) != 5) = 1 := by simp; exact h _
theorem o4 (a : Nat) (f : Bool → Nat) (h : ∀ b, f b = 1) : f ((a+7 : Nat) == 5) = 1 := by simp; exact h _
