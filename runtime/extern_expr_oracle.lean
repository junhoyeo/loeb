import Lean
open Lean

namespace ExternExprOracle
private def gen (n : Nat) : Expr :=
  let v := mkFVar ⟨`v⟩
  let b := mkBVar (n%5)
  let leaf := mkApp v b
  let shared := mkApp leaf leaf
  match n%5 with
  | 0 => mkLambda `x .instImplicit b shared
  | 1 => mkForall `x .implicit shared (mkApp b leaf)
  | 2 => mkLet `x shared b (mkApp leaf b) (n%2==0)
  | 3 => mkProj `Prod 1 shared
  | _ => mkMData {} shared

def run (n : Nat) : Nat := Id.run do
  let e := gen n
  let v := mkFVar ⟨`v⟩
  let s := #[mkBVar 1, mkNatLit (n+7), v]
  let idx := n%4
  let results := #[e.instantiate1 (mkBVar 2), e.instantiate s, e.instantiateRev s,
    e.liftLooseBVars idx 2,e.lowerLooseBVars 2 idx,e.abstract #[v],e.abstractRange idx #[v],
    e.instantiateRange idx 3 s,e.instantiateRevRange idx 3 s]
  let mut h := 0
  for r in results do h := (h*17 + r.hash.toNat) % 1073741824
  let one := mkLambda `x .implicit e e
  let other := mkLambda `y .default e e
  let l := Level.max (.param `u) (.succ .zero)
  let r := Level.max (.param (if n%2==0 then `u else `v)) (.succ .zero)
  for b in [one.eqv other, one.equal other, (mkSort l).eqv (mkSort r), l == r,
      (mkLet `x e e e true).eqv (mkLet `x e e e false), e.eqv (gen (n+5))] do
    h := (h*17 + (if b then 1 else 0)) % 1073741824
  return h
end ExternExprOracle

def main : IO Unit := do
  let mut x : UInt64 := 19
  for _ in [:128] do
    x := x*6364136223846793005+1442695040888963407
    let n := (x%65536).toNat
    IO.println s!"ExternExprOracle.run {n} {ExternExprOracle.run n}"
