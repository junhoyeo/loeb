-- lean: accept

-- `some'` is no constructor, so `simp` needs the equations of the matcher. Lean makes them with the
-- splitter, which takes a number: the lemma of `Nat.succ_inj` has the number after it.
def Opt (α : Type) := Option α
@[match_pattern] def Opt.none' {α : Type} : Opt α := Option.none
@[match_pattern] def Opt.some' {α : Type} (a : α) : Opt α := Option.some a
structure Box where
  run : Opt Nat → Nat
def val : Box where
  run
    | Opt.none' => 0
    | Opt.some' n => n + 1
theorem numbered (n m : Nat) (h : val.run (Opt.some' n) = val.run (Opt.some' m)) (k : ¬ n < m) : n = m ∧ m ≤ n := by
  simp only [val] at h
  simp only [Nat.add_right_cancel_iff] at h
  simp only [Nat.not_lt] at k
  exact ⟨h, k⟩
