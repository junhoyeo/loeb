import Lean

/-! Isolate real uses of `conv`: re-elaborate the declaration around each one, and save the goal
in front of it. See conv_corpus.py. -/
open Lean Elab Meta

namespace ConvGoals

structure Use where
  offset : Nat
  column : Nat
  text : String
  intro : Array String
  levels : List Name
  stmt : Name
  scope : String
  deriving ToJson

def isConv (s : Syntax) : Bool :=
  s.isOfKind ``Parser.Tactic.Conv.conv || s.isOfKind `Mathlib.Tactic.Conv.convLHS || s.isOfKind `Mathlib.Tactic.Conv.convRHS

/-- Commands that change the scope of what follows and are not in the environment of the module. -/
def isScope (stx : Syntax) (text : String) : Bool :=
  let k := stx.getKind
  k == ``Parser.Command.namespace || k == ``Parser.Command.section || k == ``Parser.Command.end ||
  k == ``Parser.Command.open || k == ``Parser.Command.set_option ||
  (k == ``Parser.Command.attribute && ((text.splitOn "[local ").length > 1 || (text.splitOn "[-").length > 1 || (text.splitOn "[scoped ").length > 1)) ||
  text.startsWith "local "

def onlyElaborate (k : SyntaxNodeKind) : Bool :=
  k == ``Parser.Command.variable || k == ``Parser.Command.universe || k == ``Parser.Command.include || k == ``Parser.Command.omit

