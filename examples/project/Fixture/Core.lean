module

/-! The first file: a structure, a private helper, an instance and a simp lemma. -/

@[expose] public section

/-- Two natural numbers. -/
structure Pair where
  left : Nat
  right : Nat

namespace Pair

def swap (p : Pair) : Pair := ⟨p.right, p.left⟩

@[simp] theorem swap_left (p : Pair) : p.swap.left = p.right := rfl

@[simp] theorem swap_right (p : Pair) : p.swap.right = p.left := rfl

instance : Inhabited Pair := ⟨⟨0, 0⟩⟩

end Pair

end

private def hidden : Nat := 7

theorem hidden_eq : hidden = 7 := rfl
