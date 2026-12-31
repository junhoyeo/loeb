-- lean: accept

def ten : Nat → Nat → Nat
  | 0, 0 => 1
  | _, n => n
inductive C | a | b | c | d
def f : C → C → List Nat → Nat
  | .a, _, [] => 1
  | _, .b, x :: _ => x
  | _, _, x :: _ => x + 1
  | _, _, _ => 5
def g : Nat → String → Option Nat → Nat
  | 5, "a", _ => 1
  | n+3, _, some k => n + k
  | n, _, some 7 => n
  | n, _, _ => n
def named : List Nat → List Nat → Nat
  | l@(_ :: _), [] => l.length
  | [], m@(x :: _) => m.length + x
  | l, m => l.length + m.length
def last (d : Nat) : List Nat → Nat
  | [] => d
  | [a] => a
  | [_, b] => b
  | _ :: _ :: l => last d l
theorem split_last (l : List Nat) : last 0 l = last 0 l + 0 := by
  unfold last
  split <;> rfl
theorem simp_ten (n : Nat) (h : n ≠ 0) : ten 0 n = n := by simp [ten, h]
theorem split_ten (n m : Nat) (h : n ≠ 0) : ten m n = n := by
  unfold ten
  split
  · contradiction
  · rfl
theorem split_f (x y : C) : 1 ≤ f x y [] := by
  unfold f
  split <;> simp_all
theorem split_named (l m : List Nat) : named l m = named l m + 0 := by
  unfold named
  split <;> rfl
theorem string_match (n : Nat) : g 5 "a" (some n) = 1 := rfl
theorem string_beq : ("ab" == "ac") = false := rfl
