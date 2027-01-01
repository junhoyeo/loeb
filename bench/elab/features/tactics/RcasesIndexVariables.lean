-- lean: accept
axiom X : Type
axiom G : X → Type
axiom K : (x : X) → G x → Type
axiom g : X → X
axiom w : (x : X) → G x
axiom z : (x : X) → (y : G x) → K x y
inductive I1 : (i : X) → (k : G i) → Prop | c (x : X) : I1 (g x) (w _)
inductive I3 : (i : X) → (k : G i) → (l : K i k) → Prop | c (x : X) : I3 (g x) (w _) (z _ _)
inductive T1 : (i : X) → (k : G i) → Type | c (x : X) : T1 (g x) (w _) | d (x : X) (y : G x) : T1 x y
theorem p1 (p : X) (f : G p) (h : I1 p f) : 1 = 1 := by obtain ⟨⟩ := h; clear i; rfl
theorem p2 (p : X) (f : G p) (e : K p f) (h : I3 p f e) : 1 = 1 := by obtain ⟨⟩ := h; clear k; clear i; rfl
-- the variable that stays is used
theorem p3 (p : X) (f : G p) (h : I1 p f) : ∃ x : X, x = x := by obtain ⟨⟩ := h; exact ⟨i, rfl⟩
theorem p4 (p : X) (f : G p) (e : K p f) (h : I3 p f e) : ∃ (x : X) (y : G x), y = y := by obtain ⟨⟩ := h; exact ⟨i, k, rfl⟩
theorem p5 (p : X) (f : G p) : I1 p f → ∃ x : X, x = x := by rintro ⟨y⟩; exact ⟨i, rfl⟩
-- it shadows an older name
theorem p6 (i : X) (f : G i) (q : i = i) (h : I1 i f) : ∃ x : X, x = x := by obtain ⟨⟩ := h; exact ⟨i, rfl⟩
-- two constructors, data, and a nested pattern
theorem p7 (p : X) (f : G p) (h : Nonempty (T1 p f)) : ∃ x : X, x = x := by
  obtain ⟨⟨a⟩ | ⟨a, b⟩⟩ := h
  · exact ⟨i, rfl⟩
  · exact ⟨i, rfl⟩
theorem p8 (p : X) (f : G p) (h : I1 p f ∧ I1 p f) : ∃ x : X, x = x := by
  obtain ⟨⟨a⟩, h⟩ := h
  exact ⟨i, rfl⟩
theorem p9 (p : X) (f : G p) (h : I1 p f) : 1 = 1 := by cases h; rfl
def m1 (p : X) (f : G p) (h : T1 p f) : Nat := match h with | .c _ => 0 | .d _ _ => 1
def m2 : (p : X) → (f : G p) → T1 p f → Nat | _, _, .c _ => 0 | _, _, .d _ _ => 1
