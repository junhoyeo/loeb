-- lean: accept
universe u v w
inductive T (α : Type u) (β : Type v) where
  | leaf (a : α)
  | node (b : β) (l r : T α β)
namespace T
variable {α : Type u} {β : Type v}
def flip : T α β → T α β
  | leaf a => leaf a
  | node b l r => node b (flip r) (flip l)
def both : T α β → T α β × List β
  | leaf a => (leaf a, [])
  | node b l r => (node b (both l).1 (both r).1, b :: (both l).2)
def arrow : T α β → Nat → List (T α β)
  | leaf a, _ => [leaf a]
  | node _ l r, n => arrow l n ++ arrow r n
def high {γ : Type w} (f : α → γ) : T α β → T γ β
  | leaf a => leaf (f a)
  | node b l r => node b (high f l) (high f r)
mutual
def one : T α β → List (T α β)
  | leaf a => [leaf a]
  | node _ l r => two l ++ one r
def two : T α β → List (T α β)
  | leaf _ => []
  | node _ l r => one l ++ two r
end
end T
