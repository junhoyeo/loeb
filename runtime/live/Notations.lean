import Lean
def both (p q : Prop) : Prop := p ∧ q
local infixr:35 " &&& " => both
theorem afterInfix (p q : Prop) (h : both p q) : q ∧ p := by grind [both]
prefix:max "↿" => Nat.succ
notation "⟪" x ", " y "⟫" => both x y
syntax "triv" : tactic
macro_rules | `(tactic| triv) => `(tactic| exact True.intro)
theorem afterNotation (a b : Nat) (h : a = b) : b = a := by grind
