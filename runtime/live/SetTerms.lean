import Mathlib.Algebra.BigOperators.Group.Finset.Defs
import Mathlib.Order.Interval.Finset.Nat
import Mathlib.Order.Filter.Basic
open Finset BigOperators Filter
def s1 (s : Finset Nat) : Nat := ∑ x ∈ s, x
theorem s2 (s : Finset Nat) (f : Nat → Nat) : ∑ x ∈ s, f x = ∑ x ∈ s, f x := rfl
def s3 (n : Nat) : Finset Nat := {x ∈ Finset.range n | x < 3}
def s4 : Finset (Fin 3) := {x | x < 2}
def s5 : Finset (Fin 3) := {x : Fin 3 | x < 2}
def s6 (s : Finset (Fin 3)) : Finset (Fin 3) := {x ∉ s | x < 2}
def s7 : Finset (Fin 3) := {x ≠ 1 | x < 2}
def s8 : Finset Nat := {x ≤ 7 | x < 2}
def s9 : Set Nat := {x ≤ 7 | x < 2}
def t1 (s : Set Nat) : Set Nat := {x ∈ s | x < 2}
theorem t2 (s t : Set Nat) (h : s ⊂ t) : s ⊂ t := h
theorem t3 (s t : Finset Nat) (h : s ⊃ t) : s ⊃ t := h
theorem t4 (s t : Set Nat) (h : s ⊇ t) : s ⊇ t := h
theorem t5 (l : Filter Nat) (f g : Nat → Nat) (h : f =ᶠ[l] g) : f =ᶠ[l] g := h
theorem t6 (l : Filter Nat) (f g : Set Nat) (h : f =ᶠ[l] g) : f ≤ᶠ[l] g → f =ᶠ[l] g := fun _ => h
def t7 : Finset Nat → Set Nat := (↑)
def t8 : Nat → Int := (↑)
theorem t9 (s : Finset Nat) (h : ∑ x ∈ s with x < 3, x = 0) : ∑ x ∈ s with x < 3, x = 0 := h
