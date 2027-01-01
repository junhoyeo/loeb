-- lean: accept
module
public import Mathlib.Order.Defs.PartialOrder

@[expose] public section

namespace TranslateEquations

variable {α : Type} [PartialOrder α]

@[no_expose, to_dual hiddenGt]
protected def hiddenLt (a b : α) : Prop := a < b

@[to_dual exposedGt]
protected def exposedLt (a b : α) : Prop := a < b

@[to_dual privateGt]
private def privateLt (a b : α) : Prop := a < b

end TranslateEquations
