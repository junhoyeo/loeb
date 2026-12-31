-- lean: accept
theorem probeRewrite (a b : Nat) (h : a = b) : a.succ = b.succ := by rw [h]
