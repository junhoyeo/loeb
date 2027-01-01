-- lean: reject
theorem left_open (p q : Prop) (hp : p) : p ∧ q := by
  constructor
  case' right => skip
  exact hp
  exact hp
