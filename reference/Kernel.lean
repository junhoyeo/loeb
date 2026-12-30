/- Hand-written counterparts of Blean regression cases, not a proof of equivalence.
   Run with Lean 4.35.0. No Mathlib dependency. -/
namespace BleanReference
universe u v

def identity (A : Sort u) (x : A) : A := x

example : ∀ P : Prop, P → P := by
  fail_if_success exact fun (P : Prop) (_ : P) => P
  exact identity

example : Prop → Prop := identity Prop
example (P : Prop) : identity Prop P = P := rfl
example : Prop → Prop := let A : Type := Prop; fun x : A => x

opaque sealedId : Prop → Prop := fun P => P
example : (fun P => sealedId P) = sealedId := rfl
example : True := by
  fail_if_success have : sealedId = (fun P : Prop => P) := rfl
  trivial

opaque first : ∀ P : Prop, P → P := identity
opaque second : ∀ P : Prop, P → P := identity
example : first = second := rfl
example : True := by
  fail_if_success have : (∀ P : Prop, P) := first
  trivial

example (A : Sort u) (B : A → Sort v) : Sort (imax u v) := ∀ a, B a
example (A : Sort u) : Sort (max u u) := A
end BleanReference
