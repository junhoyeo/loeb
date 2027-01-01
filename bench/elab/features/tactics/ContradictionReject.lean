-- lean: reject
inductive Ev : Nat → Prop | z : Ev 0 | s (n) : Ev n → Ev (n + 2)
inductive Vec (α : Type u) : Nat → Type u | nil : Vec α 0 | cons (a : α) (n) (v : Vec α n) : Vec α (n + 1)
theorem x1 (h : Ev 2) : 3 = 4 := by contradiction
theorem x2 (n : Nat) (h : Ev n) : 3 = 4 := by contradiction
theorem x3 (h : Ev 101) : 3 = 4 := by contradiction
theorem x4 (i : Nat) (h : Nat.hasNotBit 6 i) : 3 = 4 := by contradiction
theorem x5 (h : Nat.hasNotBit 6 0) : 3 = 4 := by contradiction
theorem x6 (n : Nat) (h : Vec Empty n) : 3 = 4 := by contradiction
theorem x7 (x : Empty ⊕ Empty) : 3 = 4 := by contradiction
theorem c4 (n : Nat) (h : Vec (Fin 0) (n + 1)) : 3 = 4 := by contradiction
theorem c6 (x : Fin 0) : 3 = 4 := by contradiction
