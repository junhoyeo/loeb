import Lean
import TacticAdapter
open Lean Elab

namespace Loeb.FileRuntime

/-- Private, persistent command state for just one source file. The entire source
    supplies a FileMap; begin parses only its import header. -/
structure Session where
  input : Parser.InputContext
  cmd : Command.State

unsafe def beginFile (src path : String) (moduleName : Name) : IO Session := do
  enableInitializersExecution
  let input := Parser.mkInputContext src path
  let (header, _, messages) ← Parser.parseHeader input
  let opts := Elab.async.set {} false
  let (env, messages) ← processHeader (mainModule := moduleName) header opts messages input
  if messages.hasErrors then throw (IO.userError "compiled import header rejected")
  return ⟨input, Command.mkState env messages opts⟩

def environment (s : Session) : Environment := s.cmd.env

def runAt (s : Session) (pos : Nat) (action : Command.CommandElabM Unit) : IO Session := do
  let ctx : Command.Context := { fileName := s.input.fileName, fileMap := s.input.fileMap, cmdPos := ⟨pos⟩, snap? := none, cancelTk? := none }
  match ← EIO.toIO' <| (action ctx).run s.cmd with
  | .error err => throw (IO.userError (← err.toMessageData.toString))
  | .ok (_, cmd) =>
    if cmd.messages.hasErrors then throw (IO.userError "compiled command rejected")
    return {s with cmd}

def replay (s : Session) (pos : Nat) (stx : Syntax) : IO Session :=
  runAt s pos (Command.elabCommandTopLevel stx #[])

def add (s : Session) (pos : Nat) (ds : Array Declaration) : IO Session :=
  runAt s pos <| Command.liftCoreM <| ds.forM addDecl

/-- Compare everything the native constant model represents before publishing a
    replayed state. Read full theorem and opaque bodies even in a module file. -/
def matchesDecl (s : Session) (n : Name) (nparams : List Name) (ty : Expr)
    (kind safety : Nat) (value : Option Expr) : Bool := Id.run do
  let some c := s.cmd.env.toKernelEnv.find? n | return false
  let k := match c with
    | .axiomInfo _ => 0 | .defnInfo _ => 1 | .thmInfo _ => 2 | .opaqueInfo _ => 3
    | .quotInfo _ => 4 | .inductInfo _ => 5 | .ctorInfo _ => 6 | .recInfo _ => 7
  let val := match value, c.value? (allowOpaque := true) with
    | some a, some b => a.equal b
    | none, none => true
    | _, _ => false
  let actualSafety := if c.isUnsafe then 1 else if c.isPartial then 2 else 0
  return k == kind && actualSafety == safety && c.levelParams == nparams && c.type.equal ty && val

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
