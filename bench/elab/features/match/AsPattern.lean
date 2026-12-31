-- lean: accept
def probe : Option Nat → Option Nat | x@(some _) => x | none => none
