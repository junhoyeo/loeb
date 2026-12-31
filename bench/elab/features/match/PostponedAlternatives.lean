-- lean: accept

def w1 (l : List Nat) : Nat := go l
where go (l : List Nat) : Nat := List.foldl (fun | 0, t => t | k+1, t => k + t) 0 l
def u2 (st : Option Nat × List Nat) : Option Nat :=
  if let some c := st.1 then some (c+1) else takeBest st.2
where
  takeBest (l : List Nat) : Option Nat :=
    l.foldl (init := none) fun
      | none, t => some t
      | some s, t => if s < t then some t else some s
