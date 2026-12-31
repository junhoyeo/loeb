-- lean: accept

-- The field `Arrow.left` belongs to a type that is found behind the class field `Hom.hom` at an instance,
-- in the receiver and in the parameter of the field.
class Hom (α : Type) where
  hom : α → α → Type
structure Arrow (a b : Nat) where
  left : Nat
@[implicit_reducible] def Arrow' (a b : Nat) := Arrow a b
instance : Hom Nat where hom := Arrow'
def Arrow'.source {a b : Nat} (f : Hom.hom a b) : Nat := Arrow.left f
theorem receiver {a b : Nat} (f : Hom.hom a b) : f.source = Arrow.left f := rfl
