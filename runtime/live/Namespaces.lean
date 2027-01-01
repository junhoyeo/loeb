-- The name of a theorem makes a namespace, which the later commands can open.
theorem outer.inner.fact (n : Nat) (h : n = 1) : n + n = 2 := by omega
open outer
open inner in
theorem opened (n : Nat) (h : n = 1) : n + n = 2 := by simp [fact n h]
namespace Here
theorem deep.fact (n : Nat) : n + 0 = n := rfl
open deep
theorem used (a b : Nat) (h : a = b) : b = a := by grind
end Here
open Here.deep
theorem last (n : Nat) (h : n < 2) : n < 3 := by omega
