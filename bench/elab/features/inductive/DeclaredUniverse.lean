-- lean: accept
def Fam (σ : Type v) (R : Type u) := (σ → Nat) → R
structure Hom (α : Type u) (β : Type v) where
  run : α → β
class Fn (F : Sort a) (α : outParam (Sort b)) (β : outParam (Sort c)) where
  coe : F → α → β
instance {α : Type u} {β : Type v} : Fn (Hom α β) α β := ⟨Hom.run⟩
instance {α : Type u} {β : Type v} : CoeFun (Hom α β) (fun _ => α → β) := ⟨Fn.coe⟩
def first {σ : Type v} {R : Type u} : Hom (Fam σ R) R := ⟨fun f => f fun _ => 0⟩
structure S (R : Type u) where
  p : Fam Bool R
  h : Fn.coe first p = Fn.coe first p
  n : Nat
structure S2 (R : Type u) where
  p : Fam Bool R
  h : first p = first p
  n : Nat
inductive N (R : Type u) where
  | mk (p : R) (q : Fam Bool R) (h : Fn.coe first q = p) (l : List (N R))
structure Two.{w} : Type (w + 1) where
  F : Type w
  p : Fam Bool F
  h : Fn.coe first p = Fn.coe first p
  n : Nat
inductive Three (R : Type u) where
  | a (q : Fam Bool R) (h : Fn.coe first q = Fn.coe first q) (n : Nat)
  | b
  | c (q : Fam Bool R) (v : { r : R // Fn.coe first q = r })
