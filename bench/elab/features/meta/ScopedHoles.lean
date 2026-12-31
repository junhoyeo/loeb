-- lean: accept
theorem probe {α : Type} (l : List α) : l = l ∨ ∃ L b, l = L ++ [b] := Or.inl rfl
