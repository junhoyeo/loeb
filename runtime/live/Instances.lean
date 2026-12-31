-- The mirror adds these without elaborating them again. Each `grind` needs what came before it.
class Small (n : Nat) : Prop where
  bound : n ≤ 10
theorem useSmall (n : Nat) [h : Small n] : n ≤ 10 := h.bound
instance three : Small 3 := ⟨by omega⟩
instance (priority := low) [Small n] : Small (n - 1) where
  bound := by have := useSmall n; omega
theorem findsThree : 3 ≤ 10 := by grind [useSmall 3]
theorem findsTwo : 3 - 1 ≤ 10 := by grind [useSmall (3 - 1)]
section
local instance four : Small 4 := ⟨by omega⟩
theorem findsFour : 4 ≤ 10 := by grind [useSmall 4]
end
def twice (n : Nat) : Nat := n + n
@[grind =] theorem twice_eq (n : Nat) : twice n = n + n := rfl
theorem usesTwice (n : Nat) : twice n + 1 = n + n + 1 := by grind
variable (k : Nat) in
theorem behindIn (h : k = 3) : twice k = 6 := by grind
theorem usesBehindIn : twice 3 = 6 := by grind [behindIn]
