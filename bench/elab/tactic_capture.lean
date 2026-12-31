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
  auxName : Name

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
  universeHoles : Array (Name × Nat)
  depth : Nat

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
  let e := e.replaceLevel fun l => match l with
    | .mvar m => some (.param (m.name.str "_tacticReplayLevel"))
    | _ => none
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
                   binder := bi, hidden := l.isImplementationDetail, nondep := l.isNondep,
                   auxName := ((← getLCtx).auxDeclToFullName.get? l.fvarId).getD .anonymous}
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

inductive Selection where
  | legacy
  | grindImports
  | census
  | events (ids : Std.HashSet Nat)

private def handler? (ci : ContextInfo) (t : TacticInfo) : Option (String × Name) := Id.run do
  let k := t.stx.getKind
  -- Sequence containers describe an entire tactic block, not a tactic within it.
  if [`null,`Lean.Parser.Tactic.tacticSeq,`Lean.Parser.Tactic.tacticSeq1Indented,
      `Lean.Parser.Tactic.tacticSeqBracketed,`Lean.Parser.Tactic.seq1].contains k then return none
  let mode := if (Tactic.tacticElabAttribute.getEntries ci.env k).any (·.declName == t.elaborator) then "tactic"
    else if (macroAttribute.getEntries ci.env k).any (·.declName == t.elaborator) then "macro" else ""
  if mode.isEmpty then return none
  let owner := (ci.env.getModuleIdxFor? t.elaborator).map (ci.env.header.modules[·]!.module)
  return some (mode,owner.getD ci.env.mainModule)

private def rejectionKind (msg : String) : String := Id.run do
  if msg.contains "Did not find an occurrence of the pattern" then return "rewrite-no-match"
  if msg.contains "simp` made no progress" then return "simp-unchanged"
  if msg.contains "Expected the goal to be a binary relation" then return "reflexivity-not-binary"
  if msg.contains "No `[refl]` lemma registered for relation" then return "reflexivity-no-lemma"
  if msg.contains "is not a reflexive relation" || msg.contains "is not a binary relation" ||
     msg.contains "Not a reflexive relation" || msg.contains "is not definitionally equal" ||
     msg.contains "failed to apply reflexivity" then return "reflexivity"
  if msg.contains "assumption` failed" then return "assumption"
  if msg.startsWith "Tactic `apply` failed: could not unify the" then return "apply-no-unifier"
  if msg.startsWith "failed to synthesize" then return "instance"
  if msg.startsWith "Type mismatch" then return "type-mismatch"
  if msg.startsWith "The main goal is" && msg.contains "but was expected to be" then return "guard-target"
  if msg.startsWith "unsolved goals" then return "unsolved-goals"
  if msg.contains "motive is not type correct" then return "motive"
  if msg.startsWith "omega could not prove the goal" then return "omega"
  return "other"

-- TacticInfo is also emitted by tryFinally on a failed tactic (e.g. inside first).
-- For unchanged goals, rerun the exact syntax in the entry context without recovery
-- to distinguish a genuine no-op from a failed branch. Only recognized domain
-- rejections are classified; missing replay context is not evidence of rejection.
private def checkedRejection (ci : ContextInfo) (t : TacticInfo) : IO (Option (String × String)) := do
  unless t.goalsBefore == t.goalsAfter do return none
  let g :: _ := t.goalsBefore | return none
  ci.runMetaM {} do
    try
      let act := Tactic.withoutRecover do
        Tactic.setGoals t.goalsBefore
        Tactic.evalTactic t.stx
      let _ ← (Tactic.run g act).run {} {}
      return none
    catch err =>
      let msg ← err.toMessageData.toString
      return some (rejectionKind msg, msg)

private unsafe def record (selection : Selection) (out : IO.FS.Stream) (dir : System.FilePath) (ref : IO.Ref Cache) (ci : ContextInfo) (i : Info) : IO Unit := do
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
  let mut cache ← ref.get
  let id := cache.count
  let mut tac := ""
  match selection with
  | .grindImports =>
    unless k == ``Parser.Tactic.grind && t.elaborator == ``Tactic.evalGrind do return
    tac := "grind"
  | .legacy =>
    let some n := dispatch? ci.env t | return
    tac := n
  | _ =>
    let some (kind, owner) := handler? ci t | return
    ref.modify fun x => {x with count := x.count+1}
    if let .census := selection then
      out.putStrLn <| (Json.mkObj [("id",toJson id),("tactic",toJson k),("handler",toJson t.elaborator),
        ("kind",toJson kind),("owner",toJson owner),("start",toJson (t.stx.getPos? true |>.map (·.byteIdx))),
        ("end",toJson (t.stx.getTailPos? true |>.map (·.byteIdx)))]).compress
      return
    if let .events ids := selection then unless ids.contains id do return
    tac := k.toString
  if let .grindImports := selection then
    let before := {ci with mctx := t.mctxBefore : ContextInfo}
    let gs ← before.runMetaM {} (t.goalsBefore.mapM goal)
    let stack := (simpExtension.ext.getState (asyncMode := .local) ci.env).stateStack
    let scopes := stack.head?.map (·.activeScopes.toList.toArray) |>.getD #[]
    let mut opts := #[]
    for (n,v) in ci.options do opts := opts.push (n,toString v)
    let pkt : Packet := ⟨syntaxTree t.stx, gs.toArray, ci.currNamespace, ci.openDecls, scopes, opts, ci.parentDecl?.getD .anonymous,#[],#[],#[],0⟩
    let _ ← CompactedRegion.save (dir / s!"call{id}.bin") `ReplayCall pkt #[] none
    let mut localConsts := #[]
    for g in gs do
      let exprs := #[g.target] ++ g.locals.flatMap (fun l => #[l.type] ++ l.value.toArray) ++ g.holes.map (·.type)
      for e in exprs do
        for n in e.getUsedConstants do
          if !(n matches .str _ "_tacticReplayMVar") && ci.env.getModuleIdxFor? n == none && !localConsts.contains n then
            localConsts := localConsts.push n
    out.putStrLn <| (Json.mkObj [("id",toJson id),("start",toJson (t.stx.getPos? true |>.map (·.byteIdx))),
      ("end",toJson (t.stx.getTailPos? true |>.map (·.byteIdx))),("goals",toJson gs.length),
      ("local_constants",toJson localConsts),("parent",toJson ci.parentDecl?)]).compress
    ref.set {cache with count := id+1}
    return
  let envId := cache.envs.findIdx? (ptrEq · ci.env) |>.getD cache.envs.size
  if envId == cache.envs.size then
    let data ← mkModuleData ci.env
    saveModuleData (dir / s!"env{envId}.bin") ci.env.mainModule data
    cache := {cache with envs := cache.envs.push ci.env}
  let before := {ci with mctx := t.mctxBefore : ContextInfo}
  let rejected ← checkedRejection before t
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
  let (univs,depth) ← before.runMetaM {} do
    let mut found : Std.HashSet LMVarId := {}
    for g in t.goalsBefore do
      let d ← g.getDecl
      for l in d.lctx do
        for e in #[l.type] ++ (l.value? true).toArray do
          for m in (collectLevelMVars {} (← instantiateMVars e)).result do found := found.insert m
      for m in (collectLevelMVars {} (← instantiateMVars d.type)).result do found := found.insert m
    let ctx ← getMCtx
    -- The closure of expression-hole types may introduce other level holes.
    for g in gs do
      for h in g.holes do
        let d ← (⟨h.id⟩ : MVarId).getDecl
        for m in (collectLevelMVars {} (← instantiateMVars d.type)).result do found := found.insert m
    return (found.toArray.map (fun m => (m.name.str "_tacticReplayLevel",ctx.getLevelDepth m)),ctx.depth)
  let pkt : Packet := ⟨syntaxTree t.stx, gs.toArray, ci.currNamespace, ci.openDecls, scopes, opts, ci.parentDecl?.getD .anonymous,active,erased,univs,depth⟩
  let _ ← CompactedRegion.save (dir / s!"call{cache.count}.bin") `ReplayCall pkt #[] none
  out.putStrLn <| (Json.mkObj [("id", toJson cache.count), ("tactic", toJson tac), ("env", toJson envId),
    ("db",toJson dbId), ("start",toJson (t.stx.getPos? true |>.map (·.byteIdx))),
    ("end",toJson (t.stx.getTailPos? true |>.map (·.byteIdx))), ("before",toJson (gs.map goalJson)),
    ("after",toJson (after.map goalJson)), ("rejected",toJson (rejected.map (·.1))), ("message",toJson (rejected.map (·.2)))]).compress
  ref.set {cache with count := cache.count+1}

end TacticCapture

unsafe def main (args : List String) : IO Unit := do
  let file :: mod :: dest :: rest := args | throw <| IO.userError "usage: FILE MODULE DIRECTORY [census|ID_FILE]"
  let selection ← match rest with
    | [] => pure TacticCapture.Selection.legacy
    | ["grind-imports"] => pure .grindImports
    | ["census"] => pure .census
    | [ids] => do
      let ns ← ((← IO.FS.readFile ids).splitOn "\n").filter (!·.isEmpty) |>.mapM fun line =>
        match line.toNat? with | some n => pure n | none => throw <| IO.userError "invalid event index"
      pure (.events (Std.HashSet.ofList ns))
    | _ => throw <| IO.userError "invalid selection"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let dir : System.FilePath := dest
  IO.FS.createDirAll dir
  let input := Parser.mkInputContext (← IO.FS.readFile file) file
  let mut opts := ({} : Options).setBool `Elab.async true
  if (← IO.getEnv "LOEB_CAPTURE_MATHLIB_OPTIONS") == some "1" then
    opts := (opts.setBool `autoImplicit false).set `maxSynthPendingDepth (3 : Nat)
  let (header, ps, msgs) ← Parser.parseHeader input
  let (env, msgs) ← processHeader header opts msgs input (mainModule := mod.toName)
  if let .grindImports := selection then
    let tree ← mkModuleData env
    IO.FS.writeFile (dir / "imports.json") <| (toJson tree.imports).compress
  let state ← IO.withStdout (← IO.getStderr) <| IO.processCommands input ps (Command.mkState env msgs opts)
  if state.commandState.messages.hasErrors then
    for msg in state.commandState.messages.toList do
      if msg.severity == .error then IO.eprintln (← msg.toString)
    throw <| IO.userError "Lean rejected source"
  let out ← IO.getStdout
  let cache ← IO.mkRef ({} : TacticCapture.Cache)
  for tree in state.commandState.infoState.trees do
    tree.visitM' (preNode := fun ci i _ => do TacticCapture.record selection out dir cache ci i; return true)
  let totals := (← cache.get).runtime.toList.map fun ((m,n,k),v) => toJson (toString m,toString n,k,v)
  IO.FS.writeFile (dir / "runtime.json") (toJson totals).compress
