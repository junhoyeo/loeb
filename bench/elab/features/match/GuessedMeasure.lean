-- lean: accept

def half (n : Nat) : Nat := if h : n = 0 then 1 else half (n / 2)
def ack2 : Nat → Nat → Nat
  | 0, m => m + 1
  | n+1, 0 => ack2 n 1
  | n+1, m+1 => ack2 n (ack2 (n+1) m)
def swap2 (n m : Nat) : Nat := if h : n = 0 then m else swap2 (n / 2) (m + 1)
