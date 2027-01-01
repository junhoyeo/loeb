-- lean: accept
/-! `case'` leaves the goals that it does not solve, in front of the others and with their tag. -/

theorem keeps (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  constructor
  case' right => skip
  · exact hq
  · exact hp
theorem tagged (p q r : Prop) (hp : p) (hq : q) (hr : r) : p ∧ q ∧ r := by
  refine ⟨?a, ?b⟩
  case' b => refine ⟨?c, ?d⟩
  case c => exact hq
  case d => exact hr
  case a => exact hp
theorem renamed (p q : Nat → Prop) (hp : ∀ n, p n) (hq : ∀ n, q n) : (∀ n, p n) ∧ (∀ n, q n) := by
  refine ⟨fun _ => ?a, fun _ => ?b⟩
  case' a | b k => skip
  case b => exact hq k
  case a => exact hp _
theorem reducible (a b c : Nat) (h : a < b) (k : b ≤ c) : a < c := by
  with_reducible
    apply Nat.lt_of_lt_of_le ?h
    case' h => assumption
  exact k
