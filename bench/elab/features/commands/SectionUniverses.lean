-- lean: accept
class Mk (α : Type u) where
  n : Nat
variable [Mk α]
def first (a : α) : Nat := Mk.n α
def second (a : α) (β : Type _) (b : β) : α × β := (a, b)
def fixes (f : α → Nat) (g : Type → Nat) : Nat := g α
def third (a : α) : α := a
theorem fourth (a : α) (β : Type _) (b : β) : (a, b) = (a, b) := rfl
def after (x : Type) [Mk x] (a : α) : x → α := fun _ => a
section
variable (f : α → α)
def inner (β : Type _) (b : β) : α → β := fun _ => b
def uses (β : Type _) (b : β) (a : α) : α × β := (f a, b)
end
variable (β : Type _) in
def within (b : β) (a : α) : β × α := (b, a)
def last (β : Type _) (b : β) (a : α) : β × α := (b, a)
