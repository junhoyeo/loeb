-- lean: accept
/-! Unsafe types: no positivity check, no `SizeOf` and injectivity lemmas, and unsafe auxiliaries. -/

unsafe inductive Fun where
  | leaf
  | fn (f : Fun → Nat) (n : Nat)
  | wrap (g : Fun → Fun)

unsafe def Fun.count : Fun → Nat
  | .leaf => 0
  | .fn f n => f .leaf + n
  | .wrap g => (g .leaf).count

unsafe inductive Nest (α : Type u) : Nat → Type u where
  | nil : Nest α 0
  | cons (a : α) (l : List (Nest α 0)) : Nest α 1

unsafe def start : Nat := 7

unsafe structure Base where
  count : Nat := start
  label : String := "x"

structure Other where
  flag : Bool

unsafe structure Derived (α : Type) extends Base, Other where
  value : α
  again : Nat := count + 1

unsafe class Act (α : Type) where
  act : α → α

mutual
unsafe inductive Ping where
  | stop
  | next (p : Pong → Ping)
unsafe inductive Pong where
  | next (p : Ping)
end

unsafe inductive Less : Nat → Prop where
  | zero : Less 0
  | step (h : Less n) : Less (n + 1)

unsafe inductive Flag where
  | on | off | none

unsafe def Flag.num (f : Flag) : Nat := match f with
  | .on => 1
  | _ => 0
