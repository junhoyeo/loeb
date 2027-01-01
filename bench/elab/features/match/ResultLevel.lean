-- lean: accept

-- `cp._f` has the level of the result as inferType gives it, which is not normalized again.
universe v u w
class Quiv (V : Type u) where
  Hom : V → V → Sort v
inductive Pth {V : Type u} [Quiv.{v} V] (a : V) : V → Sort max (u + 1) v
  | nil : Pth a a
  | cons : ∀ {b c : V}, Pth a b → Quiv.Hom b c → Pth a c
def Pth.len {V : Type u} [Quiv.{v+1} V] {a : V} : ∀ {b : V}, Pth a b → Nat
  | _, .nil => 0
  | _, .cons p _ => p.len + 1
def Pth.copy {V : Type u} [Quiv.{v+1} V] {a : V} : ∀ {b : V}, Pth a b → Pth a b
  | _, .nil => .nil
  | _, .cons p e => .cons p.copy e
def Pth.copy2 {V : Type u} [Quiv.{v} V] {a : V} : ∀ {b : V}, Pth a b → Pth a b
  | _, .nil => .nil
  | _, .cons p e => .cons p.copy2 e
def cp {α : Type u} {β : Type w} (f : α → β) : List α → List (α × β)
  | [] => []
  | a :: as => (a, f a) :: cp f as
def cp2 {α : Type u} {β : Type w} (f : α → β) : List α → PUnit.{max (u+1) (w+1)}
  | [] => ⟨⟩
  | _ :: as => cp2 f as
