theorem termIdentity : forall (P : Prop), P -> P :=
  fun (P : Prop) (p : P) => p
