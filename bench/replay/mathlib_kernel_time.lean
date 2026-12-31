import Lean.Replay
import Lean.Util.Path

/-!
The time of the kernel of Lean 4.35.0 for each declaration of a module.

    LEAN_PATH=... elan run leanprover/lean4:v4.35.0 lean --run bench/replay/mathlib_kernel_time.lean MODULE...

This does what `leanchecker -v MODULE` does: the new declarations of a module, taken from its
most private part, go into the environment of its imports, which is trusted. A clock runs around
each `addDeclCore`. One JSON line per declaration, `{"module": M, "name": N, "kind": K, "ns": T}`;
a mutual inductive block is one line under its first type. Constructors and recursors are not
added: at the end each must equal the one the kernel generated. Unsafe and partial declarations
are skipped, as in `Lean.Kernel.Environment.replay`. One line with `"summary": true` ends each
module. Exit status 1 when a module does not replay.
-/

open Lean

structure Timing where
  env : Kernel.Environment
  newConstants : Std.HashMap Name ConstantInfo
  module : Name
  done : NameSet := {}
  constructors : NameSet := {}
  recursors : NameSet := {}
  replayed : Nat := 0
  skipped : Nat := 0
  replayNs : Nat := 0

abbrev M := StateRefT Timing IO

def report (row : Json) : IO Unit := do
  let out ← IO.getStdout
  out.putStrLn row.compress
  out.flush

/-- One declaration through the kernel, with the nanoseconds of `addDeclCore`. -/
def addDecl (name : Name) (kind : String) (d : Declaration) : M Unit := do
  let start ← IO.monoNanosNow
  match (← get).env.addDeclCore 0 0 d none with
  | .ok env => modify fun s => { s with env }
  | .error ex => throw <| IO.userError (← (ex.toMessageData {}).toString)
  let ns := (← IO.monoNanosNow) - start
  modify fun s => { s with replayed := s.replayed + 1, replayNs := s.replayNs + ns }
  report (Json.mkObj [("module", toJson (← get).module), ("name", toJson name),
                      ("kind", kind), ("ns", toJson ns)])

/-- What the module states for `n` must equal what the kernel generated. -/
def checkGenerated (n : Name) (what : String) : M Unit := do
  let s ← get
  match s.env.find? n, s.newConstants[n]? with
  | some generated, some stated =>
    unless generated == stated do
      throw <| IO.userError s!"the {what} `{n}` of the module differs from the one the kernel generated"
  | _, _ => throw <| IO.userError s!"`{n}` is not a {what} of the environment"

mutual
  partial def replayConstants (names : NameSet) : M Unit := do
    for n in names do replayConstant n

  partial def replayConstant (name : Name) : M Unit := do
    let s ← get
    if s.done.contains name then return
    modify fun st => { st with done := st.done.insert name }
    let some ci := s.newConstants[name]? | return
    if ci.isUnsafe || ci.isPartial then
      modify fun st => { st with skipped := st.skipped + 1 }
      return
    replayConstants ci.getUsedConstantsAsSet
    match ci with
    | .defnInfo info => addDecl info.name "def" (.defnDecl info)
    | .thmInfo info =>
      if let some (.thmInfo info') := s.env.find? info.name then
        if info.name == info'.name && info.type == info'.type &&
            info.levelParams == info'.levelParams && info.all == info'.all then
          return
      addDecl info.name "thm" (.thmDecl info)
    | .axiomInfo info => addDecl info.name "axiom" (.axiomDecl info)
    | .opaqueInfo info => addDecl info.name "opaque" (.opaqueDecl info)
    | .inductInfo info =>
      if (← get).env.find? info.name |>.isSome then return
      let all ← info.all.mapM fun n => do pure ((← get).newConstants[n]!)
      for o in all do modify fun st => { st with done := st.done.insert o.name }
      let ctorInfo ← all.mapM fun ci => do
        let ctors ← ci.inductiveVal!.ctors.mapM fun n => do pure ((← get).newConstants[n]!)
        for c in ctors do replayConstants c.getUsedConstantsAsSet
        pure (ci, ctors)
      let types : List InductiveType := ctorInfo.map fun ⟨ci, ctors⟩ =>
        { name := ci.name, type := ci.type, ctors := ctors.map fun ci => { name := ci.name, type := ci.type } }
      addDecl info.name "induct" (.inductDecl info.levelParams info.numParams types false)
      for o in all do checkGenerated o.name "inductive type"
    | .ctorInfo info => modify fun st => { st with constructors := st.constructors.insert info.name }
    | .recInfo info => modify fun st => { st with recursors := st.recursors.insert info.name }
    | .quotInfo info =>
      replayConstant `Eq
      addDecl info.name "quot" .quotDecl
      checkGenerated info.name "quotient constant"
end

def replayModule : M Unit := do
  for ci in (← get).newConstants.toArray.map (·.2) do
    try replayConstant ci.name
    catch e => throw <| IO.userError s!"while replaying declaration '{ci.name}': {e}"
  for c in (← get).constructors do checkGenerated c "constructor"
  for r in (← get).recursors do checkGenerated r "recursor"

def timeModule (module : Name) : IO Unit := do
  let start ← IO.monoNanosNow
  let mFile ← findOLean module
  unless (← mFile.pathExists) do
    throw <| IO.userError s!"object file '{mFile}' of module {module} does not exist"
  let mut fnames := #[mFile]
  let sFile := OLeanLevel.server.adjustFileName mFile
  if (← sFile.pathExists) then
    fnames := fnames.push sFile
    let pFile := OLeanLevel.private.adjustFileName mFile
    if (← pFile.pathExists) then fnames := fnames.push pFile
  let parts ← readModuleDataParts fnames
  let some first := parts[0]? | throw <| IO.userError "failed to read module data"
  let some last := parts[parts.size - 1]? | throw <| IO.userError "failed to read module data"
  let (_, imports) ← importModulesCore first.1.imports |>.run
  let env ← finalizeImport imports first.1.imports {} 0 false false (isModule := true)
  let importNs := (← IO.monoNanosNow) - start
  let newConstants : Std.HashMap Name ConstantInfo :=
    last.1.constants.foldl (fun m ci => m.insert ci.name ci) {}
  let (_, s) ← replayModule |>.run { env := env.toKernelEnv, newConstants, module }
  report (Json.mkObj [("module", toJson module), ("summary", true), ("declarations", toJson newConstants.size),
                      ("replayed", toJson s.replayed), ("skipped", toJson s.skipped),
                      ("import_ns", toJson importNs), ("replay_ns", toJson s.replayNs)])

def main (args : List String) : IO UInt32 := do
  if args.isEmpty then
    (← IO.getStderr).putStrLn "usage: lean --run mathlib_kernel_time.lean MODULE..."
    return 2
  initSearchPath (← findSysroot)
  let mut status : UInt32 := 0
  for arg in args do
    try
      timeModule arg.toName
    catch e =>
      (← IO.getStderr).putStrLn s!"{arg}: {e}"
      status := 1
  return status
