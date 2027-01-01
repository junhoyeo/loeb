-- Lean elaborates a recursive function again in the mirror, where the unnamed instances of a section
-- have other hidden names. `simp` makes `pick.congr_simp` from our function, and `grind` from Lean's.
class Zero' (α : Type) where
  zero : α
variable {α β : Type} [Zero' α] [DecidableEq α]
def pick (a : α) : (n : Nat) → (xs : List β) → (h : xs ≠ []) → β
  | 0, xs, h => if a = Zero'.zero then xs.head h else xs.getLast h
  | n+1, xs, h => pick a n xs h
theorem byNative (a b : α) (n : Nat) (xs : List β) (h : xs ≠ []) (e : a = b) : pick a n xs h = pick b n xs h := by
  simp only [e]
theorem byGrind (a b : α) (n : Nat) (xs : List β) (h : xs ≠ []) (e : a = b) : pick a n xs h = pick b n xs h := by
  grind
theorem byBoth (a b c : α) (n : Nat) (xs : List β) (h : xs ≠ []) (e : a = b) (f : b = c) : pick a n xs h = pick c n xs h := by
  simp only [e]
  grind
