theorem forward :
  ∀ (P Q : Prop), (P → Q) → P → Q := by
  intro P; intro Q; intro f; intro p;
  apply f; exact p
