import Fixture.Swap
import Fixture.Private

/-! The root is not a `module`: it imports every module completely. -/

theorem both (p : Pair) : (p.swap.swap = p) ∧ (p.swap.left = p.right) := ⟨swap_swap p, by simp⟩
