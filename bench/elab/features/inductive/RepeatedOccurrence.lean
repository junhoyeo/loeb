-- lean: reject
inductive Bad (α : Type) : Type where
  | mk (g : Bad (Bad α))
