-- lean: accept
universe u v
def probe (α : Type u) (β : Type v) : Type (max u v) := Prod α β
