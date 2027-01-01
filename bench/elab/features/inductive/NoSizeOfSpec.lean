-- lean: accept
set_option genSizeOfSpec false in
/-- Without the lemmas. -/
inductive Sign where
  | zero
  | pos (n : Nat)
set_option genSizeOf false in
structure Plain where
  a : Nat
theorem same (s : Sign) : sizeOf s = sizeOf s := rfl
