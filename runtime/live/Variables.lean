-- The mirror takes `variable` commands without elaborating the binders. The commands that Lean
-- elaborates again, as the recursive functions here, and the tactics have to see the same variables.
section
variable {α : Type} [DecidableEq α] (xs ys : List α) ⦃n m : Nat⦄ (k : Nat)
theorem same (h : xs = ys) : ys = xs := by grind
def number (a : α) : List α → Nat
  | [] => k
  | b :: bs => if a = b then n else number a bs
theorem number_nil (a : α) : number (n := n) k a [] = k := by grind [number]
-- These change earlier variables.
variable {xs} (n)
theorem changed (h : xs = ys) (_ : n = 0) : ys = xs := by grind
def len : List α → Nat
  | [] => n
  | _ :: bs => len bs + 1
theorem len_nil : len n ([] : List α) = n := by grind [len]
end
section
variable (p q : Prop) (h : p ∧ q)
include h
theorem included : q ∧ p := by grind
omit h in
theorem omitted (hp : p) : p ∨ q := by grind
end
section
variable {β : Type} [Add β] [inst : Mul β]
instance named : Mul β := inst
def total [OfNat β 0] : List β → β
  | [] => 0
  | b :: bs => b + total bs
theorem total_nil [OfNat β 0] : total ([] : List β) = 0 := by grind [total]
end
