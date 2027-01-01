-- lean: reject
inductive V (α : Type u) : Nat → Type u where | nil : V α 0 | cons (x : α) (t : V α n) : V α (n+1)
theorem probe (x y : α) (s t : V α n) (h : V.cons x s = V.cons y t) : x = y := by injection h with a b c d; exact b
