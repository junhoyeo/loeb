import Mathlib.Tactic.TypeStar
universe w
variable {α : Type*} {β : Type*} {γ : Type w}
def f1.{l} (x : Sort l) (a : α) (b : β) (c : γ) : Type l := PLift x
theorem t1.{l} (x : Sort l) (a : α) (b : β) (c : γ) (y : x) : y = y := rfl
axiom ax1.{l} (x : Sort l) (a : α) (b : β) (c : γ) : Nat
opaque op1.{l} (x : Sort l) (a : α) (b : β) (c : γ) : Nat
abbrev ab1.{l} (x : Sort l) (a : α) (b : β) (c : γ) : Nat := 1
def d2.{l, k} (x : Sort l) (z : Sort k) (a : α) (e : Type*) : Nat := 1
instance in1.{l} (x : Sort l) [Inhabited α] : Inhabited (PLift (α → x) → α) := ⟨fun _ => default⟩
inductive I1.{l} (x : Type l) where | mk (a : α) (b : β) (c : γ) (y : x)
structure S1.{l} (x : Type l) where
  a : α
  y : x
  c : γ
class C1.{l} (x : Type l) where
  a : α
  y : x
mutual
def m1.{l} (x : Sort l) (a : α) : Nat → Nat | 0 => 1 | n+1 => m2 x a n
def m2.{l} (x : Sort l) (a : α) : Nat → Nat | 0 => 2 | n+1 => m1 x a n
end
mutual
inductive J1.{l} (x : Type l) where | mk (a : α) (y : x) | n (j : J2 x)
inductive J2.{l} (x : Type l) where | mk (j : J1 x)
end
def rec1.{l} {m : List α → Sort l} (z : m []) (s : ∀ a l, m l → m (a :: l)) : ∀ l, m l
  | [] => z
  | a :: l => s a l (rec1 z s l)
def body1.{l} (x : Sort l) (a : α) : Nat := go 3
where go : Nat → Nat
  | 0 => 1
  | n+1 => go n
def body2.{l} (x : Sort l) (a : α) (xs : List β) : List (α × β) := go xs
where go : List β → List (α × β)
  | [] => []
  | y :: ys => (a, y) :: go ys
def wf1.{l} (x : Sort l) (a : α) (n : Nat) : List α := if n = 0 then [] else a :: wf1 x a (n - 1)
termination_by n
partial def pa1.{l} (x : Sort l) (a : α) (n : Nat) : List α := a :: pa1 x a n
