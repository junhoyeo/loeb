-- lean: accept
-- `ext` on a target that still has the hole of another goal
@[ext] structure P2 (α : Type) where
  a : α
  b : α
theorem e1 (f : Nat → Nat) : ∃ g : Nat → Nat, (fun x => g x) = fun x => f x := by
  refine ⟨?g, ?h⟩
  case h => ext x; exact rfl
theorem e3 (a b : P2 Nat) (h : a.a = b.a) (k : a.b = b.b) : ∃ c : Nat, P2.mk (a.a + c) a.b = P2.mk (b.a + 0) b.b := by
  refine ⟨?c, ?h⟩
  case h =>
    ext
    · exact congrArg (· + 0) h
    · exact k
theorem e5 (f g : Nat → P2 Nat) (h : ∀ x, (f x).a = (g x).a) (k : ∀ x, (f x).b = (g x).b) : ∃ r : Nat → P2 Nat, f = r := by
  refine ⟨?r, ?h⟩
  case h => ext x : 1; exact (rfl : f x = f x)
