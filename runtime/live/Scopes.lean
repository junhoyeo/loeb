import Mathlib.Order.Basic

/-! Every kind of change to the state of a scoped extension, for `loeb.env_check.main`. -/

class Mark (n : Nat) : Prop where
  ok : n = n

namespace Foo
open Function
scoped instance one : Mark 1 := ⟨rfl⟩
section
local instance two : Mark 2 := ⟨rfl⟩
theorem second : Mark 2 := two
theorem flip (a b : Nat) (h : a = b) : b = a := h.symm
attribute [local simp] Nat.add_comm
end
section
open Classical
instance three : Mark 3 := ⟨rfl⟩
@[simp] theorem third (n : Nat) : (n = n) = True := eq_self n
end
namespace Bar.Baz
scoped instance four : Mark 4 := ⟨rfl⟩
end Bar.Baz
end Foo

section
open Foo
theorem usesOne : Mark 1 := Foo.one
open Foo.Bar.Baz
theorem usesFour : Mark 4 := Foo.Bar.Baz.four
end

theorem last (n : Nat) : n = n := rfl
