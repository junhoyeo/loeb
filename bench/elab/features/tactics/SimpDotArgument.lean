theorem d1 {α β γ : Type} (f : β → γ) (g : α → β) (x : α) (P : γ → Prop) (h : P (f (g x))) : P ((f ∘ g) x) := by
  simp only [(· ∘ ·)]
  exact h
def app (f : Nat → Nat) (n : Nat) : Nat := f (n + 1)
theorem d2 (P : Nat → Prop) (h : P 5) : P (app id 4) := by
  simp only [(app · ·)]
  exact h
