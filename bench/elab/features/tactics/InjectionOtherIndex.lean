-- lean: reject
inductive V (α : Type u) : Nat → Type u where | nil : V α 0 | cons (x : α) (t : V α n) : V α (n+1)
theorem probe (x y : α) (s : V α n) (t : V α m) (h : HEq (V.cons x s) (V.cons y t)) : x = y := by injection h
