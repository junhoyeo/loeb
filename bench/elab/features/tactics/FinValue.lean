-- lean: accept

-- Fin.isValue brings a numeral below its bound; a bound that is no numeral stops it.
theorem reduced (p : Fin 3 → Prop) (h : p 1) : p 4 := by simp; exact h
theorem sum (p : Fin 3 → Prop) (h : p 1) : p (0 + 1) := by simp; exact h
theorem openBound (n : Nat) (p : Fin (n+1) → Prop) (h : p 0) : p 0 ∧ True := by simp; exact h
theorem computedBound (p : Fin (2+1) → Prop) (h : p 1) : p 1 ∧ True := by simp; exact h
theorem dsimped (p : Fin (2+1) → Prop) (h : p 1) : p 7 ∧ True := by dsimp; simp; exact h
