import Lean
import TacticAdapter
open Lean Elab

namespace Loeb.FileRuntime

/-- Private, persistent command state for just one source file. The entire source
    supplies a FileMap; begin parses only its import header. -/
structure Session where
  input : Parser.InputContext
  cmd : Command.State

/-- `files` has the parts of the modules that the caller has already found: `.olean` and the
    parts beside it, then the IR parts. Lean searches for a module that is not in it. -/
unsafe def beginFile (src path : String) (moduleName : Name)
    (files : Array (Name × Array (Array System.FilePath))) : IO Session := do
  enableInitializersExecution
  let input := Parser.mkInputContext src path
  Loeb.Runtime.sourceMap.set input.fileMap
  let (header, _, messages) ← Parser.parseHeader input
  -- Lean's frontend elaborates asynchronously, and the names of auxiliary theorems show it.
  let opts := Elab.async.set {} true
  let arts := files.foldl (init := {}) fun (m : NameMap ImportArtifacts) (n, parts) => m.insert n ⟨parts⟩
  let (env, messages) ← processHeaderCore (HeaderSyntax.startPos header) (HeaderSyntax.imports header)
    (HeaderSyntax.isModule header) opts
    messages input (mainModule := moduleName) (arts := arts) (headerStx? := header)
  for msg in messages.toList do
    if msg.severity matches .error then
      throw (IO.userError s!"compiled import header rejected: {← msg.data.toString}")
  return ⟨input, Command.mkState env messages opts⟩

def environment (s : Session) : Environment := s.cmd.env

/-- Write the module files of the session, as `lean -o PATH` does at the end of a file. -/
def save (s : Session) (path : String) : IO Unit := writeModule s.cmd.env path

