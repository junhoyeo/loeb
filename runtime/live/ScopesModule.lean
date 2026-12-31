module

public import Mathlib.Order.Basic

/-! A `module` file sees the public constants of its imports, which Lean keeps in a map of its own. -/

public section

namespace Foo
theorem first (n : Nat) : n = n := rfl
scoped notation "one" => 1
end Foo

open Foo
theorem last (n : Nat) : n = n := rfl

end
