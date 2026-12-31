module

public import Lean

-- The type leads to `IO.Promise`, which has a field of a private type.
public def same (x : Lean.MetaM Unit) : Lean.MetaM Unit := x
theorem usesGrind (p q : Prop) (h : p ∧ q) : q ∧ p := by grind
