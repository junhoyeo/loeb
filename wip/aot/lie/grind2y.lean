import Mathlib.Logic.Relation
theorem grind2_0 {α : Type*} {r : α → α → Prop} [IsTrans α r]
    (h : ∀ a b c, r a b → r a c → Relation.Join r b c) : IsTrans α (Relation.Join r) := by
  grind [isTrans_def, Relation.Join]
theorem grind2_1 {α : Type*} {r : α → α → Prop} [IsTrans α r]
    (h : ∀ a b c, r a b → r a c → Relation.Join r b c) : IsTrans α (Relation.Join r) := by
  grind [isTrans_def, Relation.Join]
theorem grind2_2 {α : Type*} {r : α → α → Prop} [IsTrans α r]
    (h : ∀ a b c, r a b → r a c → Relation.Join r b c) : IsTrans α (Relation.Join r) := by
  grind [isTrans_def, Relation.Join]
