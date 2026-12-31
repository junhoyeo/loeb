-- lean: accept
theorem probeIntro (p : Prop) : p → p := by intro h; exact h
