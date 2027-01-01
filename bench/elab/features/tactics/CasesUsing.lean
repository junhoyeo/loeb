-- lean: accept
@[elab_as_elim] def natCases {motive : Nat → Sort u} (n : Nat) (zero : motive 0) (succ : ∀ k, motive (k+1)) : motive n :=
  match n with | 0 => zero | k+1 => succ k
theorem c1 (n : Nat) (h : n ≠ 0) : ∃ k, n = k + 1 := by
  cases n using natCases with
  | zero => exact absurd rfl h
  | succ k => exact ⟨k, rfl⟩
theorem c2 (n : Nat) (h : n ≠ 0) : ∃ k, n = k + 1 := by
  cases n using natCases
  · exact absurd rfl h
  · exact ⟨_, rfl⟩
theorem c3 (n : Nat) (h : n ≠ 0) : ∃ k, n = k + 1 := by
  cases n using Nat.casesOn with
  | zero => exact absurd rfl h
  | succ k => exact ⟨k, rfl⟩
theorem c4 (f : Nat → Nat) (n : Nat) (h : f n = 0) : f n < 1 := by
  cases hh : f n using natCases with
  | zero => exact Nat.zero_lt_one
  | succ k => rw [hh] at h; cases h
inductive St (α : Type) (p : α → Prop) | y (a : α) | d
def St.ok : St α p → Prop | .y a => p a | .d => True
def PSt (α : Type) (p : α → Prop) := { s : St α p // s.ok }
theorem PSt.casesOn' {α : Type} {p : α → Prop} {motive : PSt α p → Prop} (x : PSt α p)
    (yes : ∀ a h, motive ⟨.y a, h⟩) (done : ∀ h, motive ⟨.d, h⟩) : motive x := by
  cases x with | mk v h => cases v with
    | y a => exact yes a h
    | d => exact done h
theorem c6 (x : PSt α p) : x.val.ok := by
  cases x using PSt.casesOn' with
  | yes a h => exact h
  | done h => exact h
theorem c7 (g : β → PSt α p) (b : β) : (g b).val.ok := by
  generalize g b = x
  cases x using PSt.casesOn'
  · rename_i h; exact h
  · trivial
theorem c8 (p q : Prop) (h : p ∨ q) : q ∨ p := by
  cases h using Or.casesOn with
  | inr h => exact .inl h
  | inl h => exact .inr h
theorem le2 {motive : (a b : Nat) → a ≤ b → Prop} {a b : Nat} (h : a ≤ b) (eq : ∀ a, motive a a (Nat.le_refl a))
   (lt : ∀ a b (h : a < b), motive a b (Nat.le_of_lt h)) : motive a b h := by
  rcases Nat.lt_or_eq_of_le h with h' | rfl
  · exact lt _ _ h'
  · exact eq _
theorem c9 (a b : Nat) (h : a + 1 ≤ b) : a ≤ b := by
  cases h using le2 with
  | eq => exact Nat.le_succ a
  | lt _ _ h => exact Nat.le_of_succ_le (Nat.le_of_lt h)
example (n : Nat) : n = n := by
  cases n using natCases <;> rfl
