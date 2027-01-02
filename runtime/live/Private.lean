module

public import Lean

-- The type leads to `IO.Promise`, which has a field of a private type.
public def same (x : Lean.MetaM Unit) : Lean.MetaM Unit := x
theorem usesGrind (p q : Prop) (h : p ∧ q) : q ∧ p := by grind

-- The matcher of a private definition is private. Lean makes its splitter on demand under a name that it does not reserve.
def countDown (n : Nat) : (i : Nat) → i ≤ n → Bool
  | 0, _ => true
  | i + 1, h => countDown n i (by omega)
theorem countDownTrue (n i : Nat) (h : i ≤ n) : countDown n i h = true := by
  induction i with
  | zero => simp [countDown]
  | succ m ih => simp only [countDown, ih]
theorem afterSplitter (a b : Nat) (h : a < b) : a ≤ b := by omega
