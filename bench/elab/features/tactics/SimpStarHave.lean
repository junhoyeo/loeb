-- lean: accept
/-! `simp [*]` and `clear` see a `have` without a stated type like any other hypothesis. -/

variable {f : Nat → Nat} {x y : Nat}

theorem star (hf : ∀ a b, a ≤ b → f a ≤ f b) (h : x ≤ y) : (f x ≤ f y) = True := by
  have := hf _ _ h
  simp only [*]

theorem cleared (hf : ∀ a b, a ≤ b → f a ≤ f b) (h : x ≤ y) : f x ≤ f y := by
  have := hf _ _ h
  clear hf
  exact this
