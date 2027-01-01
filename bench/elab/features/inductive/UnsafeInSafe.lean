-- lean: reject
unsafe inductive U where
  | mk (f : U → Nat)
inductive S where
  | mk (u : U)
