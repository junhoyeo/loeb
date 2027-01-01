-- lean: accept
/-! The universe levels in compiled recursion are the ones of the types, not their normal forms. -/
namespace RecursionLevels
universe u v b

def one {γ : Type u} {α : Type v} {κ : Type b} (a : α) (x : κ) : List Nat → γ → α × κ × γ
  | [], g => (a, x, g)
  | _ :: l, g => one a x l g

mutual
def left {γ : Type u} {α : Type v} {κ : Type b} (a : α) (g : γ) (x : κ) : List Nat → α × κ
  | [] => (a, x)
  | _ :: l => right a g x l
def right {γ : Type u} {α : Type v} {κ : Type b} (a : α) (g : γ) (x : κ) : List Nat → α × κ
  | [] => (a, x)
  | _ :: l => left a g x l
end

mutual
/-- The two result types have levels that are equal and written differently. -/
def swap {α : Type v} {κ : Type b} (a : α) (x : κ) : List Nat → α × κ
  | [] => (a, x)
  | _ :: l => ((swap' a x l).2, (swap' a x l).1)
def swap' {α : Type v} {κ : Type b} (a : α) (x : κ) : List Nat → κ × α
  | [] => (x, a)
  | _ :: l => ((swap a x l).2, (swap a x l).1)
end

def go {γ : Type u} {α : Type v} {κ : Type b} (a : α) (x : κ) (g : γ) (l : List Nat) : α × κ × γ := loop l
where loop : List Nat → α × κ × γ
  | [] => (a, x, g)
  | _ :: l => loop l

def halves {α : Type v} {κ : Type b} (a : α) (x : κ) (n : Nat) (m : Nat) : α × κ :=
  if _ : n = 0 then (a, x) else halves a x (n / 2) (m + 1)
termination_by n
decreasing_by omega

mutual
def up {α : Type v} {κ : Type b} (a : α) (x : κ) (n : Nat) : α × κ :=
  if _ : n = 0 then (a, x) else ((down a x (n / 2)).2, (down a x (n / 2)).1)
termination_by n
decreasing_by all_goals omega
def down {α : Type v} {κ : Type b} (a : α) (x : κ) (n : Nat) : κ × α :=
  if _ : n = 0 then (x, a) else ((up a x (n / 2)).2, (up a x (n / 2)).1)
termination_by n
decreasing_by all_goals omega
end
end RecursionLevels
