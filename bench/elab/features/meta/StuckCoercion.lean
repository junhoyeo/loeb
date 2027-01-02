class Ad (α : Type) where
  zero : α
  add : α → α → α
class Mu (α : Type) where
  zero : α
  mul : α → α → α
class Rg (α : Type) extends Ad α, Mu α where
  zm : ∀ a, mul zero a = zero
variable (R : Type)
abbrev e4 [Rg R] : Rg R :=
  { (inferInstance : Ad R), ‹Rg R› with }
