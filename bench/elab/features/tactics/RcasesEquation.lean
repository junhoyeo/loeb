-- lean: accept
theorem probe (o : Option Nat) (q : Prop) (h : ∀ x, o = x → q) : q := by
  rcases e : o with _ | b
  · exact h _ e
  · exact h _ e
