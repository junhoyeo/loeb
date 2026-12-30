theorem tacticIdentity : forall (P : Prop), P -> P := by
  intro P; intro p; exact p
