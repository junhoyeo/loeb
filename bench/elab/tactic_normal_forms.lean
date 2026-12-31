import DumpEnv

open Lean Elab Meta Harness

private def goalJson (g : MVarId) : MetaM Json := g.withContext do
  let mut xs := #[]
  let mut locals := #[]
  for l in ← getLCtx do
    if l.isImplementationDetail then continue
    let t := (← instantiateMVars l.type).abstract xs
    let v := (← l.value?.mapM instantiateMVars).map (·.abstract xs)
    locals := locals.push (t,v)
    xs := xs.push l.toExpr
  let target := (← instantiateMVars (← g.getType)).abstract xs
  let emitGoal : Emit Json := do
    let ls ← locals.mapM fun (t,v) => do
      return Json.arr #[toJson (← expr t), toJson (← v.mapM expr)]
    let t ← expr target
    return Json.mkObj [("locals", toJson ls), ("target",toJson t), ("nodes",toJson (← get).nodes)]
  match emitGoal.run {} with
  | .ok (j,_) => return j
  | .error e => return Json.mkObj [("unchecked",toJson e)]

private def record (out : IO.FS.Stream) (ci : ContextInfo) (i : Info) : IO Unit := do
  let .ofTacticInfo t := i | return
  unless t.stx.getKind == ``Parser.Tactic.simp && t.elaborator == ``Tactic.evalSimp do return
  let before ← ({ ci with mctx := t.mctxBefore } : ContextInfo).runMetaM {} (t.goalsBefore.mapM goalJson)
  let after ← ({ ci with mctx := t.mctxAfter } : ContextInfo).runMetaM {} (t.goalsAfter.mapM goalJson)
  out.putStrLn <| (Json.mkObj [("start",toJson (t.stx.getPos? true |>.map (·.byteIdx))),
    ("end",toJson (t.stx.getTailPos? true |>.map (·.byteIdx))),("before",toJson before),("after",toJson after)]).compress

unsafe def main (args : List String) : IO Unit := do
  let [file, mod] := args | throw <| IO.userError "usage: FILE MODULE"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let input := Parser.mkInputContext (← IO.FS.readFile file) file
  let opts := ({} : Options).setBool `Elab.async true
  let (header, ps, msgs) ← Parser.parseHeader input
  let (env, msgs) ← processHeader header opts msgs input (mainModule := mod.toName)
  let state ← IO.withStdout (← IO.getStderr) <| IO.processCommands input ps (Command.mkState env msgs opts)
  if state.commandState.messages.hasErrors then throw <| IO.userError "Lean rejected source"
  let out ← IO.getStdout
  for tree in state.commandState.infoState.trees do
    tree.visitM' (preNode := fun ci i _ => do record out ci i; return true)
