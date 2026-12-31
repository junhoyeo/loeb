-- lean: accept
def probe : List Nat → Nat | _ :: x :: _ => x | _ => 0
