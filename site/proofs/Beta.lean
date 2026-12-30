theorem beta :
  ∀ (P : Prop),
    P → (fun (x : Prop) => x) P :=
  fun (P : Prop) (p : P) => p
