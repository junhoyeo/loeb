import Lean

open Lean Meta

namespace Loeb.Runtime

private def withLocals {α : Type} (target : Expr) (hidden : Array Bool)
    (k : Array Expr → Expr → MetaM α) (xs : Array Expr := #[]) : Nat → MetaM α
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

namespace Loeb.Runtime

/-- Scope at the source position, passed independently from the command's environment. -/
structure DispatchScope where
  currNamespace : Name
  quotation : Name
  opens : List OpenDecl
  activeScopes : Array Name
  opts : Array (Name × String)
  universes : List Name
  nextScope : Nat

private def optionsOf (scope : DispatchScope) : IO Options := do
  let decls ← getOptionDecls
  let mut opts : Options := {}
  for (n,raw) in scope.opts do
    let some d := decls.find? n | throw <| IO.Error.unsupportedOperation 0 s!"unregistered option {n}"
    match d.defValue with
    | .ofBool _ =>
      unless raw == "true" || raw == "false" do throw <| IO.userError s!"invalid Bool option {n}"
      opts := opts.setBool n (raw == "true")
    | .ofNat _ =>
      let some v := raw.toNat? | throw <| IO.userError s!"invalid Nat option {n}"
      opts := opts.set n v
    | _ => throw <| IO.Error.unsupportedOperation 0 s!"unsupported option type for {n}"
  return opts

private def scopedMeta (env : Environment) (scope : DispatchScope) (act : MetaM α) : IO α := do
  let ctx : PPContext := {env, currNamespace := scope.currNamespace, openDecls := scope.opens, opts := ← optionsOf scope}
  ctx.runMetaM do
    for ns in scope.activeScopes do activateScoped ns
    withTheReader Core.Context (fun c => { c with quotContext := scope.quotation, currMacroScope := scope.nextScope }) do
      modifyThe Core.State fun st => { st with nextMacroScope := scope.nextScope+1 }
      act

/-- Both term and tactic calls use the active attribute table. New local
    auxiliaries are inlined before returning a value to the original environment. -/
unsafe def runRegistered (env : Environment) (target : Expr) (hidden : Array Bool)
    (scope : DispatchScope) (stx : Syntax) (isTerm : Bool) (hasExpected : Bool) : IO (Expr × Expr) := do
  let r ← scopedMeta env scope do
    if isTerm then
      unless !(Elab.Term.termElabAttribute.getEntries (← getEnv) stx.getKind).isEmpty do
        return none
    else
      unless !(Elab.Tactic.tacticElabAttribute.getEntries (← getEnv) stx.getKind).isEmpty do
        return none
    let (out, ext) ← withoutModifyingEnv' <| withLocals target hidden (fun xs body => do
      let val ← if isTerm then
        Elab.Term.TermElabM.run' (Elab.Term.elabTermAndSynthesize stx (if hasExpected then some body else none))
          {} {levelNames := scope.universes}
      else do
        let hole ← mkFreshExprMVar body .syntheticOpaque
        let (rest, _) ← Elab.runTactic hole.mvarId! stx {} {levelNames := scope.universes}
        if !rest.isEmpty || !(← hole.mvarId!.isAssigned) then return none
        instantiateMVars hole
      let val ← instantiateMVars val
      let ty ← instantiateMVars (← inferType val)
      if hasExpected then unless ← isDefEq ty body do throwError "compiled result has wrong type"
      let val ← mkLambdaFVars xs val (usedLetOnly := false) (generalizeNondepLet := false)
      let ty ← mkForallFVars xs ty (usedLetOnly := false) (generalizeNondepLet := false)
      if val.hasMVar || ty.hasMVar || val.hasFVar || ty.hasFVar || val.hasSorry || ty.hasSorry then
        throwError "incomplete compiled result"
      return some (val,ty)) #[] hidden.size
    let some (val,ty) := out | return none
    return some (← unfoldDeclsFrom ext val, ← unfoldDeclsFrom ext ty)
  let some answer := r | throw <| IO.Error.unsupportedOperation 0 s!"unhandled syntax or residual goals: {stx.getKind}"
  return answer

unsafe def runRegisteredMacro (env : Environment) (scope : DispatchScope) (decl : Name) (stx : Syntax) :
    IO (Option Syntax × Nat) := scopedMeta env scope do
  let some entry := (Elab.macroAttribute.getEntries (← getEnv) stx.getKind).find? (·.declName == decl)
    | throwError "macro {decl} is not registered for {stx.getKind}"
  let action : Elab.Term.TermElabM (Option Syntax × Nat) := do
    let out ← withRef stx <| Elab.liftMacroM do
      try return some (← entry.value stx)
      catch
        | .unsupportedSyntax => return none
        | ex => throw ex
    return (out, ← Elab.MonadMacroAdapter.getNextMacroScope)
  action.run' {} {levelNames := scope.universes}

end Loeb.Runtime

namespace Loeb.Runtime
unsafe def importBatch (imports : Array Import) (isModule : Bool) : IO Environment := do
  enableInitializersExecution
  importModules imports {} (level := if isModule then .exported else .private) (loadExts := true)
end Loeb.Runtime
