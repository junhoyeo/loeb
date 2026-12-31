import Lean
open Lean Meta

/-- The boundary takes an existing goal and returns the assigned proof, not a
    tactic success flag. Check the assignment in the goal's local context. -/
def vmRunGrind (goal : MVarId) (stx : Syntax) : MetaM Expr := goal.withContext do
  let (rest, _) ← Elab.runTactic goal stx
  unless rest.isEmpty && (← goal.isAssigned) do throwError "grind did not assign the goal"
  let proof ← instantiateMVars (.mvar goal)
  if proof.hasMVar || proof.hasSorry then throwError "incomplete grind proof"
  checkWithKernel proof
  unless ← isDefEq (← goal.getType) (← inferType proof) do throwError "wrong grind assignment type"
  return proof

/-- Adapter for a native goal closed over its local variables. Introduce exactly
    those variables, run grind, and abstract them again for the native caller. -/
private def withNativeLocals (target : Expr) (hidden : Array Bool) (locals : Nat)
    (k : Array Expr → Expr → MetaM Expr) (xs : Array Expr := #[]) : MetaM Expr := do
  match locals with
  | 0 => k xs target
  | n+1 =>
    let kind : LocalDeclKind := if hidden[xs.size]! then .implDetail else .default
    match target with
    | .forallE name ty body bi =>
      withLocalDecl (kind := kind) name bi ty fun x => withNativeLocals (body.instantiate1 x) hidden n k (xs.push x)
    | .letE name ty value body nondep =>
      withLetDecl (kind := kind) (nondep := nondep) name ty value fun x =>
        withNativeLocals (body.instantiate1 x) hidden n k (xs.push x)
    | _ => throwError "goal has fewer local binders than its native context"

def vmGrindClosed (env : Environment) (target : Expr) (hidden : Array Bool) : IO Expr := do
  let stx ← IO.ofExcept (Parser.runParserCategory env `tactic "grind")
  let ctx : PPContext := { env }
  ctx.runMetaM <| withNativeLocals target hidden hidden.size fun xs ty => do
    let hole ← mkFreshExprMVar ty .syntheticOpaque
    let proof ← vmRunGrind hole.mvarId! stx
    -- Tactics may create auxiliary theorems in their private CoreM state.
    -- Inline just those new declarations; callers do not inherit that state.
    let after ← getEnv
    let proof ← Core.transform proof (pre := fun e => do
      let .const n us := e | return .continue
      if env.contains n then return .done e
      let some ci := after.find? n | throwError "unknown constant in tactic result: {n}"
      let some value := ci.value? (allowOpaque := true) | throwError "tactic generated an axiom: {n}"
      return .visit (value.instantiateLevelParams ci.levelParams us))
    let result ← mkLambdaFVars xs proof (usedLetOnly := false) (generalizeNondepLet := false)
    checkWithKernel result
    unless ← isDefEq target (← inferType result) do throwError "wrong closed grind proof"
    return result

/-- Build the current module's import environment. Source declarations must be
    supplied by the caller before using this boundary later in a file. -/
unsafe def vmGrindImport (mod : Name) : IO Environment := do
  enableInitializersExecution
  importModules #[{module := mod}] {} (loadExts := true)

unsafe def main : IO Unit := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let env ← importModules #[{module := `Mathlib.Basic.Logic.Basic}] {} (loadExts := true)
  let some info := env.find? `xor_comm | throw (IO.userError "missing xor_comm")
  let proof ← vmGrindClosed env info.type #[false,false]
  if proof.hasFVar || proof.hasMVar then throw (IO.userError "open result")
  IO.println "assigned xor_comm goal; kernel checked"
