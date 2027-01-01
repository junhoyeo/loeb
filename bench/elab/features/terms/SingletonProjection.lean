-- lean: accept

-- `{q.1}` is no field abbreviation, so it is a singleton.
structure Pt where
  x : Nat
  y : Nat
def mk1 (x y : Nat) : Pt := { x, y }
class Sing (α : outParam (Type u)) (β : Type v) where
  sing : α → β
structure S (α : Type) where
  mem : α → Prop
instance : Singleton α (S α) := ⟨fun a => ⟨fun b => b = a⟩⟩
def s1 (q : Nat × Nat) : S Nat := {q.fst}
def s2 (q : Nat × Nat) : S Nat := {q.1}
def s3 (q : Nat) : S Nat := {q}
theorem s4 (q : Nat × Nat) : ({q.fst} : S Nat) = {q.1} := rfl
def s5 (q : Pt) : S Nat := {q.x}
def s6 : S Nat := {Nat.zero}
