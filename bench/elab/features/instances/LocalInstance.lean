-- lean: accept
class C (α : Type) where value : α
def probe [C Bool] := C.value (α := Bool)
