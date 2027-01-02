import Lean
open Lean

/-- Exercise both an unresolved variable and a multi-hop assignment. -/
def vmLevelCase (n : Nat) : Nat := Id.run do
  let a := { name := `a : LMVarId }
  let b := { name := `b : LMVarId }
  let v := Level.mvar a
  let w := Level.mvar b
  let leaf := Level.param `u
  let ctx := assignLevelMVarExp {} a (Level.succ w)
  let ctx := if n == 0 then ctx else assignLevelMVarExp ctx b leaf
  let (after,l) := instantiateLevelMVarsImp ctx (Level.max v v)
  let child := Level.succ (if n == 0 then w else leaf)
  return if l == child && after.lAssignment.find? a == some child then 1 else 0

/-- Instantiation must beta-reduce an assigned head, and write normalized
    assignments back to the returned context. An unrelated open head stays open. -/
def vmExprCase (n : Nat) : Nat := Id.run do
  let f := { name := `f : MVarId }
  let g := { name := `g : MVarId }
  let ty := mkSort .zero
  let ident := mkLambda `x .default ty (mkBVar 0)
  let ctx := assignExp {} f (mkMVar g)
  let ctx := if n == 0 then ctx else assignExp ctx g ident
  let arg := mkConst `True
  let (e, ctx') := instantiateMVarsCore ctx (mkApp (mkMVar f) arg)
  let expected := if n == 0 then mkApp (mkMVar g) arg else arg
  let assignment := if n == 0 then mkMVar g else ident
  return if e == expected && ctx'.eAssignment.find? f == some assignment then 1 else 0

def vmReplaceCase (n : Nat) : Nat := Id.run do
  let atom := mkConst `True
  let inner := mkApp atom atom
  let root := mkApp inner inner
  let x := root.replace fun e =>
    if e == inner && n != 0 then some (mkConst `False)
    else if e == atom then some (mkBVar 0)
    else none
  let child := if n != 0 then mkConst `False else mkApp (mkBVar 0) (mkBVar 0)
  return if x == mkApp child child then 1 else 0

def vmDelayedCase (n : Nat) : Nat := Id.run do
  let m : MVarId := ⟨`m⟩
  let p : MVarId := ⟨`pending⟩
  let x := mkFVar ⟨`x⟩
  let ctx : MetavarContext := {}
  let ctx := { ctx with dAssignment := ctx.dAssignment.insert m ⟨#[x],p⟩ }
  let ctx := if n == 0 then ctx else assignExp ctx p (mkApp x x)
  let arg := mkConst `True
  let original := mkApp (mkMVar m) arg
  let (e, _) := instantiateMVarsCore ctx original
  return if e == (if n == 0 then original else mkApp arg arg) then 1 else 0

def main : IO Unit := do
  for n in [:2] do IO.println s!"vmLevelCase {n} {vmLevelCase n}"
  for n in [:2] do IO.println s!"vmExprCase {n} {vmExprCase n}"
  for n in [:2] do IO.println s!"vmReplaceCase {n} {vmReplaceCase n}"
  for n in [:2] do IO.println s!"vmDelayedCase {n} {vmDelayedCase n}"
