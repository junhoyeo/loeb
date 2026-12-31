module
-- A tactic in a public statement makes a private theorem, and Lean wraps it in a public one.
public section
theorem byLia {l : List α} (h : l.length = 1) : l = [l.get ⟨0, by lia⟩] := by
  cases l with
  | nil => grind
  | cons a t => grind
-- This statement makes its own private theorem and reuses the public one.
theorem byOmega {l : List α} (h : l.length = 1) : l = [l.get ⟨0, by omega⟩] := by
  cases l with
  | nil => grind
  | cons a t => grind
private theorem hidden {l : List α} (h : l.length = 1) : l = [l.get ⟨0, by lia⟩] := by
  cases l with
  | nil => grind
  | cons a t => grind
