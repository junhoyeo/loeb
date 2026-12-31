/-!
Declarations of every kind for budgets.blood: `budgets.ndjson.gz` is their export with everything
that they need. The recursors are used directly, so that the closure stays small. To make it again:

    lean -o Budgets.olean Budgets.lean
    LEAN_PATH=. lean4export Budgets -- $(grep -oE '^(noncomputable def|def|theorem|inductive|structure) [A-Za-z_]+' \
        Budgets.lean | awk '{print "Budgets." $NF}') | gzip -9n > budgets.ndjson.gz
-/

namespace Budgets

mutual
inductive Even : Nat → Prop
  | zero : Even Nat.zero
  | succ (n : Nat) : Odd n → Even (Nat.succ n)
inductive Odd : Nat → Prop
  | succ (n : Nat) : Even n → Odd (Nat.succ n)
end

mutual
inductive Tree (α : Type u) : Type u
  | node : α → Forest α → Tree α
inductive Forest (α : Type u) : Type u
  | nil : Forest α
  | cons : Tree α → Forest α → Forest α
end

/-! The type of the second parameter depends on the first one, in both types. -/
mutual
inductive First (α : Type u) (a : α) : Type u
  | mk : α → First α a
  | next : Second α a → First α a
inductive Second (α : Type u) (a : α) : Type u
  | mk : First α a → Second α a
end

inductive Rose (α : Type u) : Type u
  | node : α → List (Rose α) → Rose α

inductive Vect (α : Type u) : Nat → Type u
  | nil : Vect α Nat.zero
  | cons (n : Nat) (a : α) (v : Vect α n) : Vect α (Nat.succ n)

structure Pair (α : Type u) (β : Type v) : Type (max u v) where
  fst : α
  snd : β

noncomputable def size (t : Tree Nat) : Nat :=
  Tree.rec (motive_1 := fun _ => Nat) (motive_2 := fun _ => Nat)
    (fun _ _ ih => Nat.succ ih) Nat.zero (fun _ _ a b => Nat.add a b) t

theorem size_node : size (.node 7 (.cons (.node 8 .nil) .nil)) = 2 := rfl

noncomputable def roseSize (t : Rose Nat) : Nat :=
  Rose.rec (motive_1 := fun _ => Nat) (motive_2 := fun _ => Nat)
    (fun _ _ ih => Nat.succ ih) Nat.zero (fun _ _ a b => Nat.add a b) t

theorem roseSize_node : roseSize (.node 7 (.cons (.node 8 .nil) .nil)) = 2 := rfl

noncomputable def length (n : Nat) (v : Vect Nat n) : Nat :=
  Vect.rec (motive := fun _ _ => Nat) Nat.zero (fun _ _ _ ih => Nat.succ ih) v

theorem length_cons : length _ (.cons _ 7 (.cons _ 8 .nil)) = 2 := rfl

def swap (α : Type u) (β : Type v) (p : Pair α β) : Pair β α := ⟨p.snd, p.fst⟩

theorem swap_swap (p : Pair α β) : swap β α (swap α β p) = p := rfl

theorem literals : Nat.add 200 (Nat.mul 30 4) = 320 := rfl

theorem string : "aé" = String.ofList ['a', 'é'] := rfl

def Parity (a b : Nat) : Prop := Nat.beq a b = Nat.beq b a

def half : Quot Parity → Nat := Quot.lift (fun _ => 3) (fun _ _ _ => rfl)

theorem half_mk (n : Nat) : half (Quot.mk _ n) = 3 := rfl

theorem quotient (a b : Nat) (h : Parity a b) : Quot.mk Parity a = Quot.mk Parity b := Quot.sound h

theorem extensional (p q : Prop) (h : p ↔ q) : p = q := propext h

theorem letProof (n : Nat) : let m := Nat.succ n; m = Nat.succ n :=
  let m := Nat.succ n
  (Eq.refl m : m = Nat.succ n)

end Budgets
