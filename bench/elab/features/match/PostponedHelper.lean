-- lean: accept

def firsts (xs : List (Prod Nat Nat)) (o : Option Nat) : List Nat :=
  match o with
  | none => go xs
  | some k => List.cons k (go xs)
where
  go (ys : List (Prod Nat Nat)) : List Nat :=
    List.map (fun | Prod.mk a _ => a) ys
structure Opt where
  size : Nat
  extra : Nat := Nat.zero
def size : Opt → Nat
  | { size, .. } => size
