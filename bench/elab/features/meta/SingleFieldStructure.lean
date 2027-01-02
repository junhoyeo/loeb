structure Op (α : Type) where
  op' :: unop : α
theorem b1 {α : Type} (p : α → Prop) (h : ∀ {x : Op α}, p x.unop) (x : α) : p x := h
theorem b2 {α : Type} (p : α → Prop) (q : Op α → Prop) (h : ∀ {x : Op α}, q x → p x.unop) (x : α) (h' : q ⟨x⟩) : p x := h h'
def r {α : Type} (c : α → α → Prop) : Op α → Op α → Prop := fun x y => c y.unop x.unop
theorem b3 {α : Type} (c d : α → α → Prop) (h : ∀ {x y}, r c x y → r d x y) (x y : α) (h' : c x y) : d x y := h h'
theorem b4 {α : Type} (c d : α → α → Prop) (h : ∀ {x y}, r c x y → d y.unop x.unop) (x y : α) (h' : r c ⟨y⟩ ⟨x⟩) : d x y := h h'
theorem b5 {α : Type} (c d : α → α → Prop) (h : ∀ {x y}, r c x y → True) (x y : α) (h' : c x y) : True := h h'
