-- lean: accept

-- `case'` keeps what its block leaves, before the other goals, and a single goal keeps its tag.
theorem two (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  constructor
  case' right => skip
  exact hq
  exact hp

theorem tagged (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  constructor
  case' right => have h := hq
  case right => exact h
  case left => exact hp

theorem split (p q r : Prop) (hp : p) (hq : q) (hr : r) : r ∧ p ∧ q := by
  constructor
  case' right => constructor
  exact hp
  exact hq
  exact hr

theorem each (p : Prop) (hp : p) : p ∧ p := by
  constructor
  case' left | right => skip
  exact hp
  exact hp

theorem inner {n m k : Nat} (h : n < m) (g : m < k) : n < k := by
  first
    | with_reducible
        apply Nat.lt_trans ?h ?g
        case' h => assumption
      assumption
