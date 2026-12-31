-- lean: accept

abbrev M1 := StateRefT Nat IO
abbrev M2 := ReaderT Nat $ StateRefT String $ StateRefT Nat IO
abbrev M3 (m : Type → Type) (w : Type) [STWorld w m] := StateRefT Nat m
def g1 : M1 Unit := modify (· + 1)
def g2 : M2 Nat := do let n ← read; modify (· ++ "a"); return n
def g3 (x : Nat) : IO Nat := do
  let (r, s) ← (go x).run 5
  return r + s
where go (x : Nat) : StateRefT Nat IO Nat := do
  match x with
  | 0 => return 1
  | n+1 => set n; go n
