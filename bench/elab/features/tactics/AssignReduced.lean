-- lean: accept
/-! `?c =?= Fn.run 0 x`, where `x` is out of the scope of `?c`: Lean reduces the value completely, so
    `?c` becomes the projection of the instance and not `0`. -/
structure Fn (α β : Type) where
  run : α → β

instance {α β : Type} [Zero β] : Zero (Fn α β) := ⟨⟨fun _ => 0⟩⟩

theorem const_eq {α β : Type} (c : β) : (fun _ : α => c) = fun _ => c := rfl

theorem zero_run {α β : Type} [Zero β] : (0 : Fn α β).run = fun _ => 0 := const_eq _
theorem ru {ι κ : Type} {α : κ → Type} [DecidableEq ι] {ctor : ι → κ} (_ : ∀ a b, ctor a = ctor b → a = b)
    (recursor : ((i : ι) → α (ctor i)) → ((i : κ) → α i))
    (h : ∀ f i, recursor f (ctor i) = f i)
    (f : (i : ι) → α (ctor i)) (i : ι) :
    recursor f (ctor i) = f i := h f i
theorem ou {α : Type} {β : Option α → Type} [DecidableEq α]
    (f : β none) (g : ∀ a, β (.some a)) (a : α) :
    Option.rec (motive := β) f g (.some a) = g a :=
  ru (ctor := Option.some) (@Option.some.inj _) (Option.rec f) (fun _ _ => rfl) _ _
theorem nn {n m : Nat} (h : n > m) (Heq : n = m) : False := absurd (@Eq.subst _ _ _ _ Heq h) (Nat.lt_irrefl m)
