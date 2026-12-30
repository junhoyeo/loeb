theorem eta :
  ∀ (F : (Prop → Prop) → Prop) (f : Prop → Prop),
    F f → F (fun (x : Prop) => f x) :=
  fun (F : (Prop → Prop) → Prop) (f : Prop → Prop)
    (h : F f) => h
