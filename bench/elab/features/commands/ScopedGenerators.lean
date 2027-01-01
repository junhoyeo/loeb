-- lean: accept
import Mathlib.Tactic.Simps.Basic

structure Box where
  val : Nat

class Good (α : Type) : Prop where
  good : True

def pick {α : Type} (a : α) : α := a

@[simp] theorem pick_eq {α : Type} [Good α] (a : α) : pick a = a := rfl

theorem goodNat : Good Nat := ⟨trivial⟩

attribute [local instance] goodNat in
@[simps!] def boxIn : Box := ⟨pick 3⟩

@[simps!] def boxOut : Box := ⟨pick 3⟩

structure Duo where
  fst : Nat
  snd : Nat

structure Dot where
  pt : Duo

@[irreducible] def hidden : Duo := ⟨1, 2⟩

attribute [local semireducible] hidden in
@[simps!] def dotIn : Dot := ⟨hidden⟩

@[simps!] def dotOut : Dot := ⟨hidden⟩

def five : Nat := 5

theorem five_eq : five = 5 := rfl

attribute [local simp] five_eq in
@[simps!] def simpIn : Box := ⟨five⟩

@[simps!] def simpOut : Box := ⟨five⟩

def six : Nat := 6

@[simp] theorem six_eq : six = 6 := rfl

attribute [-simp] six_eq in
@[simps!] def eraseIn : Box := ⟨six⟩

@[simps!] def eraseOut : Box := ⟨six⟩
