-- lean: accept
/-! Ordinary user types: every declaration of this file must equal Lean's. -/

namespace User

inductive Color where
  | red | green | blue

inductive Direction : Type
  | north
  | south

inductive Shape where
  | circle (radius : Nat)
  | rect (width height : Nat)
  | none

inductive Tree (α : Type u) where
  | leaf : Tree α
  | node (left : Tree α) (value : α) (right : Tree α)

inductive Vec (α : Type u) : Nat → Type u where
  | nil : Vec α 0
  | cons {n : Nat} (head : α) (tail : Vec α n) : Vec α (n + 1)

inductive Expr : Type → Type 1 where
  | nat : Nat → Expr Nat
  | bool : Bool → Expr Bool
  | ite {α : Type} : Expr Bool → Expr α → Expr α → Expr α

inductive Even : Nat → Prop
  | zero : Even 0
  | step (n : Nat) (h : Even n) : Even (n + 2)

inductive Reach (r : α → α → Prop) : α → α → Prop where
  | refl (a : α) : Reach r a a
  | tail {a b c : α} : Reach r a b → r b c → Reach r a c

inductive Rose (α : Type u) where
  | mk (label : α) (children : List (Rose α))

inductive Json where
  | null
  | num (n : Nat)
  | arr (items : Array Json)
  | opt (value : Option Json)

mutual
inductive Even' : Nat → Prop
  | zero : Even' 0
  | succ (n : Nat) : Odd' n → Even' (n + 1)
inductive Odd' : Nat → Prop
  | succ (n : Nat) : Even' n → Odd' (n + 1)
end

mutual
inductive Term' where
  | var (name : String)
  | app (f : String) (args : Terms)
inductive Terms where
  | nil
  | cons (head : Term') (tail : Terms)
end

inductive Fn (α : Type) where
  | base (a : α)
  | sup (f : Nat → Fn α)

structure Point where
  x : Nat
  y : Nat

structure Config where
  /-- A documented field. -/
  width : Nat := 80
  height : Nat := width / 2
  name : String := "main"
  proof : width = width := by rfl

structure Point3 extends Point where
  z : Nat := x + y

structure Named (α : Type u) where
  name : String
  value : α

structure Labelled (α : Type u) extends Point3, Named α where
  visible : Bool := true
  z := 0

structure Subset' {α : Type u} (p : α → Prop) where
  intro ::
  val : α
  property : p val

structure Iso (α : Type u) (β : Type v) where
  toFun : α → β
  invFun : β → α
  left_inv : ∀ a, invFun (toFun a) = a

structure Both (a b : Prop) : Prop where
  left : a
  right : b

class Shift (α : Type u) where
  shift : α → α

class Zero' (α : Type u) where
  zero : α

class Magma (α : Type u) where
  op : α → α → α

class Semi (α : Type u) extends Magma α where
  assoc : ∀ a b c : α, Magma.op (Magma.op a b) c = Magma.op a (Magma.op b c)

class Unital (α : Type u) extends Magma α, Zero' α where
  left_id : ∀ a : α, Magma.op Zero'.zero a = a

class Monoid' (α : Type u) extends Semi α, Unital α

class Conv (α : semiOutParam (Type u)) (β : Type v) where
  conv : α → β

class inductive Inh (α : Type u) : Prop where
  | intro : α → Inh α

structure Wrap where
  {α : Type u}
  [inst : Inhabited α]
  val : α

variable (ι : Type) in
structure Family where
  carrier : ι → Type
  zero : ∀ i, carrier i

inductive Acc' {α : Sort u} (r : α → α → Prop) : α → Prop where
  | intro (x : α) (h : ∀ y, r y x → Acc' r y) : Acc' r x

inductive Unit' where
  | unit

inductive Empty'

structure Nothing where

private inductive Hidden where
  | a (n : Nat)
  | b

protected structure Inner where
  protected data : Nat
  private secret : Nat

def origin : Point := { x := 0, y := 0 }
def moved (p : Point) : Point3 := { p with z := 1 }
def config : Config := {}
def wide : Config := { width := 200 }

instance : Magma Nat := ⟨Nat.add⟩
instance : Semi Nat := { assoc := Nat.add_assoc }
instance : Unital Nat where
  zero := 0
  left_id := Nat.zero_add
instance natMonoid : Monoid' Nat where
def useMonoid [Monoid' α] (a : α) : α := Magma.op a Zero'.zero

end User
