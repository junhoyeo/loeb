inductive R : Nat → Type where
  | adj : R 2
theorem m1 (P Q : (n : Nat) → R n → (Fin n → Nat) → Prop) (h : ∀ xs, P 2 .adj xs ↔ Q 2 .adj xs) : ∀ n r xs, P n r xs ↔ Q n r xs := by
  intros
  case _ n r xs =>
    match n, r with
    | 2, .adj => exact h xs
