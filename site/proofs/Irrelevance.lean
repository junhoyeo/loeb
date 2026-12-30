theorem irrelevance :
  ∀ (P : Prop) (F : P → Prop) (a b : P),
    F a → F b :=
  fun (P : Prop) (F : P → Prop) (a b : P)
    (h : F a) => h
