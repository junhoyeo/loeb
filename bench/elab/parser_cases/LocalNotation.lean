import Lean
def foo : Nat := 5
set_option quotPrecheck false in
local notation "f₀" => foo
theorem l1 : f₀ = 5 := rfl
open Nat in
local notation "g₀" => succ 1
theorem l2 : g₀ = 2 := rfl
section
open Nat in
local infixl:65 " +++ " => Nat.add
theorem l3 : 1 +++ 2 = 3 := rfl
end
theorem l4 : f₀ + g₀ = 7 := rfl
namespace N1
scoped notation a " ::: " b => Nat.add a b
end N1
namespace N2
open N1
scoped notation (priority := high) a " ::: " b => Nat.mul a b
theorem l5 : (3 ::: 2) = 6 := rfl
end N2