partial def renameDecls (stx : Syntax) : Syntax :=
  match stx with
  | .node i k args =>
    if k == ``Parser.Command.declId then
      let id := args[0]!
      let n := id.getId
      let fresh := match n with
        | .str p s => Name.str p (s ++ "__conv")
        | n => n
      .node i k (args.set! 0 (mkIdentFrom id fresh))
    else if k == ``Parser.Command.instance && args[3]!.getNumArgs == 0 then
      .node i k ((args.set! 3 (mkNullNode #[mkNode ``Parser.Command.declId #[mkIdent `inst__conv, mkNullNode]])).map renameDecls)
    else if k == ``Parser.Command.declModifiers then .node i k (args.set! 1 mkNullNode)
    else .node i k (args.map renameDecls)
  | s => s

partial def prefixes (src : String) (stx : Syntax) : String :=
  if stx.isOfKind ``Parser.Command.in then
    let one := stx[0]
    let text := (one.getSubstring? false false).map (·.toString) |>.getD ""
    (if one.isOfKind ``Parser.Command.open || one.isOfKind ``Parser.Command.set_option then text ++ " in\n" else "") ++ prefixes src stx[2]
  else ""

/-- Auxiliary declarations of the renamed declaration are not in the module: use their values. -/
partial def inlineAux (base env : Environment) (e : Expr) : Expr :=
  let new := e.replace fun
    | .const c ls => if base.contains c then none else do
      let info ← env.find? c
      let v ← info.value? (allowOpaque := true)
      return v.instantiateLevelParams info.levelParams ls
    | _ => none
  if new == e then e else inlineAux base env new

/-- The first goal of each wanted tactic, closed over its context. -/
def closeGoal (base : Environment) (ci : ContextInfo) (ti : TacticInfo) : IO (Option (Expr × Array String)) := do
  let some g := ti.goalsBefore.head? | return none
  let ci := { ci with mctx := ti.mctxBefore }
  ci.runMetaM {} <| g.withContext do
    let mut xs := #[]
    let mut names := #[]
    for d in ← getLCtx do
      if d.isImplementationDetail then continue
      xs := xs.push d.toExpr
      let n := d.userName
      let shadowed := (← getLCtx).findFromUserName? n |>.any (·.fvarId != d.fvarId)
      names := names.push (if n.hasMacroScopes || shadowed then "_" else s!"{n}")
    let e ← instantiateMVars (← mkForallFVars xs (← instantiateMVars (← g.getType)) (usedLetOnly := false))
    let e := inlineAux base ci.env e
    if e.hasMVar || e.hasFVar || e.hasLevelMVar || e.hasSorry then return none
    return some (e, names)

def run (path : String) (mod : Name) (offsets : List Nat) (opts : Options) : IO (Array Use × List Declaration × Array (Nat × String)) := do
  let src ← IO.FS.readFile path
  let ictx := Parser.mkInputContext src path
  let (_, st, _) ← Parser.parseHeader ictx
  let env ← importModules #[{ module := mod, importAll := true }] opts (loadExts := true)
  let mut st := st
  let base := env
  let env := env.setMainModule mod
  let ref ← IO.mkRef { Command.mkState env {} (opts.setBool `Elab.async false) with infoState.enabled := true }
  let mut scope := ""
  let mut uses := #[]
  let mut decls := []
  let mut lost := #[]
  let mut left := offsets
  let cctx : Command.Context := { fileName := path, fileMap := ictx.fileMap, snap? := none, cancelTk? := none }
  let elab' (stx : Syntax) : IO (Option String) := do
    match ← ((Command.elabCommandTopLevel stx) cctx ref).toBaseIO with
    | .ok _ => return none
    | .error e => return some (← e.toMessageData.toString)
  while !left.isEmpty do
    let s ← ref.get
    let sc := s.scopes.head!
    let (stx, st', _) := Parser.parseCommand ictx { env := s.env, options := sc.opts, currNamespace := sc.currNamespace, openDecls := sc.openDecls } st {}
    st := st'
    if Parser.isTerminalCommand stx then break
    let some r := stx.getRange? | continue
    let text := (stx.getSubstring? false false).map (·.toString) |>.getD ""
    let here := left.filter fun o => r.start.byteIdx ≤ o && o < r.stop.byteIdx
    if here.isEmpty then
      if isScope stx text then
        let _ ← elab' stx
        scope := scope ++ text ++ "\n"
      else if onlyElaborate stx.getKind then let _ ← elab' stx
      continue
    left := left.filter (!here.contains ·)
    let before ← ref.get
    let err ← elab' (renameDecls stx)
    let after ← ref.get
    ref.set before
    let mut err := err.getD ""
    for m in after.messages.toList do
      if m.severity == .error && err.isEmpty then err := (← m.data.toString).take 200 |>.toString
    for o in here do
      let mut found : Option (ContextInfo × TacticInfo) := none
      for t in after.infoState.substituteLazy.get.trees do
        if found.isNone then
          found := t.foldInfo (init := none) fun ci i acc => match acc, i with
            | none, .ofTacticInfo ti => if isConv ti.stx && ti.stx.getPos?.map (·.byteIdx) == some o then some (ci, ti) else none
            | acc, _ => acc
      let some (ci, ti) := found | lost := lost.push (o, "no tactic: " ++ err); continue
      let goal ← try closeGoal base ci ti catch e => lost := lost.push (o, toString e); continue
      let some (e, names) := goal | lost := lost.push (o, "open goal"); continue
      let name := (`ConvGoals ++ mod).str s!"at{o}"
      let levels := (collectLevelParams {} e).params.toList
      let sort ← try ci.runMetaM {} (do inferType e) catch e => lost := lost.push (o, toString e); continue
      decls := .defnDecl { name, levelParams := levels, type := sort, value := e, hints := .abbrev, safety := .safe } :: decls
      let pos := ictx.fileMap.toPosition ⟨o⟩
      let some text := (ti.stx.getSubstring? false false).map (·.toString) | continue
      uses := uses.push { offset := o, column := pos.column, text, intro := names, levels, stmt := name, scope := scope ++ prefixes src stx }
  for o in left do lost := lost.push (o, "outside of a command")
  return (uses, decls, lost)

end ConvGoals

open ConvGoals in
/-- ConvGoals.lean OUT_DIR FILE MODULE GOAL_MODULE OFFSET... -/
unsafe def main (args : List String) : IO UInt32 := do
  let out :: path :: mod :: goals :: offsets := args | return 2
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let mod := mod.toName
  let opts : Options := if mod.getRoot == `Mathlib then ({} : Options).setBool `autoImplicit false |>.set `maxSynthPendingDepth 3 else {}
  let (uses, decls, lost) ← run path mod (offsets.map (·.toNat!)) opts
  let env ← importModules #[{ module := mod }] {}
  let mut env := env.setMainModule goals.toName
  let u := Level.param `u
  let any := Declaration.axiomDecl { name := `ConvGoals.any, levelParams := [`u], type := .forallE `p (.sort u) (.bvar 0) .default, isUnsafe := false }
  for d in any :: decls.reverse do
    match env.addDeclCore 0 0 d none with
    | .ok e => env := e
    | .error _ => IO.eprintln "goal rejected by the kernel"
  let file : System.FilePath := out / (goals ++ ".olean")
  writeModule env file (writeIR := false)
  IO.println (Json.mkObj [("uses", toJson uses), ("lost", toJson (lost.map fun (o, s) => Json.arr #[toJson o, .str s]))]).compress
  return 0
