-- lean: accept

-- `@d` is elaborated with the expected type, and that decides the order of the universes in the levels.
def d {α : Type a} {β : Type b} {γ : Type c} (f : α → β → γ) : α → β → γ := f
opaque w : Subtype (Eq @d) := ⟨_, rfl⟩
theorem g1 : w = ⟨@d, rfl⟩ := Subtype.ext w.2.symm
theorem g2 : ∀ {α : Type a} {β : Type b} {γ : Type c} (f : α → β → γ), w.1 f = f := by
  intros
  rw [show w = ⟨@d, rfl⟩ from Subtype.ext w.2.symm]
  rfl
theorem g3 : ∀ {α : Type a} {β : Type b} {γ : Type c} (f : α → β → γ), @Subtype.val _ (Eq @d) w α β γ f = f := by
  intros
  rw [show w = ⟨@d, rfl⟩ from Subtype.ext w.2.symm]
  rfl
def n : ∀ {α : Type a} {β : Type b} {γ : Type c} (f : α → β → γ), α → β → γ := w.1
theorem g4 : ∀ {α : Type a} {β : Type b} {γ : Type c} (f : α → β → γ), n f = f := by
  intros
  delta n
  rw [show w = ⟨@d, rfl⟩ from Subtype.ext w.2.symm]
  rfl
