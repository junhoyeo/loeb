-- lean: accept

example (n : Nat) (h : ¬ n = 0) : InvImage (fun x1 x2 => x1 < x2) (fun x : Nat => x) (n / 2) n := by decreasing_tactic
theorem dt1 (n : Nat) (h : ¬ n = 0) : InvImage (fun x1 x2 => x1 < x2) (fun x : Nat => x) (n / 2) n := by decreasing_tactic
theorem dt2 (w i : Nat) (h : i < w) : InvImage (fun x1 x2 => x1 < x2) (fun x : Nat => w - x) (i + 1) i := by decreasing_tactic
theorem dt3 (w i : Nat) (h : i < w) : InvImage (fun x1 x2 => x1 < x2) (fun x : Nat => w - x) (i + 1) i := by
  clean_wf
  omega
