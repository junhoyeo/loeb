import Lean
open Lean

def orderFixtures : Array Expr :=
  let p := mkConst `P
  let q := mkConst `Q
  let u := Level.param `u
  let raw := fun (n : Nat) => mkRawNatLit n
  #[mkBVar 0,mkBVar 1,mkFVar ⟨`x⟩,mkMVar ⟨`x⟩,mkSort .zero,mkSort u,mkSort (.succ u),
    mkSort (.max u (.param `v)),p,q,mkConst `P [u],mkConst `P [.succ u],mkApp p q,
    mkLambda `a .default p q,mkLambda `b .implicit p q,mkForall `a .default p q,
    mkLet `x p q (mkBVar 0),raw 2,raw (2^72),mkStrLit "가",mkProj `P 0 q,mkProj `Q 1 q,
    mkMData (KVMap.empty.insert `foo (.ofNat 1)) q,mkMData (KVMap.empty.insert `foo (.ofNat 2)) q]

def vmOrderCase (n : Nat) : Nat :=
  let a := orderFixtures[n / orderFixtures.size]!
  let b := orderFixtures[n % orderFixtures.size]!
  (if a.lt b then 1 else 0) + (if a.quickLt b then 2 else 0)

def main : IO Unit := do
  for i in [:orderFixtures.size ^ 2] do IO.println s!"vmOrderCase {i} {vmOrderCase i}"
