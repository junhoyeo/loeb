-- lean: accept
structure W where x : Nat
instance : OfNat W 7 := ⟨⟨7⟩⟩
def probe : W := 7
