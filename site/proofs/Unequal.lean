theorem unequal :
  ∀ (P Q : Prop), P → Q :=
  fun (P Q : Prop) (p : P) => p
