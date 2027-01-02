-- lean: accept
module
public import Init.Data.List.Lemmas
public import Init.PropLemmas
@[expose] public section
universe u
namespace CC
def one {X : Type u} (U : X → Prop) [∀ x, Decidable (U x)] (h : ∃ x, U x) (y : X) : Nat := if U y then 0 else 1
def two {X : Type u} (U V : X → Prop) [∀ x, Decidable (U x)] [∀ x, Decidable (V x)] (h : ∃ x, U x ∧ V x) (y : X) : Nat :=
  if U y ∧ V y then 0 else 1
def dep {X : Type u} (U : X → Prop) [inst : ∀ x, Decidable (U x)] (x : X) (h : decide (U x) = true) (k : ∃ x, U x) : Nat :=
  if U x then 0 else 1
def deq {X : Type u} [inst : DecidableEq X] (l : List X) (a : X) (h : a ∈ l) (k : (l.erase a).length = 3) : Nat := l.length
def bare (p : Prop) [Decidable p] (h : decide p = true) : Nat := if p then 0 else 1
theorem t1 {X : Type u} (U V : X → Prop) [∀ x, Decidable (U x)] [∀ x, Decidable (V x)] (e : U = V) (h h') (y : X) :
    one U h y = one V h' y := by simp only [e]
theorem t2 {X : Type u} (U V W : X → Prop) [∀ x, Decidable (U x)] [∀ x, Decidable (V x)] [∀ x, Decidable (W x)]
    (e : U = V) (h h') (y : X) : two U W h y = two V W h' y := by simp only [e]
theorem t3 {X : Type u} (U V : X → Prop) [∀ x, Decidable (U x)] [∀ x, Decidable (V x)] (e : U = V) (x : X) (h h' k k') :
    dep U x h k = dep V x h' k' := by simp only [e]
theorem t4 (p q : Prop) [Decidable p] [Decidable q] (e : p = q) (h h') : bare p h = bare q h' := by simp only [e]
end CC
