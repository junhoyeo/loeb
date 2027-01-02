import Lean
open Lean Meta

run_meta do
  let nat := mkConst `Nat
  let f ← mkFreshExprMVar (← mkArrow nat nat)
  withLocalDeclD `x nat fun x => do
    let id ← mkLambdaFVars #[x] x
    let ty ← inferType id
    let m ← mkFreshExprMVar ty
    m.mvarId!.assign id
    let a ← instantiateMVars (mkApp m x)
    let b ← instantiateMVars (mkApp id x)
    unless a == x && b == mkApp id x do throwError "head beta mismatch"
    let pending ← mkFreshExprSyntheticOpaqueMVar nat
    let closure ← mkLambdaFVars #[x] pending
    pending.mvarId!.assign x
    unless (← instantiateMVars closure) == id do throwError "delayed assignment mismatch"
    unless ← isDefEq (mkApp f x) x do throwError "pattern failed"
    logInfo m!"pattern assignment: {← instantiateMVars f}"
    let p ← mkFreshExprMVar nat
    let cyc ← isDefEq p (mkApp (mkConst `Nat.succ) p)
    unless !cyc && !(← p.mvarId!.isAssigned) do throwError "occurs check"
    logInfo m!"cycle: {cyc}, assigned: {← p.mvarId!.isAssigned}"
  let n ← whnf (mkApp2 (mkConst `Nat.add) (mkNatLit 18446744073709551615) (mkNatLit 1))
  logInfo m!"sum: {repr n}"
  unless n == mkRawNatLit 18446744073709551616 do throwError "wrong raw natural literal"
  withLocalDeclD `p (mkSort Level.zero) fun p =>
    withLocalDeclD `h p fun h =>
      withLocalDeclD `k p fun k => do
        unless ← isDefEq h k do throwError "proof irrelevance"
  let u ← mkFreshLevelMVar
  let param := Level.param `u
  unless ← isDefEq (mkSort param) (mkSort (mkLevelMax param u)) do throwError "universe equation"
  unless ← processPostponed false do throwError "unsolved universe constraint"
  unless (← instantiateLevelMVars u) == param do throwError "unexpected universe assignment"
  logInfo m!"universe assignment: {← instantiateLevelMVars u}"
  let z := Level.param `z
  let a := Level.param `a
  let arrow := mkForall .anonymous .default (mkSort z) (mkSort a)
  let got ← inferType arrow
  let expected := mkSort (mkLevelMax (mkLevelSucc a) (mkLevelSucc z))
  unless got == expected do throwError "universe order: {repr got}"

