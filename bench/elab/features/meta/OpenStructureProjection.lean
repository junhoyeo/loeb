/-! `?s.1 =?= t.1` assigns `t` as it is, before `t` unfolds. -/

class Order (α : Type) where
  le : α → α → Prop
class Upper (α : Type) extends Order α where
  sup : α → α → α
class Lower (α : Type) extends Order α where
  inf : α → α → α
class Both (α : Type) extends Upper α, Lower α

axiom Upper.ext {α : Type} {A B : Upper α} (h : ∀ x y : α, A.le x y ↔ B.le x y) : A = B

theorem both {α : Type} {A B : Both α} (H : ∀ x y : α, A.toLower.le x y ↔ B.toLower.le x y)
    (h : ∀ x y : α, A.inf x y = B.inf x y) : A = B := by
  cases A
  cases B
  cases Upper.ext H
  congr
  funext x y
  exact h x y
