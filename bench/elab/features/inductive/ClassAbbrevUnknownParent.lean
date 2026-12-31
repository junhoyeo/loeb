-- lean: reject
class P (α : Type u) where
  p : α
class Q (α : Type u) where
  q : α → α
class abbrev Bad (α : Type u) := P α, Nope α
