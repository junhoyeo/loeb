-- lean: reject
@[elab_as_elim] def natCases {motive : Nat → Sort u} (n : Nat) (zero : motive 0) (succ : ∀ k, motive (k+1)) : motive n :=
  match n with | 0 => zero | k+1 => succ k
theorem c5 (f : Nat → Nat) (n : Nat) (h : f n = 0) : f n < 1 := by
  cases f n using natCases with
  | zero => exact Nat.zero_lt_one
  | succ k => cases h
theorem c6 (n : Nat) : n = n := by
  cases n using natCases with
  | zero => rfl
