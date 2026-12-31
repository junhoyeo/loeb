-- lean: reject
class C (α : Type) where x : α
def probe : C Nat := inferInstance
