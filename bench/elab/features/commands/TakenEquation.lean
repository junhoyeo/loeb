-- lean: reject
theorem zq.eq_1 : True := trivial
def zq : Nat → Nat
  | 0 => 1
  | n+1 => zq n
