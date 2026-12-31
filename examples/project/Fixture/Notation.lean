module

public import Fixture.Core

/-! A notation and a scoped notation over another file's structure. -/

public section

notation "⟪" a ", " b "⟫" => Pair.mk a b

namespace Pair

scoped postfix:max "ˢ" => Pair.swap

theorem swap_mk (a b : Nat) : ⟪a, b⟫ˢ = ⟪b, a⟫ := rfl

end Pair

end
