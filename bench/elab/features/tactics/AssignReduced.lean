/-! `?c =?= Fn.run 0 x`, where `x` is out of the scope of `?c`: Lean reduces the value completely, so
    `?c` becomes the projection of the instance and not `0`. -/
structure Fn (α β : Type) where
  run : α → β

instance {α β : Type} [Zero β] : Zero (Fn α β) := ⟨⟨fun _ => 0⟩⟩

theorem const_eq {α β : Type} (c : β) : (fun _ : α => c) = fun _ => c := rfl

theorem zero_run {α β : Type} [Zero β] : (0 : Fn α β).run = fun _ => 0 := const_eq _
