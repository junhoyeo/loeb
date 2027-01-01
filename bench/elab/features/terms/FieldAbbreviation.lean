-- lean: reject

structure Pt where
  x : Nat
  y : Nat
def bad (q : Nat × Nat) : Pt := {q.1, q.2}
