-- lean: accept
theorem probeCases (p q : Prop) (h : p ∧ q) : p := by cases h with | intro a _ => exact a
