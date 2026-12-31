-- lean: accept

inductive VS (α : Type) where
  | descend (b : Option α := none)
  | ascend (r : List Nat) (k : Nat := 3)
