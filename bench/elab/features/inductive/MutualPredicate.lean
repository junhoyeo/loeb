-- lean: accept
mutual
inductive Ev : Nat → Prop where
  | zero : Ev 0
  | succ {n : Nat} : Od n → Ev (n + 1)
inductive Od : Nat → Prop where
  | succ {n : Nat} : Ev n → Od (n + 1)
end
mutual
inductive PA {α : Type u} (r : α → α → Prop) : α → Prop where
  | base (a : α) : r a a → PA r a
  | step (a : α) (h : ∀ b, r a b → PB r b a) : PA r a
inductive PB {α : Type u} (r : α → α → Prop) : α → α → Prop where
  | mk (a b : α) : PA r a → PA r b → PB r a b
end
inductive All {α : Type u} (p : α → Prop) : List α → Prop where
  | nil : All p []
  | cons {a : α} {l : List α} : p a → All p l → All p (a :: l)
inductive T where
  | node : List T → T
inductive Good : T → Prop where
  | node (ts : List T) : All Good ts → Good (.node ts)
