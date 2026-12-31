import Lean

open Lean Meta

namespace Loeb.Runtime

private def withLocals (target : Expr) (hidden : Array Bool)
    (k : Array Expr → Expr → MetaM Expr) (xs : Array Expr := #[]) : Nat → MetaM Expr
  | 0 => k xs target
  | n+1 => do
    let kind : LocalDeclKind := if hidden[xs.size]! then .implDetail else .default
    match target with
    | .forallE name ty body bi =>
      withLocalDecl name bi ty (kind := kind) fun x =>
        withLocals (body.instantiate1 x) hidden k (xs.push x) n
    | .letE name ty value body nondep =>
      withLetDecl name ty value (nondep := nondep) (kind := kind) fun x =>
        withLocals (body.instantiate1 x) hidden k (xs.push x) n
    | _ => throwError "closed native target lacks a binder for an exported local"

/-- Run the registered elaborator for this exact syntax in the supplied environment.
    The caller provided a closed target; only the proof escapes this MetaM state. -/
def runClosed (env : Environment) (target : Expr) (hidden : Array Bool)
    (currNamespace : Name) (stx : Syntax) : IO Expr := do
  unless stx.getKind == ``Parser.Tactic.omega || stx.getKind == ``Parser.Tactic.grind do
    throw <| IO.userError "unsupported compiled tactic"
  let ctx : PPContext := { env, currNamespace }
  ctx.runMetaM do
    let (proof, extended) ← withoutModifyingEnv' <| withLocals target hidden (fun xs ty => do
      let goal ← mkFreshExprMVar ty .syntheticOpaque
      let (remaining, _) ← Elab.runTactic goal.mvarId! stx
      unless remaining.isEmpty && (← goal.mvarId!.isAssigned) do throwError "tactic left goals"
      let proof ← instantiateMVars goal
      let closed ← mkLambdaFVars xs proof (usedLetOnly := false) (generalizeNondepLet := false)
      if closed.hasMVar || closed.hasFVar || closed.hasSorry then throwError "incomplete tactic proof"
      unless ← isDefEq target (← inferType closed) do throwError "incorrect tactic result type"
      return closed) #[] hidden.size
    unfoldDeclsFrom extended proof

/-- For the test driver: no declarations from the module being checked are imported. -/
unsafe def importForProbe : IO Environment := do
  enableInitializersExecution
  importModules #[{module := `Init}] {} (loadExts := true)

end Loeb.Runtime
