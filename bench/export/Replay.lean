import Lean.Environment
import Lean.Message
import Export.Parse

/-!
Oracle for the NDJSON format of `lean4export`: every declaration of a file goes to the kernel of
Lean 4.35.0, on an empty environment.

    LEAN_PATH=.build/lean4export/.lake/build/lib/lean \
      elan run leanprover/lean4:v4.35.0 lean --run bench/export/Replay.lean FILE...

`Export.parseStream` reads a file. A file it cannot read is rejected as `badformat`: the format is
part of what a checker of the format must accept. The declarations then go to the kernel in FILE
order, as a reader of the format sees them, each through `Kernel.Environment.addDeclCore` without
limits, the way `Lean.Kernel.Environment.replay` does it for a map of constants:

* a definition, theorem, axiom or opaque constant is added as it is;
* an `inductive` line adds its types and constructors with one `inductDecl`. The constructors and
  recursors of the file are never added: at the end each must equal the one the kernel generated,
  and each `InductiveVal` of the file must equal the generated one right after the block;
* a `quot` line adds the quotient package (once `Eq` is declared) and each constant of the file
  must equal the generated one;
* unsafe and partial constants are not replayed: lean4export does not write them.

One line per file: `accept`, or `reject: <reason>`. With more than one file each line starts with
`PATH: `. Exit status 0 when every file is accepted, 1 when one is rejected, 2 when the oracle
itself failed (a file it cannot open).
-/

namespace Loeb.Oracle

open Lean System

structure State where
  env : Kernel.Environment
  constants : Std.HashMap Name ConstantInfo
  constructors : NameSet := {}
  recursors : NameSet := {}

abbrev M := ExceptT String (StateT State IO)

/-- Add a declaration through the kernel; the exception text becomes the reason. -/
def addDecl (d : Declaration) : M Unit := do
  match (← get).env.addDeclCore 0 0 d none with
  | .ok env => modify fun s => { s with env }
  | .error ex => throw (← (ex.toMessageData {}).toString)

/-- The data the file states for `n` must equal what the kernel generated when it added `n`. -/
def checkGenerated (n : Name) (what : String) : M Unit := do
  let s ← get
  match s.env.find? n, s.constants[n]? with
  | some generated, some stated =>
    unless generated == stated do
      throw s!"the {what} `{n}` of the file differs from the one the kernel generated"
  | _, _ => throw s!"`{n}` is not a {what} of the environment"

/-- The `Constructor` the file states for `c`. -/
def constructorOf (c : Name) : M Constructor := do
  match (← get).constants[c]? with
  | some (.ctorInfo cv) => return { name := cv.name, type := cv.type }
  | _ => throw s!"`{c}` is not a constructor of the file"

/-- The `InductiveType` the file states for `n`, a member of the block of `block`. -/
def inductiveTypeOf (block : Name) (n : Name) : M InductiveType := do
  let some (.inductInfo v) := (← get).constants[n]?
    | throw s!"the inductive block of `{block}` does not list `{n}` as one of its types"
  return { name := v.name, type := v.type, ctors := ← v.ctors.mapM constructorOf }

/-- Replay the constant `name` of the file. -/
def replayConstant (name : Name) : M Unit := do
  let some ci := (← get).constants[name]? | throw s!"`{name}` is not in the file"
  if ci.isUnsafe || ci.isPartial then return
  match ci with
  | .defnInfo info => addDecl (.defnDecl info)
  | .thmInfo info => addDecl (.thmDecl info)
  | .axiomInfo info => addDecl (.axiomDecl info)
  | .opaqueInfo info => addDecl (.opaqueDecl info)
  | .inductInfo info =>
    -- The types of a mutual block share one line; the first one adds the whole block.
    if (← get).env.find? info.name |>.isSome then return
    let types ← info.all.mapM (inductiveTypeOf name)
    addDecl (.inductDecl info.levelParams info.numParams types false)
    for n in info.all do checkGenerated n "inductive type"
  | .ctorInfo info => modify fun s => { s with constructors := s.constructors.insert info.name }
  | .recInfo info => modify fun s => { s with recursors := s.recursors.insert info.name }
  | .quotInfo info =>
    addDecl .quotDecl
    checkGenerated info.name "quotient constant"

/-- Replay every declaration of a parsed file in file order, then compare the constructors and
recursors of the file with the generated ones. -/
def replay (exported : Export.ExportedEnv) : M Unit := do
  for name in exported.constOrder do
    try
      replayConstant name
    catch e =>
      throw s!"while replaying declaration '{name}': {e}"
  for c in (← get).constructors do checkGenerated c "constructor"
  for r in (← get).recursors do checkGenerated r "recursor"

/-- The lines of a kernel message joined with spaces. -/
def flatten (s : String) : String :=
  " ".intercalate (s.splitOn "\n" |>.map (·.trimAscii.toString) |>.filter (!·.isEmpty))

/-- `accept`, or `reject: <reason>` on one line (the kernel's message may have several). A file
the parser cannot read is `reject: badformat: ...`. -/
def verdict (path : FilePath) : IO String := do
  let exported ←
    try
      Export.parseStream (IO.FS.Stream.ofHandle (← IO.FS.Handle.mk path .read))
    catch e =>
      match e with
      | .userError msg => return s!"reject: badformat: {msg}"
      | _ => throw e
  let env ← mkEmptyEnvironment
  let (r, _) ← (replay exported).run { env := env.toKernelEnv, constants := exported.constMap }
  return match r with
    | .ok _ => "accept"
    | .error reason => "reject: " ++ flatten reason

end Loeb.Oracle

/-- One line per file argument, in order. -/
def main (args : List String) : IO UInt32 := do
  if args.isEmpty then
    (← IO.getStderr).putStrLn "usage: Replay.lean FILE..."
    return 2
  let stdout ← IO.getStdout
  let mut status := 0
  for path in args do
    let line ←
      try
        Loeb.Oracle.verdict path
      catch e =>
        (← IO.getStderr).putStrLn s!"error: cannot replay {path}: {(e.toMessageData {}).toString}"
        return 2
    stdout.putStrLn (if args.length == 1 then line else s!"{path}: {line}")
    stdout.flush
    if line != "accept" then status := 1
  return status
