-- lean: accept

-- A type with a name below `_root_` stays in the namespace of the command.
namespace Quiv
class Rev (V : Type u) where
  rev' : V → V
def reverse {V : Type u} [Rev V] (a : V) : V := Rev.rev' a
structure Fun (U : Type u) (V : Type v) where
  map : U → V
variable {U : Type u} {V : Type v} [Rev U] [Rev V]
class _root_.Pre.MapRev (φ : Fun U V) : Prop where
  map_rev' : ∀ e : U, φ.map (reverse e) = reverse (φ.map e)
structure _root_.Pre.S (φ : Fun U V) where
  a : U
  b : V := reverse (φ.map a)
inductive _root_.Pre.I (φ : Fun U V) : U → Prop where
  | mk (e : U) : I φ (reverse e)
theorem _root_.Pre.map_rev (φ : Fun U V) [Pre.MapRev φ] (e : U) : φ.map (reverse e) = reverse (φ.map e) := Pre.MapRev.map_rev' e
end Quiv
namespace Outer
def here : Nat := 1
inductive _root_.Far.T (α : Type) where
  | nil
  | cons (n : Fin (here + 1)) (t : T α)
inductive _root_.Top : Nat → Prop where
  | z : Top here
mutual
inductive _root_.Far.Ev : Nat → Prop where
  | z : Ev 0
  | s : Od n → Ev (n + here)
inductive _root_.Far.Od : Nat → Prop where
  | s : Ev n → Od (n + 1)
end
structure _root_.Far.P extends Quiv.Fun Nat Nat where
  q : map here = 0
inductive _root_.Far.C where
  | a | b
  deriving DecidableEq
structure _root_.Far.D where
  n : Nat := here
  deriving BEq
end Outer
