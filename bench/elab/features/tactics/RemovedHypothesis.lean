-- lean: accept

-- After `clear` the value of `k` names a hypothesis that the goal of the compiled tactic does not have.
theorem use (n : Nat) (h : n = 0 ∨ n = 1) : n ≤ 1 := by
  have k : n = 0 ∨ n = 1 := h
  rcases h with h | h
  · omega
  · omega
