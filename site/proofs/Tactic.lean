theorem identity :
  ∀ (P : Prop), P → P := by
  intro P; intro p; exact p