/-- Wait for the proofs and checks that a command started. -/
def settle (cmd : Command.State) : IO Command.State := do
  let tree := Language.SnapshotTree.mk { diagnostics := .empty } cmd.snapshotTasks
  let mut logs := #[cmd.messages]
  for snap in tree.getAll do logs := logs.push snap.diagnostics.msgLog
  for log in logs do
    for msg in log.toList do
      if msg.severity matches .error then
        throw (IO.userError s!"compiled command rejected: {← msg.data.toString}")
  let _ := cmd.env.toKernelEnv
  return { cmd with messages := {}, snapshotTasks := #[] }

def runAt (s : Session) (pos : Nat) (action : Command.CommandElabM Unit) : IO Session := do
  let ctx : Command.Context := { fileName := s.input.fileName, fileMap := s.input.fileMap, cmdPos := ⟨pos⟩, snap? := none, cancelTk? := none }
  match ← EIO.toIO' <| (action ctx).run s.cmd with
  | .error err => throw (IO.userError (← err.toMessageData.toString))
  | .ok (_, cmd) => return {s with cmd := ← settle cmd}

/-- Normalize syntax shapes that changed between Lean 4.35.0 and 4.37.1. -/
private partial def normalizeCommand (stx : Syntax) : Syntax :=
  if Lean.versionString == "4.35.0" then stx
  else
    let stx : Syntax := match stx with
      | .node info k args => .node info k (args.map normalizeCommand)
      | other => other
    match stx with
    | .node info k #[kw, binders] =>
      if k == ``Parser.Command.variable then
        .node info k #[mkNullNode, kw, binders]
      else if k == ``Parser.Command.docComment then
        match binders with
        | .atom ainfo val =>
          let body := if val.endsWith "-/" then (val.dropEnd 2).copy else val
          let bodyNode : Syntax := .node .none `Lean.Parser.Command.commentBody #[.atom ainfo body, .atom .none "-/"]
          .node info k #[kw, bodyNode]
        | _ => stx
      else stx
    | _ => stx

/-- `Command.elabCommandTopLevel` without the linters. They run after the command, and Lean
    discards the environment that they return. -/
def replay (s : Session) (pos : Nat) (stx : Syntax) : IO Session := runAt s pos <| withRef stx do
  if stx.getKind == ``Parser.Command.moduleDoc then return
  let stx := normalizeCommand stx
  let text := stx.getSubstring? (withLeading := false) (withTrailing := false)
  Command.withInitQuotContext (text.map (hash ·.toString.trimAscii.copy)) do
    Command.elabCommand stx

/-- `elabVariable` without the elaboration of the binders, which only checks them. Each binder has a
    type, so none changes the annotation of an earlier one. A quotation names a section variable with a
    macro scope: `scope` is the first one that is free after that elaboration. -/
def addVariables (s : Session) (pos : Nat) (stx : Syntax) (scope : Nat) : IO Session := runAt s pos <| withRef stx do
  let text := stx.getSubstring? (withLeading := false) (withTrailing := false)
  Command.withInitQuotContext (text.map (hash ·.toString.trimAscii.copy)) do
    modify ({ · with nextMacroScope := scope })
    let binders := if stx.getNumArgs == 3 then stx[2] else stx[1]
    for binder in binders.getArgs do
      let ids ← Command.getBracketedBinderIds binder
      let uids ← ids.mapM (withFreshMacroScope ∘ MonadQuotation.addMacroScope)
      Command.modifyScope fun scope =>
        { scope with varDecls := scope.varDecls.push ⟨binder⟩, varUIds := scope.varUIds ++ uids }

/-- The declarations that the statement of the last one needs, and the rest. -/
private def splitStatement (ds : Array Declaration) : Array Declaration × Array Declaration := Id.run do
  let some (.thmDecl main) := ds.back? | return (ds, #[])
  let mut used := main.type.getUsedConstantsAsSet
  let mut statement := #[]
  let mut proof := #[ds.back!]
  for d in ds.pop.reverse do
    if d.getNames.any used.contains then
      statement := statement.push d
      used := d.foldExprM (m := Id) (fun u e => e.getUsedConstantsAsSet.foldl (·.insert ·) u) used
    else proof := proof.push d
  return (statement.reverse, proof.reverse)

/-- The only way in without a kernel check, for what the kernel of the driver has accepted:
    `file_runtime_accept` takes nothing else. No answer from here is trusted, because that kernel
    checks each one against its own environment. -/
private def addAccepted (d : Declaration) : CoreM Unit :=
  Loeb.Runtime.addNative d fun d => withOptions (debug.skipKernelTC.set · true) <| addDecl d

/-- As Lean does in `elabAsync`: a proof is elaborated on a branch of its own. A constant that Lean
    makes on demand for it is not on the main branch, so the next proof makes it again, and that
    takes a number of the name generator. The proof of an instance and the
    value of a definition stay on the main branch. -/
private def addAll (ds : Array Declaration) (main : Name) (cached rules : Array Name) (onMain : Bool)
    (isHidden : Bool) : CoreM Unit := do
  let addOne (d : Declaration) :=
    withExporting (isExporting := !d.getNames.all isPrivateName && !(isHidden && d.getNames.contains main)) do
      addAccepted d
  let (statement, proof) := if onMain then (ds, #[]) else splitStatement ds
  for d in statement do
    addOne d
    if let .thmDecl t := d then
      if cached.contains t.name then Loeb.Runtime.cacheLemma t.name t.levelParams t.type (rules.contains t.name)
  if proof.isEmpty then return
  let exported := !isPrivateName main || (← ResolveName.backward.privateInPublic.getM)
  let async ← (← getEnv).addConstAsync main .thm (exportedKind? := guard exported *> some .axiom)
  setEnv async.asyncEnv
  proof.forM addOne
  async.commitConst (← getEnv)
  async.commitCheckEnv (← getEnv)
  setEnv async.mainEnv
  -- `theorem a.b` is `namespace a theorem b`, so the main branch knows `a` too.
  modifyEnv (registerPrefixes · (privateToUserName main))
where
  registerPrefixes (env : Environment) : Name → Environment
    | .str p _ => if p.isAnonymous then env else registerPrefixes (env.registerNamespace p) p
    | _ => env

/-- How a definition goes in. -/
structure DefMode where
  isAbbrev : Nat
  isNoncomputable : Nat
  /-- The body is not visible outside of the module. -/
  isHidden : Nat

/-- What Lean adds to the attributes in the source: `mkDefViewOfInstance`, `mkDefViewOfAbbrev`, and
    `DefView.markDefEq` for the value `:= rfl`. `inst` has the kind and the priority of an instance. -/
private def impliedAttrs (attrs : Array Attribute) (inst : Syntax) (isRfl : Nat) (mode : Option DefMode) : TermElabM (Array Attribute) := do
  let mut attrs := attrs
  if !inst.isMissing then
    let kind ← liftMacroM <| toAttributeKind inst[0]
    let prio ← liftMacroM <| expandOptNamedPrio inst[1]
    attrs := attrs.push { kind, name := `instance, stx := ← `(attr| instance $(quote prio):num) }
  if mode matches some ⟨1, _, _⟩ then attrs := attrs ++ #[{ name := `inline }, { name := `reducible }]
  if isRfl == 1 then attrs := #[{ name := `defeq }] ++ attrs.filter (·.name != `defeq)
  return attrs

/-- Run `act` under the commands `set_option ... in`. Attributes, the compiler and the equations that
    Lean makes later read the options. -/
private def withSetOptions (sets : Array Syntax) (act : Command.CommandElabM Unit) : Command.CommandElabM Unit := do
  let saved ← get
  for stx in sets do Command.elabSetOption stx
  act
  modify ({ · with scopes := saved.scopes, maxRecDepth := saved.maxRecDepth })

/-- Add declarations that the native kernel accepted, with the modifiers of the command. Lean compiles
    the code of a definition, because later commands can run it.
    `main` is the last of them, after its auxiliary theorems. Later commands may reuse `cached`, where `rules`
    are the lemmas whose key has `defeq`. -/
def add (s : Session) (pos : Nat) (ds : Array Declaration) (main : Name) (cached rules : Array Name) (isProtected : Nat)
    (attrs inst : Syntax) (isRfl : Nat) (mode : Option DefMode) (sets : Array Syntax) : IO Session :=
  runAt s pos <| withSetOptions sets <| Command.liftTermElabM do
    addAll ds main cached rules (!inst.isMissing || mode.isSome) (mode matches some ⟨_, _, 1⟩)
    if isProtected == 1 then modifyEnv (addProtected · main)
    withExporting (isExporting := !isPrivateName main) do
        let attrs ← if attrs.isMissing then pure #[] else elabDeclAttrs attrs
        let attrs ← impliedAttrs attrs inst isRfl mode
        Term.applyAttributesAt main attrs .beforeElaboration
        Term.applyAttributesAt main attrs .afterTypeChecking
        if let some mode := mode then
          if mode.isNoncomputable == 1 then modifyEnv (addNoncomputable · main)
          else compileDecls #[main] (logErrors := !(← read).isNoncomputableSection)
        -- Lean elaborates the other theorems and axioms on a branch that this state does not leave.
        if !inst.isMissing || mode.isSome then Meta.saveEqnAffectingOptions main
        enableRealizationsForConst main
        Term.applyAttributesAt main attrs .afterCompilation

/-- What the native constant model represents, with full theorem and opaque bodies. -/
structure Found where
  kind : Nat
  safety : Nat
  levelParams : List Name
  type : Expr
  value : Option Expr

def findDecl (s : Session) (n : Name) : Option Found := do
  let c ← s.cmd.env.toKernelEnv.find? n
  let kind := match c with
    | .axiomInfo _ => 0 | .defnInfo _ => 1 | .thmInfo _ => 2 | .opaqueInfo _ => 3
    | .quotInfo _ => 4 | .inductInfo _ => 5 | .ctorInfo _ => 6 | .recInfo _ => 7
  let safety := if c.isUnsafe then 1 else if c.isPartial then 2 else 0
  return ⟨kind, safety, c.levelParams, c.type, c.value? (allowOpaque := true)⟩

def containsName (s : Session) (n : Name) : Bool := (s.cmd.env.find? n).isSome

/-- What Lean compiles for a syntax command. The native side has its own form of these. -/
private def isSyntaxCode (c : ConstantInfo) : Bool :=
  c matches .defnInfo _ && [``ParserDescr, ``TrailingParserDescr, ``Macro,
    ``PrettyPrinter.Unexpander].any c.type.isConstOf

private def hasOnDemandName (env : Environment) : Name → Bool
  | .anonymous => false
  | n@(.str p _) | n@(.num p _) => Runtime.isMadeOnDemand env n || hasOnDemandName env p

/-- Lean makes these on demand, some more than the one asked for, and resolves their names before
    they exist. So it does not matter when they come. None of them is an axiom. -/
private def isOnDemand (env : Environment) (n : Name) : ConstantInfo → Bool
  | .thmInfo _ => n matches .str _ "_arg_pusher" || hasOnDemandName env n
  | .defnInfo _ => hasOnDemandName env n
  | _ => false

/-- Lean 4.37+ adds an unsafe `@[implemented_by]` helper `T.ctorIdx._impl` alongside `T.ctorIdx`. -/
private def isCtorIdxImpl (expected : Array Name) (n : Name) : ConstantInfo → Bool
  | .defnInfo v => v.safety == .unsafe && match n with
    | .str p@(.str _ "ctorIdx") "_impl" => expected.contains p
    | _ => false
  | _ => false

/-- A constant in which the change differs from `expected`, apart from those that Lean makes on
    demand. With `kind` 1 the code of a syntax command may be new too, with 2 all but axioms. -/
def difference (old new : Session) (expected : Array Name) (kind : Nat) : Option Name := Id.run do
  let before := old.cmd.env.toKernelEnv
  let after := new.cmd.env.toKernelEnv
  let env := new.cmd.env
  for n in expected do
    let some c := after.find? n | return n
    if (before.find? n).isSome && !isOnDemand env n c then return n
  return after.constants.foldStage2 (s := none) fun found n c =>
    if found.isSome || (before.find? n).isSome || expected.contains n || isOnDemand env n c ||
      isCtorIdxImpl expected n c || (kind == 2 && !(c matches .axiomInfo _)) || (kind == 1 && isSyntaxCode c) then found
    else some n

def isAxiom (s : Session) (n : Name) : Bool := s.cmd.env.toKernelEnv.find? n matches some (.axiomInfo _)

def makeDecl (n : Name) (us : List Name) (ty : Expr) (kind : Nat) (value : Option Expr)
    (height hint : Nat) : Option Declaration := do
  match kind with
  | 0 => return .axiomDecl {name := n,levelParams := us,type := ty,isUnsafe := false}
  | 1 =>
    let v ← value
    let hints := if hint == 1 then .abbrev else if hint == 2 then .opaque else .regular height.toUInt32
    return .defnDecl {name := n,levelParams := us,type := ty,value := v,hints,safety := .safe,all := [n]}
  | 2 => return .thmDecl {name := n,levelParams := us,type := ty,value := ← value,all := [n]}
  | 3 => return .opaqueDecl {name := n,levelParams := us,type := ty,value := ← value,isUnsafe := false,all := [n]}
  | _ => none

end Loeb.FileRuntime
