import DumpEnv

open Lean Meta Elab

/- The packet consumed by Blood contains only tactic-entry data. Expected outputs and
   runtime handler counts go to JSONL, which the native executable never reads. -/
namespace TacticCapture

structure Local where
  id : Name
  user : Name
  type : Expr
  value : Option Expr
  binder : Nat
  hidden : Bool
  nondep : Bool

structure Hole where
  id : Name
  type : Expr
  context : Array Name
  user : Name
  kind : Nat
  depth : Nat
  delayed : Bool

structure Goal where
  tag : Name
  locals : Array Local
  target : Expr
  holes : Array Hole

inductive Tree where
  | missing
  | atom (text : String)
  | ident (name : Name) (raw : String) (scopes : Array Nat) (resolved : List Syntax.Preresolved)
  | node (kind : Name) (args : Array Tree)
deriving Inhabited

partial def syntaxTree : Syntax → Tree
  | .missing => .missing
  | .atom _ s => .atom s
  | .ident _ raw n rs => .ident n raw.toString (extractMacroScopes n).scopes.toArray rs
  | .node _ k cs => .node k (cs.map syntaxTree)

structure Packet where
  tac : Tree
  goals : Array Goal
  ns : Name
  opens : List OpenDecl
  scopes : Array Name
  options : Array (Name × String)
  parent : Name
  localEntries : Array (Name × Nat)
  erasedInstances : Array Name

structure SimpDb where
  rules : Array SimpEntry
  procs : Array (Simp.SimprocOLeanEntry × Nat)
  congr : Array SimpCongrTheorem

private partial def flatten (t : DiscrTree.Trie α) (acc : Array α) : Array α := Id.run do
  let .node vs cs := t
  let mut a := acc ++ vs
  for (_, c) in cs do a := flatten c a
  return a

private def entries (t : DiscrTree α) : Array α := Id.run do
  let mut a := #[]
  for (_, c) in t.root.toList do a := flatten c a
  return a

private def database (s : SimpTheorems) (p : Simp.Simprocs) (c : SimpCongrTheorems) : SimpDb := Id.run do
  let mut rules := #[]
  for t in entries s.pre ++ entries s.post do
    unless s.erased.contains t.origin do rules := rules.push (.thm t)
  for n in s.toUnfold do rules := rules.push (.toUnfold n)
  for (n, thms) in s.toUnfoldThms do rules := rules.push (.toUnfoldThms n thms)
  let procs := (entries p.pre ++ entries p.post).filterMap fun e =>
    if p.erased.contains e.declName then none else some (e.toSimprocOLeanEntry, if e.proc.isRight then 1 else 0)
  return {rules, procs, congr := c.lemmas.toList.toArray.flatMap (·.2.toArray)}

-- Preserve live expression metavariables even in dependent sibling goals. The marker
-- is decoded into a real metavariable before execution and never enters the environment.
private def markHoles (e : Expr) : Expr :=
  e.replace fun t => if t.isMVar then some (mkConst (.str t.mvarId!.name "_tacticReplayMVar")) else none

private partial def collectHoles (e : Expr) (acc : Array Hole) : MetaM (Array Hole) := do
  let mut hs := acc
  for m in ← getMVars e do
    unless hs.any (fun h => h.id == m.name) do
      let d ← m.getDecl
      let t ← instantiateMVars d.type
      hs ← collectHoles t hs
      let xs := d.lctx.getFVarIds
      let k := if d.kind.isNatural then 0 else if d.kind.isSyntheticOpaque then 2 else 1
      hs := hs.push ⟨m.name,markHoles (t.abstract (xs.map mkFVar)), xs.map (·.name),d.userName,k,d.depth,(← getDelayedMVarAssignment? m).isSome⟩
  return hs

private def goal (g : MVarId) : MetaM Goal := g.withContext do
  let mut xs := #[]
  let mut ls := #[]
  let mut hs := #[]
  for l in ← getLCtx do
    let t := (← instantiateMVars l.type).abstract xs
    let v := (← (l.value? true).mapM instantiateMVars).map (·.abstract xs)
    hs ← collectHoles t hs
    if let some val := v then hs ← collectHoles val hs
    let bi := match l.binderInfo with
      | .default => 0 | .implicit => 1 | .strictImplicit => 2 | .instImplicit => 3
    ls := ls.push {id := l.fvarId.name, user := l.userName, type := markHoles t, value := v.map markHoles,
                   binder := bi, hidden := l.isImplementationDetail, nondep := l.isNondep}
    xs := xs.push l.toExpr
  let t := (← instantiateMVars (← g.getType)).abstract xs
  hs ← collectHoles t hs
  return { tag := ← g.getTag, locals := ls, target := markHoles t, holes := hs }

private def goalJson (g : Goal) : Json := Id.run do
  let encode : Harness.Emit Json := do
    let mut ls := #[]
    let mut flags := #[]
    for l in g.locals do
      ls := ls.push (toJson (← Harness.expr l.type, ← l.value.mapM Harness.expr))
      flags := flags.push (toJson (l.binder,l.hidden,l.nondep))
    let ty ← Harness.expr g.target
    return Json.mkObj [("target", toJson ty), ("tag", .arr (Harness.nameParts g.tag)), ("locals",toJson ls), ("flags",toJson flags),
                       ("nodes",toJson (← get).nodes)]
  match encode.run' {} with
  | .ok j => return j
  | .error msg => return Json.mkObj [("unchecked",toJson msg)]

