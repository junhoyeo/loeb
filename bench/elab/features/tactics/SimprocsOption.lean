-- lean: accept
set_option simprocs false in
theorem p1 (f : Nat → Nat) (h : f 5 = 1) : f 5 = 1 := by simp [h]
set_option simprocs false in
theorem p2 (x y : Nat) (h : x = y) : x + 0 = y := by simp [h]
theorem p3 (x : Nat) (h : x = 5) : x = 2 + 3 := by simp [h]
set_option simprocs false in
theorem p4 (x : Nat) (h : x = 5) : x = 2 + 3 := by rw [h]
set_option simprocs true in
theorem p5 (x : Nat) (h : x = 5) : x = 2 + 3 := by simp only [Nat.reduceAdd]; exact h
section
set_option simprocs false
theorem p6 (p q : Prop) (hp : p) (hq : q) : p ∧ q ∧ True := by simp only [hp, hq, and_self]
theorem p7 (a b : Nat) (h : a = b) : (if a = b then 1 else 2) = 1 := by simp [h]
theorem p8 (n : Nat) (h : n = 2 + 3) : n = 2 + 3 := by exact h
theorem p11 (f : Nat → Nat) (h : f (2 + 3) = 0) : f (2 + 3) = 0 := by
  set_option simprocs true in simp only [Nat.reduceAdd]
  set_option simprocs true in simp only [Nat.reduceAdd] at h
  exact h
theorem p9 (n : Nat) (f : Nat → Nat) (h : f (2 + 3) = n) : f (2 + 3) = n := by
  simp only [h]
theorem p10 (l : List Nat) (h : l = []) : l.length = 0 := by simp_all
end
