-- lean: accept
class Mk (α : Type u) where
  n : Nat
structure Box (α : Type u) [Mk α] (n : Nat) where
  x : α
variable [Mk α]
structure Target (b : Box α 0) (len : Nat) where
  {w : Nat}
  vec : Box α w
  start : Nat
inductive Path (b : Box α 0) : Nat → Type _ where
  | nil : Path b 0
  | cons {n : Nat} : α → Path b n → Path b (n + 1)
class Marked (b : Box α 0) : Prop where
  ok : b.x = b.x
def Target.first {b : Box α 0} {len : Nat} (t : Target b len) : α := t.vec.x
structure Plain where
  k : Nat
structure Two (β : Type _) (b : Box α 0) where
  y : β
structure Late where
  b : Box α 0
structure Two' (β : Type _) (b : Box α 0) : Type _ where
  y : β
inductive Three (β : Type _) (b : Box α 0) : Type _
  | mk : β → Three β b
def two (β : Type _) (b : Box α 0) : Type _ := β × α

structure Vc (α : Type) [Hashable α] [DecidableEq α] (n : Nat) where
  xs : List α
structure Vd (α : Type u) [Hashable α] (n : Nat) where
  xs : List α
section Hash
variable [Hashable α] [DecidableEq α]
structure T1 (aig : List α) (len : Nat) where
  {w : Nat}
  start : Nat
structure T2 (aig : List α) (len : Nat) where
  start : Nat
structure T3 (aig : List α) where
  {w : Nat}
  vec : Vd α w
inductive T4 (aig : List α)
  | mk (n : Nat) : T4 aig
end Hash
