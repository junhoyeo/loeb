axiom prior : Prop
axiom witness : prior
theorem liveOmega (n : Nat) : n ≤ n.succ := by omega
theorem liveGrind (h : prior) : prior := by grind
theorem uses (h : prior) : prior ∧ 0 ≤ 1 := ⟨liveGrind h, by omega⟩
