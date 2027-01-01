-- lean: accept

-- A macro names section variables by their unique names, and a compiled tactic runs after it.
structure N (R : Type) where
  val : R
variable {R E : Type} [Add R] (n : Nat)
local macro "NR" : term => `(N R)
theorem first (x y : NR) (h : x = y) : y = x := by grind
variable (S : Type) (z : NR)
local macro "all" : term => `((z, S, n))
theorem second (a b : Nat) (h : a = b) : b = a := by grind
