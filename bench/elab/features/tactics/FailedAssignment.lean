-- lean: accept

-- `?r =?= ?r.flip.flip` has no solution for `?r`, although both sides are equal once `r` is known. So the second
-- `Row.rev` waits as a coercion until `apply` has seen the goal.
universe u v w

def Flip {α : Type u} (r : α → α → Prop) : α → α → Prop := fun a b => r b a

structure Row {α : Type u} (r : α → α → Prop) where
  at' : Nat → α

def Row.rev {α : Type u} {r : α → α → Prop} (p : Row r) : Row (Flip r) := ⟨p.at'⟩

theorem Row.rev_rev {α : Type u} {r : α → α → Prop} (p : Row r) : p.rev.rev = p := rfl

structure Same (α : Type u) (β : Type v) where
  to : α → β
  back : β → α
  left : ∀ x, back (to x) = x
  right : ∀ x, to (back x) = x

def All {ι : Type u} (f : ι → Prop) : Prop := ∀ x, f x

theorem All.congr {ι : Type u} {κ : Type v} {f : ι → Prop} {g : κ → Prop} (e : Same ι κ) (h : ∀ x, g (e.to x) = f x) :
    All f = All g :=
  propext ⟨fun a y => e.right y ▸ (h (e.back y)).symm ▸ a (e.back y), fun a x => h x ▸ a (e.to x)⟩

theorem rows : All (fun p : Row (fun a b : Nat => a < b) => p.at' 0 = 0) = All (fun p : Row (fun a b : Nat => b < a) => p.at' 0 = 0) := by
  apply All.congr ⟨Row.rev, Row.rev, fun _ => Row.rev_rev _, fun _ => Row.rev_rev _⟩
  intro x
  rfl

-- The last argument fits only after the right side is unfolded twice.
def Pair (α : Type) := Prod α Nat
def Pairs := Pair Bool

theorem first {f : Type → Type} (_ : f Nat) : True := trivial

example (x : Pairs) : True := by
  apply first (f := _) x

-- `?motive =?= fun x => ?motive x` is true without an assignment.
def change {α : Type} {β : α → Type} (f : ∀ a, β a) (_ : α) : ∀ a, β a := f

theorem eliminator {α : Type} {β : Option α → Type} (f : β none) (g : ∀ a, β (some a)) (a : α) :
    change (Option.rec f g) (some a) = (Option.rec f g : ∀ a, β a) := rfl
