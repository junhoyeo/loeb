-- lean: accept
class C where b : Bool
instance (priority := 99) : C := ⟨false⟩
instance (priority := 101) : C := ⟨true⟩
theorem probePriority : C.b = true := rfl