run_meta do
  let u := Level.param `u
  let v := Level.param `v
  let one := mkLevelSucc Level.zero
  for propLift in [false, true] do
    let eqLevel ← mkFreshLevelMVar
    let [r, s] ← mkFreshLevelMVars 2 | throwError "two levels expected"
    let raw := if propLift then mkLevelMax s (mkLevelMax r one) else mkLevelSucc (mkLevelMax s r)
    unless ← isLevelDefEq eqLevel raw do throwError "lift universe equation"
    unless ← isLevelDefEq s u do throwError "first assignment"
    unless ← isLevelDefEq r v do throwError "second assignment"
    let expected := if propLift then mkLevelMax (mkLevelMax one u) v
      else mkLevelMax (mkLevelSucc u) (mkLevelSucc v)
    unless (← instantiateMVars (mkConst `Eq [eqLevel])) == mkConst `Eq [expected] do
      throwError "lift equality universe order"

run_meta do
  withLocalDeclD `n (mkConst `Nat) fun n => do
    let zero := mkConst `Nat.zero
    let add := mkConst `Nat.add
    let ready := mkApp2 add n zero
    let blocked := mkApp2 add zero n
    unless (← whnf ready) == n && (← whnf blocked) == blocked do throwError "smart whnf"
    unless (← isDefEq ready n) && !(← isDefEq blocked n) do throwError "smart defeq"

run_meta do
  let nat := mkConst `Nat
  withLetDecl `v nat (mkRawNatLit 1) fun v => do
    let pending ← mkFreshExprSyntheticOpaqueMVar nat
    let closed ← mkLambdaFVars #[v] pending
    unless ← isDefEq (← inferType closed) nat do throwError "delayed let type"
    pending.mvarId!.assign v
    unless (← instantiateMVars closed) == (← mkLambdaFVars #[v] v) do throwError "delayed let value"
  withLocalDeclD `x nat fun x => do
    let p ← mkFreshExprMVar (mkSort Level.zero)
    withLocalDeclD `y p fun y => do
      let m ← mkFreshExprSyntheticOpaqueMVar nat
      let closed ← mkLambdaFVars #[x] m
      unless closed.bindingBody!.getAppArgs == #[mkBVar 0, y] do throwError "forward dependency"
      m.mvarId!.assign x
      unless (← instantiateMVars closed) == (← mkLambdaFVars #[x] x) do throwError "forward assignment"

namespace MetaHintOracle
def inert (x : Nat) := x
unif_hint rhsFirst (x : Nat) where
  ⊢ x ≟ inert x

run_meta do
  withLocalDeclD `x (mkConst `Nat) fun x => do
    unless ← withReducible (isDefEq x (mkApp (mkConst `MetaHintOracle.inert) x)) do
      throwError "variable-headed unification hint"
end MetaHintOracle

run_meta do
  let nat := mkConst `Nat
  let type0 := mkSort (mkLevelSucc Level.zero)
  let alpha ← mkFreshExprMVar type0
  let left ← mkFreshExprMVar alpha
  let right ← mkFreshExprMVar alpha
  alpha.mvarId!.assign nat
  let relation := mkApp3 (mkConst `Eq [mkLevelSucc Level.zero]) nat left right
  let goal ← mkFreshExprMVar (mkSort Level.zero)
  unless ← isDefEq goal relation do throwError "shared assigned type rejected"
  unless (← instantiateMVars goal) == relation do throwError "unexpected assignment"

run_meta do
  let nat := mkConst `Nat
  let one := mkRawNatLit 1
  withLetDecl (nondep := true) `x nat one fun x => do
    unless (← whnf x) == x do throwError "local have unfolded"
  let fin := mkConst `Fin
  let family := mkApp fin (mkBVar 0)
  withLocalDeclD `f (mkForall `n .default nat family) fun f => do
    let e := mkLet `n nat one (mkApp f (mkBVar 0)) true
    unless (← inferType e) == mkLet `n nat one family true do throwError "lost nondep flag"

run_meta do
  let u := Level.param `u
  let v := Level.param `v
  let m ← mkFreshLevelMVar
  unless ← isLevelDefEq (.succ m) (.max (.succ u) (.succ v)) do throwError "universe predecessor"
  unless (← instantiateLevelMVars m) == .max u v do throwError "max predecessor assignment"

run_meta do
  let u := Level.param `u
  let p := Level.param `p
  let one := Level.succ Level.zero
  let e := mkSort (.max one p)
  unless e.instantiateLevelParams [`p] [.succ u] == mkSort (.succ u) do
    throwError "explicit universe was not subsumed"

run_meta do
  let m ← mkFreshLevelMVar
  let u := Level.succ (.param `u)
  let v := Level.max .one m
  let .mvar id := m | throwError "expected a universe metavariable"
  assignLevelMVar id u
  unless (← instantiateLevelMVars v) == .max .one u do throwError "ordinary level instantiation"
  let r := (← getMCtx).levelMVarToParam (fun _ => false) (fun _ => true) (mkSort v)
  unless r.expr == mkSort u do throwError "section level instantiation"

namespace MetaTransparencyOracle
def Carrier := Nat
@[implicit_reducible] def ImplicitCarrier := Nat

run_meta do
  let nat := mkConst `Nat
  let carrier := mkConst `MetaTransparencyOracle.Carrier
  let implicitCarrier := mkConst `MetaTransparencyOracle.ImplicitCarrier
  for (parent, types, ok) in [(true, true, false), (true, false, true), (false, true, true)] do
    withOptions (fun o => (o.setBool `backward.isDefEq.respectTransparency parent).setBool `backward.isDefEq.respectTransparency.types types) do
      for (domain, expected) in [(carrier, ok), (implicitCarrier, true)] do
        withLocalDeclD `x domain fun x => withTransparency .reducible do
          let m ← mkFreshExprMVar nat
          unless (← isDefEq m x) == expected do throwError "assignment transparency"
          unless (← m.mvarId!.isAssigned) == expected do throwError "assignment rollback"
      let source ← mkArrow carrier nat
      let target ← mkArrow nat nat
      withLocalDeclD `f source fun f => withTransparency .reducible do
        let m ← mkFreshExprMVar target
        m.mvarId!.markInstanceTyped
        unless (← isDefEq m f) == ok do throwError "instance telescope transparency"
end MetaTransparencyOracle

run_meta do
  let nat := mkConst `Nat
  withLocalDeclD `n nat fun n => withReducible do
    unless ← isDefEq (mkNatSucc n) (mkNatAdd n (mkNatLit 1)) do throwError "equal Nat offsets"

namespace MetaClassProjectionOracle
axiom A : Type
axiom f : A → A
class Op (B : Type) where
  op : B → B
noncomputable instance inst : Op A := Op.mk f

run_meta do
  let a := mkConst ``A
  withLocalDeclD `x a fun x => do
    let e := mkApp3 (mkConst ``Op.op) a (mkConst ``inst) x
    let v := mkApp (mkConst ``f) x
    unless (← withReducibleAndInstances <| whnfCore e) == e do throwError "class projection in whnfCore"
    unless (← withReducibleAndInstances <| whnf e) == v do throwError "class projection at instances"
    unless (← withReducible <| whnf e) == e do throwError "class projection at reducible"
    unless (← withReducibleAndInstances <| isDefEq e v) do throwError "class projection equality at instances"
    if (← withReducible <| isDefEq e v) then throwError "class projection equality at reducible"
end MetaClassProjectionOracle
