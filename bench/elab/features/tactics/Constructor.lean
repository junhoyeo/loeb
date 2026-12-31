-- lean: accept
theorem probeCtor (p : Prop) (h : p) : p ∧ p := by constructor <;> exact h
