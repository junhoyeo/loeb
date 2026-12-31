-- lean: accept
class P (α : Type u) where
  p : α
class Q (α : Type u) where
  q : α → α
class abbrev PQ (α : Type u) := P α, Q α
class abbrev R (α : Type u) (β : Type v) : Type (max u v) := P α, Q β
instance : P Nat := ⟨0⟩
instance : Q Nat := ⟨id⟩
def x : PQ Nat := inferInstance
namespace A
/-- doc -/
class abbrev S.T (α : Type u) := P α
class abbrev U (α β : Type u) [P β] := P α
end A
variable (γ : Type) [P γ]
example : A.S.T Nat := inferInstance
example (α) [A.S.T α] : P α := inferInstance
