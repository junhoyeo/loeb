import Export

/-!
Dependency closures in the NDJSON format of `lean4export`, one file per declaration, from one Lean process.

    closures OUT MODULE... -- SELECTION...

The modules are imported first, so Mathlib is loaded once for every closure. Each selection is one of

  `mathlib`     the public theorems the modules list, chosen exactly as
                `bench/mathlib/Benchmark.lean` chooses them: a theorem under a non-internal name,
                scanned once, attributed to the first module in command-line order that lists it
  `module`      every declaration the modules list under a non-internal name that is neither
                unsafe nor partial
  `names:FILE`  the declarations named in `FILE`, one per line; a line `# text` opens a category
                that the following entries carry into the manifest

For every selected declaration `OUT/<name>.ndjson` receives the closure that `lean4export` writes
for it: the metadata line, then each constant it uses directly or indirectly with the names,
universe levels and expressions they refer to, dependencies first. The file goes through the
`Export` library of lean4export (`initState`, `dumpMetadata`, `dumpConstant`) with the standard
output redirected to the file, so it is what `lean4export MODULE -- NAME` prints.

One JSON line per declaration goes to the real standard output, then one summary line:

    {"name":"Nat.add_comm","module":"Init.Prelude","category":"nat","status":"written",
     "file":"OUT/Nat.add_comm.ndjson","levelParams":0,"axioms":[],"nanos":1200}
    {"summary":{"import_ms":5000,"export_ms":3000,"written":300,"missing":0,"skipped":0}}

`status` is `written`, `missing` (the imports do not declare the name) or `skipped` (unsafe or
partial: lean4export does not export those, the file would hold nothing but the metadata line).
-/

namespace Loeb.Closures

open Lean System

/-- A theorem under a public name: the filter of `bench/mathlib/Benchmark.lean`. -/
def isCandidate (env : Environment) (declName : Name) : Bool :=
  !declName.isInternal && match env.find? declName with
    | some (.thmInfo _) => true
    | _ => false

/-- What lean4export can export: a public name that is neither unsafe nor partial. -/
def isExportable (env : Environment) (declName : Name) : Bool :=
  !declName.isInternal && match env.find? declName with
    | some info => !(info.isUnsafe || info.isPartial)
    | none => false

/-- The file name of a declaration: its dotted name, with `/` and control characters replaced by
`_`. `fileFor` tells two declarations with the same file name apart by a number. -/
def fileName (n : Name) : String :=
  n.toString.map fun c => if c == '/' || c.toNat < 32 || c == '\\' then '_' else c

def fileFor (used : IO.Ref (Std.HashSet String)) (n : Name) : IO String := do
  let base := fileName n
  let mut file := base
  let mut k := 2
  while (← used.get).contains file do
    file := base ++ "_" ++ toString k
    k := k + 1
  used.modify (·.insert file)
  return file

/-- The exporter of lean4export declares `Context`, `State`, `M`, `initState`, `dumpMetadata` and
`dumpConstant` in the root namespace. `M.run` always starts from the empty state; this one starts
from `st` and returns the ending state, so that the recursor map of `initState` is built once for
all closures. -/
def runFrom (env : Environment) (st : _root_.State) (act : _root_.M Unit) : IO _root_.State := do
  let (_, st) ← StateT.run (ReaderT.run (r := { env }) act) st
  return st

/-- The axioms a constant uses, directly or indirectly, sorted by name, as Lean's
`collectAxioms` lists them: the type of every constant reached, and the value of definitions,
theorems and opaque constants, and the constructors of inductive types. -/
partial def collectAxioms (env : Environment) (root : Name) : Array Name := Id.run do
  let mut visited : NameSet := {}
  let mut axioms : NameSet := {}
  let mut stack : Array Name := #[root]
  while _h : stack.size > 0 do
    let n := stack[stack.size - 1]!
    stack := stack.pop
    if visited.contains n then continue
    visited := visited.insert n
    match env.find? n with
    | some (.axiomInfo _) => axioms := axioms.insert n
    | some info =>
      for c in info.type.getUsedConstants do stack := stack.push c
      match info with
      | .defnInfo v => for c in v.value.getUsedConstants do stack := stack.push c
      | .thmInfo v => for c in v.value.getUsedConstants do stack := stack.push c
      | .opaqueInfo v => for c in v.value.getUsedConstants do stack := stack.push c
      | .inductInfo v => for c in v.ctors do stack := stack.push c
      | _ => pure ()
    | none => pure ()
  return axioms.toArray.qsort Name.lt

structure Entry where
  name : String
  module : String
  category : String
  status : String
  file : Option String := none
  levelParams : Option Nat := none
  axioms : Option (Array String) := none
  nanos : Nat := 0
  deriving ToJson

def moduleNameOf (env : Environment) (n : Name) : String :=
  match env.getModuleIdxFor? n with
  | some idx => env.header.modules[idx.toNat]!.module.toString
  | none => ""

/-- Write the closure of `c` to `path` with the standard output redirected there. -/
def writeClosure (env : Environment) (st : _root_.State) (path : FilePath) (c : Name) : IO Nat := do
  if let some dir := path.parent then IO.FS.createDirAll dir
  let h ← IO.FS.Handle.mk path .write
  let stdout ← IO.setStdout (IO.FS.Stream.ofHandle h)
  try
    let start ← IO.monoNanosNow
    let _ ← runFrom env st do
      _root_.dumpMetadata
      _root_.dumpConstant c
    let nanos := (← IO.monoNanosNow) - start
    h.flush
    return nanos
  finally
    IO.setStdout stdout

