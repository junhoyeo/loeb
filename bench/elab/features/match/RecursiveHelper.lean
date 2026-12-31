-- lean: accept

inductive Tree where
  | leaf (n : Nat)
  | node (xs : Array Tree)
deriving Inhabited
partial def Tree.first? : Tree → Option Nat
  | .leaf n => some n
  | .node xs =>
    let rec loop (i : Nat) : Option Nat :=
      match decide (LT.lt i xs.size) with
      | true => match first? (xs[i]!) with
         | some info => some info
         | none      => loop (i + 1)
      | false => none
    loop 0
variable (k : Nat)
partial def Tree.sum (t : Tree) (b : Nat := 2) : Nat :=
  match t with
  | .leaf n => n + k
  | .node xs => go xs.size
where
  go (i : Nat) : Nat := if i = 0 then b else Tree.sum (default) b + go (i - 1) + help i
  help (j : Nat) : Nat := j + b
def ev (n : Nat) : Bool := match n with
  | 0 => true
  | n+1 => od n
where
  od (m : Nat) : Bool := match m with
    | 0 => false
    | m+1 => ev m
partial def self (n : Nat) : Nat := go n
where go (k : Nat) : Nat := go (k+1)
