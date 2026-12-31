-- lean: accept
class Op (α : Type u) where
  op : α → α → α

class Act (α : Type u) (β : Type v) [Op α] where
  act : α → β → β
  act_op : ∀ a b x, act (Op.op a b) x = act a (act b x)

structure Hom (α : Type u) (β : Type v) [Op α] [Op β] where
  map : α → β
  map_op : ∀ a b, map (Op.op a b) = Op.op (map a) (map b)

inductive Word (α : Type u) (β : Type v) [Op α] [Act α β] : Nat → β → Type (max u v) where
  | nil (x : β) : Word α β 0 x
  | step (a : α) {n : Nat} {x : β} : Word α β n x → Word α β (n + 1) (Act.act a x)

class ActHom (α : Type u) (β : Type v) [Op α] [Act α β] (f : β → β) : Prop where
  comm : ∀ (a : α) x, f (Act.act a x) = Act.act a (f x)
