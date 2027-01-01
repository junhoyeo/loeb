-- lean: reject
def Fn (α β : Type) := α → β
inductive Bad where
  | mk (x : Fn Bad Nat)
