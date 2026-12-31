-- lean: accept
theorem probe {α : Type} (q : α → Prop) (p : α → Bool) (x : {x // q x}) (h : ∀ r : Bool, r = true) : p x.1 = true := by
  simp only [← Function.comp_apply (g := Subtype.val)]
  exact h _
