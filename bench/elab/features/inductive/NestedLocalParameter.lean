-- lean: reject
inductive Bad : Nat → Type where
  | mk (n : Nat) (l : List (Bad n)) : Bad (n + 1)
