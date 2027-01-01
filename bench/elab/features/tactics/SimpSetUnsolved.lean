-- lean: reject

theorem no (a b : Nat) (h : a = b) : a = 3 := by simp only [h, push_cast]
