theorem inferredIdentity :
    (forall {A : Prop}, A -> A) -> forall (P : Prop), P -> P :=
  fun (f : forall {A : Prop}, A -> A) (P : Prop) (p : P) => f p
