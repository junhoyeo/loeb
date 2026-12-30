theorem letAlias :
    (forall {A : Prop}, A -> A) -> forall (P : Prop), P -> P :=
  fun (f : forall {A : Prop}, A -> A) (P : Prop) (p : P) =>
    let Q : Prop := P
    let q : Q := p
    f q
