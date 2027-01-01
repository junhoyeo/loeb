-- lean: accept
def First (α : Type) (β : Sort u) := α
inductive Good where
  | leaf
  | mk (x : First Nat Good)
inductive Wrapped : Prop where
  | mk (x : First Nat Wrapped)
