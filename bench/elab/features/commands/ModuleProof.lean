-- lean: accept
module
@[expose] public section
structure Inverse (α : Sort u) (β : Sort v) where
  to : α → β
  back : β → α
  left : ∀ x, back (to x) = x

def Inverse.pi {α : Sort u} {β γ : α → Sort _} (F : ∀ a, Inverse (β a) (γ a)) : Inverse (∀ a, β a) (∀ a, γ a) :=
  ⟨fun f a => (F a).to (f a), fun f a => (F a).back (f a), fun H => funext <| by intro a; exact (F a).left (H a)⟩