structure Cache where
  envs : Array Environment := #[]
  dbs : Array (SimpTheorems × Simp.Simprocs × SimpCongrTheorems) := #[]
  count : Nat := 0
  runtime : Std.HashMap (Name × Name × String) Nat := {}

private def dispatch? (env : Environment) (t : TacticInfo) : Option String := Id.run do
  let k := t.stx.getKind
  if k == ``Parser.Tactic.rwSeq then
    if (macroAttribute.getEntries env k).any (·.declName == t.elaborator) then return some "rw"
  if !(Tactic.tacticElabAttribute.getEntries env k).any (·.declName == t.elaborator) then return none
  for n in ["simp","rcases","refine","cases","exact","constructor","induction","split"] do
    if k == Name.str `Lean.Parser.Tactic n then return some n
  return none

private unsafe def record (out : IO.FS.Stream) (dir : System.FilePath) (ref : IO.Ref Cache) (ci : ContextInfo) (i : Info) : IO Unit := do
  let .ofTacticInfo t := i | return
  let k := t.stx.getKind
  if let some mid := ci.env.getModuleIdxFor? t.elaborator then
    let owner := ci.env.header.modules[mid]!.module
    unless [`Lean,`Init,`Std].contains owner.getRoot do
      let mode := if (Tactic.tacticElabAttribute.getEntries ci.env k).any (·.declName == t.elaborator) then "tactic"
        else if (macroAttribute.getEntries ci.env k).any (·.declName == t.elaborator) then "macro" else ""
      unless mode.isEmpty do
        let key := (owner,t.elaborator,mode)
        ref.modify fun x => {x with runtime := x.runtime.insert key (x.runtime[key]?.getD 0 + 1)}
  let some tac := dispatch? ci.env t | return
  let mut cache ← ref.get
  let envId := cache.envs.findIdx? (ptrEq · ci.env) |>.getD cache.envs.size
  if envId == cache.envs.size then
    let data ← mkModuleData ci.env
    saveModuleData (dir / s!"env{envId}.bin") ci.env.mainModule data
    cache := {cache with envs := cache.envs.push ci.env}
  let before := {ci with mctx := t.mctxBefore : ContextInfo}
  let gs ← before.runMetaM {} (t.goalsBefore.mapM goal)
  let after ← ({ci with mctx := t.mctxAfter : ContextInfo}).runMetaM {} (t.goalsAfter.mapM goal)
  let (ss,ps,cs) ← before.runMetaM {} do return (← getSimpTheorems, ← Simp.getSimprocs, ← getSimpCongrTheorems)
  let dbId := cache.dbs.findIdx? (fun (a,b,c) => ptrEq ss a && ptrEq ps b && ptrEq cs c) |>.getD cache.dbs.size
  if dbId == cache.dbs.size then
    let _ ← CompactedRegion.save (dir / s!"simp{dbId}.bin") `ReplayDb (database ss ps cs) #[] none
    cache := {cache with dbs := cache.dbs.push (ss,ps,cs)}
  let stack := (simpExtension.ext.getState (asyncMode := .local) ci.env).stateStack
  let scopes := stack.head?.map (·.activeScopes.toList.toArray) |>.getD #[]
  let mut opts := #[]
  for (n,v) in ci.options do opts := opts.push (n,toString v)
  let insts := instanceExtension.getState ci.env
  let mut active := #[]
  for i in entries insts.discrTree do
    if i.attrKind == .local then
      if let some n := i.globalName? then
        unless insts.erased.contains n do active := active.push (n,i.priority)
  let mut erased := #[]
  for n in insts.erased do erased := erased.push n
  let pkt : Packet := ⟨syntaxTree t.stx, gs.toArray, ci.currNamespace, ci.openDecls, scopes, opts, ci.parentDecl?.getD .anonymous,active,erased⟩
  let _ ← CompactedRegion.save (dir / s!"call{cache.count}.bin") `ReplayCall pkt #[] none
  out.putStrLn <| (Json.mkObj [("id", toJson cache.count), ("tactic", toJson tac), ("env", toJson envId),
    ("db",toJson dbId), ("start",toJson (t.stx.getPos? true |>.map (·.byteIdx))),
    ("end",toJson (t.stx.getTailPos? true |>.map (·.byteIdx))), ("before",toJson (gs.map goalJson)),
    ("after",toJson (after.map goalJson))]).compress
  ref.set {cache with count := cache.count+1}

end TacticCapture

unsafe def main (args : List String) : IO Unit := do
  let [file, mod, dest] := args | throw <| IO.userError "usage: FILE MODULE DIRECTORY"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let dir : System.FilePath := dest
  IO.FS.createDirAll dir
  let input := Parser.mkInputContext (← IO.FS.readFile file) file
  let opts := ({} : Options).setBool `Elab.async true
  let (header, ps, msgs) ← Parser.parseHeader input
  let (env, msgs) ← processHeader header opts msgs input (mainModule := mod.toName)
  let state ← IO.withStdout (← IO.getStderr) <| IO.processCommands input ps (Command.mkState env msgs opts)
  if state.commandState.messages.hasErrors then throw <| IO.userError "Lean rejected source"
  let out ← IO.getStdout
  let cache ← IO.mkRef ({} : TacticCapture.Cache)
  for tree in state.commandState.infoState.trees do
    tree.visitM' (preNode := fun ci i _ => do TacticCapture.record out dir cache ci i; return true)
  let totals := (← cache.get).runtime.toList.map fun ((m,n,k),v) => toJson (toString m,toString n,k,v)
  IO.FS.writeFile (dir / "runtime.json") (toJson totals).compress
