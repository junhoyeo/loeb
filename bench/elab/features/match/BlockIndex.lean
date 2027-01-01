module
/-! All helpers of a structure or an inductive type share one index: the field types come first, and every
`by` of a field counts although its name has no number. -/

public section
structure Mixed (α : Type) (r : α → α → Prop) where
  total : ∀ a b : α, r a b ∨ r b a := by first | assumption | trivial
  kind : Bool := match total, true with | _, true => true | _, false => false
  refl : ∀ a, r a a := by intro a; cases total a a <;> assumption
  size : (match kind with | true => Nat | false => Bool) := by first | exact 0 | exact true
  last : ∀ a : α, r a a ∧ True := by exact fun a => ⟨refl a, trivial⟩
  given a : r a a ∨ False := (by exact Or.inl (refl a))
structure Child (α : Type) (r : α → α → Prop) extends Mixed α r where
  more : (match kind with | true => Nat | false => Bool) → Nat := fun _ => 1
  other a : r a a ∨ True := (by exact Or.inr trivial)
inductive After : Nat → Prop
  | one (h : 1 < 2 := by decide) : After (match 0 with | 0 => 1 | n + 1 => n)
  | two (k : Nat) (h : k < k + 1 := by omega) : After (match k with | 0 => 1 | n + 1 => n + 2)
