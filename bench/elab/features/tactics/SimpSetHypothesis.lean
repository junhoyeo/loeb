-- lean: accept

-- A hypothesis hides the simp set with the same name.
theorem viaSet (a b : Nat) (h : (a : Int) + 1 = b) : ((a + 1 : Nat) : Int) = b := by
  simp only [push_cast]; exact h
theorem viaHypothesis (a b : Nat) (h : a = b) (push_cast : b = 3) : a = 3 := by simp only [h, push_cast]
