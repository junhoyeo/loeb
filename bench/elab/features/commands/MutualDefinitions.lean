-- lean: accept
/-! Mutual definitions with modifiers, binders, universe parameters and section variables. -/

mutual
@[simp] protected def Nat.isEv : Nat → Bool
  | 0 => true
  | n + 1 => Nat.isOd n
private def Nat.isOd : Nat → Bool
  | 0 => false
  | n + 1 => Nat.isEv n
end

mutual
/-- Counts from `k`. -/
def upEven (k : Nat) (n : Nat) : Nat := match n with
  | 0 => k
  | n + 1 => upOdd k n
def upOdd (k : Nat) (n : Nat) : Nat := match n with
  | 0 => k + 1
  | n + 1 => upEven k n
end

mutual
theorem evT : (n : Nat) → Nat.isEv n = Nat.isEv n
  | 0 => rfl
  | n + 1 => by have := odT n; rfl
theorem odT : (n : Nat) → Nat.isOd n = Nat.isOd n
  | 0 => rfl
  | n + 1 => by have := evT n; rfl
end

mutual
def takeA.{u} {α : Type u} (a : α) : List α → List α
  | [] => []
  | _ :: xs => a :: takeB a xs
def takeB.{u} {α : Type u} (a : α) : List α → List α
  | [] => [a]
  | x :: xs => x :: takeA a xs
end

section
universe u v
variable {α : Type u} {β : Type v} [Inhabited β] (f : α → β) (unused : Nat)

mutual
def mapA : List α → List β
  | [] => []
  | x :: xs => f x :: mapB xs
def mapB : List α → List β
  | [] => [default]
  | x :: xs => f x :: mapA xs
end

mutual
def first (x : α) : β := second x
abbrev second (x : α) : β := f x
end

include unused in
mutual
theorem mapA_len : (xs : List α) → (mapA f xs).length = (mapA f xs).length
  | [] => rfl
  | _ :: xs => by have := mapB_len xs; rfl
theorem mapB_len : (xs : List α) → (mapB f xs).length = (mapB f xs).length
  | [] => rfl
  | _ :: xs => by have := mapA_len xs; rfl
end
end

mutual
def autoA (x : α) (n : Nat) : List α := match n with
  | 0 => [x]
  | n + 1 => x :: autoB x n
def autoB (x : α) (n : Nat) : List α := match n with
  | 0 => []
  | n + 1 => autoA x n
end

mutual
partial def loopA (n : Nat) : Nat := if n = 0 then 1 else loopB (n / 2)
partial def loopB (n : Nat) : Nat := loopA (n - 1) + helper n
partial def alone (n : Nat) : Nat := n
partial def helper (n : Nat) : Nat := alone n
end

mutual
unsafe def badA (n : Nat) : Nat := badB (n + 1)
unsafe def badB (n : Nat) : Nat := badA (n + 1)
unsafe def fine : Nat := 3
end

mutual
noncomputable def pickA (n : Nat) (h : Nonempty Nat) : Nat := match n with
  | 0 => Classical.choice h
  | n + 1 => pickB n h
noncomputable def pickB (n : Nat) (h : Nonempty Nat) : Nat := match n with
  | 0 => 0
  | n + 1 => pickA n h
end

structure Box (α : Type) where
  val : α

mutual
instance boxInhabited : Inhabited (Box Nat) := ⟨⟨seven⟩⟩
def seven : Nat := 7
instance : Add (Box Nat) := ⟨fun a b => ⟨a.val + b.val⟩⟩
end
example : Box Nat := default + default

mutual
def Lst.a (n : Nat) := n + Lst.b
def Lst.b := 3
end

mutual
def Deep.x.p : Nat := Deep.y.q
def Deep.y.q : Nat := 4
end

mutual
variable (n : Nat)
open Nat
def preA : Nat := n
def preB : Nat := preA
end

mutual
def Alias := Nat
  deriving Inhabited
@[reducible, inline] def Alias2 := Alias
end

mutual
def onlyOne : Nat → Nat
  | 0 => 0
  | n + 1 => onlyOne n
end

mutual
def withWhere (n : Nat) : Nat := go n + other
where go : Nat → Nat
  | 0 => 0
  | n + 1 => go n
def other : Nat := let rec up : Nat → Nat
    | 0 => 1
    | n + 1 => up n
  up 3
end

mutual
def usesHidden : Nat := hidden + 1
opaque hidden : Nat
opaque shown : Nat := usesHidden
end

def Alias3 := Nat × Nat
def FnAlias := Nat → Nat → Alias3
partial def spin : FnAlias := fun a b => spin b a
partial def spin2 (n : Nat) : FnAlias := fun a b => spin2 a b n

mutual
def treeA (n : Nat) : Nat := if n = 0 then 0 else treeB (n - 1) + 1
termination_by n
def treeB (n : Nat) : Nat := if n = 0 then 0 else treeA (n - 1) + 1
termination_by n
end
