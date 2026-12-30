theorem zeta :
  ∀ (P : Prop),
    P → (let x : Prop := P; x) :=
  fun (P : Prop) (p : P) => p
