-- lean: accept
inductive Ev : Nat → Prop | z : Ev 0 | s (n) : Ev n → Ev (n + 2)
inductive Vec (α : Type u) : Nat → Type u | nil : Vec α 0 | cons (a : α) (n) (v : Vec α n) : Vec α (n + 1)
inductive Rel : (a b : Nat) → Prop | a (n) : Rel n 1 | b (n m) : Rel n m → Ev 1 → Rel (n + 1) m
inductive Wrap : Nat → Prop | w (n) (h : Ev (2 * n + 1)) (k : n = 0) : Wrap n
theorem c1 (h : Ev 1) : 3 = 4 := by contradiction
theorem c2 (h : Ev 3) : 3 = 4 := by contradiction
theorem c3 (h : Ev 5) (p : Prop) : p := by contradiction
theorem c5 (n : Nat) (h : Rel (n + 1) 2) : 3 = 4 := by
  cases h with | b _ _ _ k => contradiction
theorem c7 (h : Nat.hasNotBit 6 1) : 3 = 4 := by contradiction
theorem c8 (i : Nat) (h : Nat.hasNotBit 6 i) (k : 1 = 1) (z : False) : 3 = 4 := by contradiction
theorem c9 (x : Empty ⊕ Empty) : 3 = 4 := by rcases x with x | x <;> contradiction
def d1 (h : Ev 3) : Nat := by contradiction
def d2 (h : Ev 3) : Nat := nomatch h
theorem c10 (h : Ev 7) (k : 1 = 2) : 3 = 4 := by contradiction
theorem c11 (n : Nat) (h : Ev (n + 1)) (k : ¬ Ev (n + 1)) : 3 = 4 := by contradiction
