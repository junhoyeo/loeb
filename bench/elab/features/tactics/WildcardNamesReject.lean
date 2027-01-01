-- lean: reject

theorem many (p : Prop) (h : p ∨ p) : p := by
  cases h with | _ hp hq => exact hp
