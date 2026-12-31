import Mathlib.Tactic.TFAE
example {P Q R : Prop} (h : P → Q) (g : Q → P) (k : Q ↔ R) : [P, Q, R].TFAE := by
  tfae_have 1 → 2 := h
  tfae_have r : 2 -> 1 := g
  tfae_have ⟨a, b⟩ : 2 ↔ 3 := k
  tfae_finish
example {P Q : Prop} (h : P → Q) (g : Q → P) : [P, Q].TFAE := by
  tfae_have 1 → 2
  | p => h p
  tfae_have 1 ← 2
  | q => g q
  tfae_finish
example {P Q : Prop} (h : P ↔ Q) : [P, Q].TFAE := by
  tfae_have _ : 1 <-> 2 := by
    exact h
  tfae_finish
