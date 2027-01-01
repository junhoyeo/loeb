/-! An attempt to lift from one monad to another leaves a level of the form `u + 1`, also where
neither type is a monad. -/

structure Arrow (α : Sort u) (β : Sort v) where
  run : α → β

def Arrow.sub {α : Sort u} {β : Sort v} {p : α → Prop} {q : β → Prop} (e : Arrow α β)
    (h : ∀ a, p a → q (e.run a)) : Arrow {a // p a} {b // q b} :=
  ⟨fun a => ⟨e.run a.1, h a.1 a.2⟩⟩

def assoc {α : Type u} {β : α → Type v} (γ : (a : α) → β a → Type w) :
    Arrow ((a : α) × (b : β a) × γ a b) ((ab : (a : α) × β a) × γ ab.1 ab.2) :=
  ⟨fun s => ⟨⟨s.1, s.2.1⟩, s.2.2⟩⟩

def lifted {α : Type u} {β : α → Type v} (γ : (a : α) → β a → Type w) (p : (a : α) × β a → Prop) :=
  (Arrow.sub (p := fun x ↦ p ⟨x.1, x.2.1⟩) (q := fun x => p x.1) (assoc γ) (fun _ h => h) :
    Arrow {s : (a : α) × (b : β a) × γ a b // p ⟨s.1, s.2.1⟩} _)
