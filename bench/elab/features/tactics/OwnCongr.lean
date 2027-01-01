-- lean: accept
def both (p q : Prop) : Prop := p ∧ q
@[congr] theorem both_congr {p p' q q' : Prop} (h₁ : p ↔ p') (h₂ : p' → (q ↔ q')) : both p q ↔ both p' q' :=
  ⟨fun ⟨a, b⟩ => ⟨h₁.1 a, (h₂ (h₁.1 a)).1 b⟩, fun ⟨a, b⟩ => ⟨h₁.2 a, (h₂ a).2 b⟩⟩
theorem probe (n : Nat) (q : Nat → Prop) : both (n = 3) (q n) ↔ both (n = 3) (q 3) := by simp +contextual
