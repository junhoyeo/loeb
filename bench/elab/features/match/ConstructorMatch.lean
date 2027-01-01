/-! A match in the type of a constructor, in a parameter, an index type or the type of a field. -/

namespace Outer

inductive Rel : (Fin 2 → Nat) → Prop
  | first : ∀ {a b : Nat}, Rel (fun | 0 => a | 1 => b)
  | second : ∀ {a : Nat}, Rel (fun | 0 => a | 1 => a + 1) → Rel (fun | ⟨0, _⟩ => 0 | ⟨_ + 1, _⟩ => a)

inductive Indexed : (match true with | true => Nat | false => Bool) → Type
  | mk : Indexed (5 : Nat)

inductive Param (n : match false with | true => Nat | false => Bool) : Type
  | mk : Param n

structure Fields where
  kind : Bool
  value : match kind with | true => Nat | false => Bool
  other : match kind, value with | true, v => v = v | false, v => v = v

structure Default (n : Nat) where
  size : Nat := match n with | 0 => 1 | k + 1 => k
  small : (match size with | 0 => True | _ => size < 10) := by first | trivial | decide
  both : (match n, size with | 0, 0 => Nat | _, _ => Bool)

mutual
inductive Even : Nat → Prop
  | zero : Even (match 0 with | 0 => 0 | n + 1 => n)
  | succ : Odd n → Even (n + 1)
inductive Odd : Nat → Prop
  | succ : Even n → Odd (match n with | 0 => 1 | k + 1 => k + 2)
end

end Outer
