-- lean: accept
class C (α : Type) where
  c : α
mutual
inductive M1 (α : Type) [C α] where | a | n (x : M2 α)
inductive M2 (α : Type) [C α] where | b | n (x : M1 α)
end
mutual
structure R1 (α : Type) [C α] where
  x : Option (R2 α)
structure R2 (α : Type) [C α] where
  y : Option (R1 α)
end
