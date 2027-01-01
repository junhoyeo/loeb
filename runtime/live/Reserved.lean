-- `grind` makes congruence theorems such as `List.getLast.hcongr_3` once for the file.
theorem firstCongr (a b : List Nat) (ha : a ≠ []) (hb : b ≠ []) (h : a = b) : a.getLast ha = b.getLast hb := by grind
theorem secondCongr (a b : List Nat) (ha : a ≠ []) (hb : b ≠ []) (h : a = b) : b.getLast hb = a.getLast ha := by grind
theorem twice (a b : List Nat) (ha : a ≠ []) (hb : b ≠ []) (h : a = b) :
    a.head ha = b.head hb ∧ b.head hb = a.head ha := ⟨by grind, by grind⟩
theorem last (p : Prop) (h : p) : p := by grind
-- Lean makes the splitter and the equations of the matcher of `List.filter`.
theorem filtered (l : List Nat) (p : Nat → Bool) : (l.filter p).length ≤ l.length := by induction l with grind
-- The default value of an argument calls `omega`; the command itself has no compiled syntax.
theorem finIndex (l : List Nat) (n : Fin l.length) : l[n.val] = l.get n := rfl
-- `grind` sees the annotation that `have` and `suffices` leave on the goal, so it does not introduce.
theorem afterHave (l : List Nat) (h : ∀ x ∈ l, x = 1) : ∀ x ∈ l, x + 0 = 1 := by
  have : ∀ x ∈ l, x = 1 := h
  grind
theorem inSuffices (l : List Nat) (h : ∀ x ∈ l, x = 1) : ∀ x ∈ l, x + 0 = 1 := by
  suffices h2 : ∀ x ∈ l, x = 1 by grind
  exact h
