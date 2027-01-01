-- lean: reject
def both (p q : Prop) : Prop := p ∧ q
@[congr] theorem probe {p p' q : Prop} (h : p ↔ p') (k : p ↔ p') : both p q ↔ both p' q := by rw [h]
