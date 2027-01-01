-- lean: accept
module
public import Mathlib.Algebra.Group.Pi.Basic
@[expose] public section
def pt {α : Type} {β : Type} [Add β] (f g : α → β) : {n : α → β // n = f + g} :=
  ⟨fun x => f x + g x, by simp [← Pi.add_def]⟩
def pd {α : Type} {β : Type} [Add β] (f g : α → β) : {n : α → β // n = f + g} := by
  refine ⟨fun x => f x + g x, ?_⟩
  simp [← Pi.add_def]
/-- The block runs compiled, so Lean has to know the lemmas of the two definitions. -/
def after {α : Type} {β : Type} [Add β] (f g : α → β) : {n : α → β // n = f + g} := by
  run_tac pure ()
  refine ⟨fun x => f x + g x, ?_⟩
  simp [← Pi.add_def]
