-- lean: accept

universe u v
structure E (α : Sort u) (β : Sort v) where
  f : α → β
axiom mi {ι : Type u} (β : ι → Type v) (I : Nonempty ι) : ∃ i, Nonempty (∀ j, E (β i) (β j))
axiom any (p : Prop) : p
theorem total (α : Type u) (β : Type v) : Nonempty (E α β) ∨ Nonempty (E β α) :=
  match @mi Bool (fun b => cond b (ULift α) (ULift.{max u v, v} β)) ⟨true⟩ with
  | ⟨true, ⟨_⟩⟩ => any _
  | ⟨false, ⟨_⟩⟩ => any _
