-- Commands below `set_option ... in` go into the mirror directly, with their options. Lean keeps
-- `backward.defeqAttrib.useBackward` of a definition for its equations.
def base (n : Nat) : Nat := n + 1
set_option pp.universes true in
set_option backward.isDefEq.respectTransparency false in
theorem base_eq (n : Nat) : base n = n + 1 := by grind [base]
set_option backward.defeqAttrib.useBackward true in
@[simp] theorem base_simp (n : Nat) : base n = n + 1 := rfl
theorem use_simp (n : Nat) (h : n = 3) : base n = 4 := by simp [h]
set_option backward.defeqAttrib.useBackward true in
def twice (n : Nat) : Nat := base n + base n
theorem twice_eq (n : Nat) (h : n = 0) : twice n = 2 := by grind [twice, base]
variable (k : Nat) in
set_option autoImplicit false in
theorem under (h : k < 2) : k < 3 := by omega
def plain (n : Nat) : Nat := n + 2
theorem after (a b : Nat) (h : a = b) : plain b = a + 2 := by grind [plain]
