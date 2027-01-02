-- lean: accept
def probe : Nat → Nat | 0 => 1 | n+1 => probe n