/-- The theorem selection of `bench/mathlib/Benchmark.lean`: every public theorem of the modules
once, in module order and declaration order, attributed to the first module that lists it. -/
def selectMathlib (env : Environment) (imports : Array Name) : IO (Array (Name × String × String)) := do
  let seen ← IO.mkRef ({} : NameSet)
  let mut out := #[]
  for moduleName in imports do
    let some idx := env.getModuleIdx? moduleName
      | throw (IO.userError s!"`{moduleName}` is not imported")
    for declName in env.header.moduleData[idx.toNat]!.constNames do
      unless isCandidate env declName do continue
      if (← seen.get).contains declName then continue
      seen.modify (·.insert declName)
      out := out.push (declName, moduleName.toString, "")
  return out

/-- Every exportable declaration of the modules, once. -/
def selectModule (env : Environment) (imports : Array Name) : IO (Array (Name × String × String)) := do
  let mut seen : NameSet := {}
  let mut out := #[]
  for moduleName in imports do
    let some idx := env.getModuleIdx? moduleName
      | throw (IO.userError s!"`{moduleName}` is not imported")
    for declName in env.header.moduleData[idx.toNat]!.constNames do
      unless isExportable env declName && !seen.contains declName do continue
      seen := seen.insert declName
      out := out.push (declName, moduleName.toString, "")
  return out

/-- The names listed in a file, with the category of the last `#` line before them. -/
def selectNames (env : Environment) (path : FilePath) : IO (Array (Name × String × String)) := do
  let mut out := #[]
  let mut category := ""
  for line in (← IO.FS.readFile path).splitOn "\n" do
    let line := line.trimAscii.toString
    if line.isEmpty then continue
    if String.dropPrefix? line "--" |>.isSome then continue
    if let some c := String.dropPrefix? line "#" then
      category := c.trimAscii.toString
    else
      let some name := Syntax.decodeNameLit ("`" ++ line)
        | throw (IO.userError s!"{path.toString}: `{line}` is not a declaration name")
      out := out.push (name, moduleNameOf env name, category)
  return out

def usage : IO UInt32 := do
  (← IO.getStderr).putStrLn "usage: closures OUT MODULE... -- (mathlib | module | names:FILE)..."
  return 2

end Loeb.Closures

open Lean System Loeb.Closures

/-- The entry point of the executable: `OUT MODULE... -- SELECTION...`. -/
def main (args : List String) : IO UInt32 := do
  let out :: rest := args
    | usage
  let (moduleNames, selections) := rest.span (· != "--")
  let selections := selections.drop 1
  if moduleNames.isEmpty || selections.isEmpty then
    usage
  else
    run out moduleNames selections

where
  run (out : String) (moduleNames : List String) (selections : List String) : IO UInt32 := do
    let imports := moduleNames.toArray.map fun m => ({ module := Syntax.decodeNameLit ("`" ++ m) |>.get! } : Import)
    let importNames := imports.map (·.module)
    initSearchPath (← findSysroot)
    let start ← IO.monoNanosNow
    let env ← importModules imports {}
    let importMs := ((← IO.monoNanosNow) - start) / 1000000
    let (_, st) ← StateT.run (ReaderT.run (r := { env }) (_root_.initState env)) ({} : _root_.State)
    let stdout ← IO.getStdout
    let used ← IO.mkRef ({} : Std.HashSet String)
    let mut written := 0
    let mut missing := 0
    let mut skipped := 0
    let mut exportMs := 0
    for selection in selections do
      let selected ←
        if selection == "mathlib" then selectMathlib env importNames
        else if selection == "module" then selectModule env importNames
        else if let some path := String.dropPrefix? selection "names:" then selectNames env path.toString
        else throw (IO.userError s!"unknown selection `{selection}`")
      for (name, module, category) in selected do
        let file := (out : FilePath) / ((← fileFor used name) ++ ".ndjson")
        let entry : Entry ←
          match env.find? name with
          | none => pure { name := name.toString, module, category, status := "missing" }
          | some info =>
            if info.isUnsafe || info.isPartial then
              pure { name := name.toString, module, category, status := "skipped" }
            else
              let nanos ← writeClosure env st file name
              written := written + 1
              pure { name := name.toString, module, category, status := "written", file := some file.toString,
                     levelParams := some info.levelParams.length,
                     axioms := some ((collectAxioms env name).map toString), nanos }
        if entry.status == "missing" then missing := missing + 1
        if entry.status == "skipped" then skipped := skipped + 1
        exportMs := exportMs + entry.nanos / 1000000
        stdout.putStrLn (toJson entry).compress
    stdout.putStrLn (Json.mkObj [("summary", Json.mkObj
      [("imports", toJson imports.size), ("import_ms", toJson importMs), ("export_ms", toJson exportMs),
       ("written", toJson written), ("missing", toJson missing), ("skipped", toJson skipped)])]).compress
    stdout.flush
    return if missing == 0 then 0 else 1

