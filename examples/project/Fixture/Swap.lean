module

public import Fixture.Notation

/-! Uses the simp lemmas, the notation and the instance through a public import. -/

public section

open Pair

theorem swap_swap (p : Pair) : pˢˢ = p := rfl

theorem swap_swap_left (p : Pair) : pˢˢ.left = p.left := by simp

theorem default_left : (default : Pair).left = 0 := rfl

end
