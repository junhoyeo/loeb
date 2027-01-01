-- lean: reject
inductive V (α : Type u) : Nat → Type u where | nil : V α 0 | cons (x : α) (t : V α n) : V α (n+1)
theorem probe (h : (V.nil : V α 0) = V.nil) : True := by injection h
