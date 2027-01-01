-- lean: accept
theorem firstOnly (a b : Nat) (h : a = b) : a + a = b + a := by
  rw (occs := [1]) [h]

theorem secondOnly (a b : Nat) (h : a = b) : a + a = a + b := by
  rw (occs := [2]) [h]

theorem bothListed (a b c : Nat) (h : a = b) : a + a + c * a = b + b + c * a := by
  rw (occs := [1, 2]) [h]

theorem inHypothesis (a b : Nat) (h : a = b) (k : a + a = 3) : b + a = 3 := by
  rw (occs := [1]) [h] at k
  exact k

theorem allButOne (a b c : Nat) (h : a = b) : a + a = b + c → a + a = b + c := by
  intro k
  rw (occs := .neg [2]) [h]
  rw [h] at k ⊢
  exact k
