import Mathlib.Tactic.DSimpPercent
-- Lean sorts an open universe behind the parameters, also in what runs in the VM. It needs Mathlib, as SetTerms.lean does.
universe u₁ u₂
theorem q1 {R : Type u₁} (M : Type _) (f : R → M) : dsimp% (f = id f) := rfl
theorem q2 {R : Type u₁} (M : Type _) (N : Type _) (f : R → M → N) : dsimp% (f = id f) := rfl
theorem q3 {R : Type u₁} (M : Type _) (x : R × M) : dsimp% (x = id x) := rfl
theorem q4 {R : Type u₁} (M : Type _) (f : R → M) : dsimp% ((fun g : R → M => g = f) f) := rfl
