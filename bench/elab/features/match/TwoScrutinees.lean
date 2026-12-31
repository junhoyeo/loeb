-- lean: accept
def probe (a b : Bool) : Nat := match a, b with | true, true => 2 | _, _ => 0
