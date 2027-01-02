import Mathlib.Tactic.MkIffOfInductiveProp
@[mk_iff RT.cases] inductive RT (r : α → α → Prop) (a : α) : α → Prop
  | refl : RT r a a
  | tail {b c : α} : RT r a b → r b c → RT r a c
@[mk_iff] inductive Rg (r : α → α → Prop) (a : α) : α → Prop
  | refl : Rg r a a
  | single {b : α} : r a b → Rg r a b
@[mk_iff] inductive EG (r : α → α → Prop) : α → α → Prop
  | rel x y : r x y → EG r x y
  | refl x : EG r x x
  | symm x y : EG r x y → EG r y x
  | trans x y z : EG r x y → EG r y z → EG r x z
@[mk_iff] structure Two (m n : Nat) : Prop where
  eq : m = n
  sum : m + n = 2
@[mk_iff] inductive Ch (r : α → α → Prop) : α → List α → Prop
  | nil {a : α} : Ch r a []
  | cons {a b : α} {l : List α} : r a b → Ch r b l → Ch r a (b :: l)
@[mk_iff] inductive Ne' (α : Type u) : Prop
  | intro (a : α) : Ne' α
@[mk_iff] inductive Tr : Prop
  | intro : Tr
@[mk_iff] inductive Em (n : Nat) : Prop
@[mk_iff] inductive Fn (p : Nat → Prop) : Nat → Nat → Prop
  | both (n : Nat) (h : p n) : Fn p n n
  | off (n : Nat) : Fn p (n + 1) 0

namespace Sub
structure Base (n : Nat) : Prop where
  pos : 0 < n
@[mk_iff] structure Ext (n m : Nat) : Prop extends Base n where
  lt : n < m
  ex : ∃ k, n + k = m
@[mk_iff named_iff] class Cls (α : Type u) [Inhabited α] (p : α → Prop) : Prop where
  holds : p default
  all : ∀ a, p a → p a
variable {α : Type u} (r : α → α → Prop)
@[mk_iff] inductive Star : α → α → Prop
  | refl (a) : Star a a
  | step {a b c} : r a b → Star b c → Star a c
@[mk_iff] structure One (a : α) : Prop where
  only : r a a
inductive Late (r : α → α → Prop) : α → Prop
  | mk (a b : α) : r a b → Late r b
attribute [mk_iff] Late
end Sub

inductive Vec (α : Type u) : Nat → Type u
  | nil : Vec α 0
  | cons {n} : α → Vec α n → Vec α (n + 1)
@[mk_iff] inductive Vec.All {α : Type u} (p : α → Prop) : (n : Nat) → Vec α n → Prop
  | nil : Vec.All p 0 .nil
  | cons {n} (a : α) (v : Vec α n) : p a → Vec.All p n v → Vec.All p (n + 1) (.cons a v)
@[mk_iff] inductive Same {α : Type u} : (β : Type u) → α → β → Prop
  | rfl (a : α) : Same α a a
@[mk_iff] inductive Twice : Nat → Nat → Nat → Prop
  | mk (n : Nat) : Twice n n n
  | add (n m : Nat) : n < m → Twice n m (n + m)

inductive Plain (r : α → α → Prop) : α → α → Prop
  | refl (a : α) : Plain r a a
  | step (a b : α) : r a b → Plain r a b
mk_iff_of_inductive_prop Plain plain_cases
namespace Cmd
inductive Two : Nat → Prop
  | zero : Two 0
  | next (n : Nat) : Two n → Two (n + 2)
mk_iff_of_inductive_prop Cmd.Two Cmd.two_cases
theorem use (n : Nat) (h : Two n) : n = 0 ∨ ∃ m, Two m ∧ n = m + 2 := (two_cases n).1 h
end Cmd
mk_iff_of_inductive_prop List.Sublist sublist_cases
