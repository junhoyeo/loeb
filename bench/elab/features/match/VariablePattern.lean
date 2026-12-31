-- lean: accept

theorem ns1 {a : Prop} : ¬(a ↔ ¬a) | H => let f h := H.1 h h; f (H.2 f)
theorem ss1 (p : Prop) : Subsingleton (Decidable p) :=
  Subsingleton.intro fun
    | isTrue t₁ => fun
      | isTrue _   => rfl
      | isFalse f₂ => absurd t₁ f₂
    | isFalse f₁ => fun
      | isTrue t₂  => absurd t₂ f₁
      | isFalse _  => rfl
def ns2 : Nat → Nat | n => n + 1
def ns3 (f : Nat → Nat) : Nat × Nat → Nat := fun | p => f p.1 + p.2
def ns4 : (n : Nat) → n = n → Nat | n, h => n
theorem ns5 : ∀ {α : Type} (x : α), x = x | _, y => rfl
theorem ns6 (p : Nat → Prop) (h : ∀ n, p n) : ∀ n, p n | n => h n
