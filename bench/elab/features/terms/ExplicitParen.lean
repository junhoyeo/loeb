-- lean: reject
class Swaps (r : Nat → Nat → Prop) : Prop where
  swap {a b : Nat} : r a b → r b a
theorem noLambda (r : Nat → Nat → Prop) (h : Swaps r) : ∀ {a b}, r a b → r b a := @(h.swap)
