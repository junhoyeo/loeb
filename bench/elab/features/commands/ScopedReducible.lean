-- lean: accept
import Mathlib.Tactic.Simps.Basic

structure Duo where
  fst : Nat
  snd : Nat

def Alias : Type := Duo

structure Dot where
  pt : Alias

set_option allowUnsafeReducibility true in
attribute [local reducible] Alias in
@[simps] def aliasIn : Dot := ⟨Duo.mk 1 2⟩

@[simps] def aliasOut : Dot := ⟨Duo.mk 1 2⟩
