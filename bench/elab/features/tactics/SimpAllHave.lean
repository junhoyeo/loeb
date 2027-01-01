theorem w5 (x : Nat) (h : 0 < x) : x.pred.succ = x := by
  have := Nat.succ_pred_eq_of_pos h
  simp_all
