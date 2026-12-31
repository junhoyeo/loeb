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

/-- `Command.elabCommandTopLevel` without the linters. They run after the command, and Lean
    discards the environment that they return. -/
def replay (s : Session) (pos : Nat) (stx : Syntax) : IO Session := runAt s pos <| withRef stx do
  let text := stx.getSubstring? (withLeading := false) (withTrailing := false)
  Command.withInitQuotContext (text.map (hash ·.toString.trimAscii.copy)) do
    Command.elabCommand stx

/-- Add axioms and theorems that the native kernel accepted, with the modifiers of the command.
    `main` is the last of them, after its auxiliary theorems. Later commands may use the theorems in
    `reusable` again: `mkAuxLemma` made them outside of a proof. -/
def add (s : Session) (pos : Nat) (ds : Array Declaration) (main : Name) (isProtected : Nat)
    (attrs : Syntax) (reusable : Array Name) : IO Session :=
  runAt s pos <| Command.liftTermElabM do
    for d in ds do
      withExporting (isExporting := !d.getNames.all isPrivateName) do addDecl d
      if let .thmDecl t := d then
        if reusable.contains t.name then
          let key := {type := t.type, isPrivate := !(← getEnv).header.isModule || isPrivateName t.name, defeq := false}
          modifyEnv (Meta.auxLemmasExt.modifyState · fun ⟨m⟩ => ⟨m.insert key (t.name, t.levelParams)⟩)
    if isProtected == 1 then modifyEnv (addProtected · main)
    withExporting (isExporting := !isPrivateName main) do
        let attrs ← if attrs.isMissing then pure #[] else elabDeclAttrs attrs
        Term.applyAttributesAt main attrs .beforeElaboration
        Term.applyAttributesAt main attrs .afterTypeChecking
        Meta.saveEqnAffectingOptions main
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

def hasExactly (old new : Session) (expected : Array Name) : Bool := Id.run do
  let before := old.cmd.env.toKernelEnv
  let after := new.cmd.env.toKernelEnv
  let names : Array Name := after.constants.foldStage2 (s := #[]) fun xs n _ =>
    if (before.find? n).isNone then xs.push n else xs
  return names.size == expected.size && expected.all names.contains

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
