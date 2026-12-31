-- lean: accept

-- A simp set of another attribute than `simp`, by its name.
theorem named (c : Prop) [Decidable c] (a b : Nat) :
    (if c then a else b) = (if _ : c then a else b) := by
  simp only [wf_preprocess]
theorem withOthers (c : Prop) [Decidable c] (a b : Nat) (h : a = b) :
    (if c then a else b) = (if _ : c then b else b) := by
  simp only [h, wf_preprocess]
