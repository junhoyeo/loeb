/-
Loeb Mathlib compatibility benchmark, Lean side.

`bench/mathlib/benchmark.py` writes an `import` line per configured module, appends
`reference/Bundle.lean` and then this file, and runs Lean 4.35.0 on the result.
The final `run_cmd` scans the public theorems that the configured modules declare,
exports each with `Loeb.Bundle.exportDecl`, and writes one JSON document:

    {"lean": "4.35.0",
     "modules": [{"module": "...", "theorems": 410, "candidates": 410}],
     "entries": [{"name": "...", "module": "...", "levelParams": 0, "axioms": [],
                  "status": "exported", "nanos": 1200, "error": null,
                  "bundle": "loeb 2\n..."},
                 {"name": "...", "status": "export_failed", "bundle": null,
                  "error": "unsupported: constant `Nat.add`"}]}

The runner sets the module list and limit in the combined Lean file.

A candidate is a theorem that a scanned module lists among its own constants,
under a public name: no `_private`, `_proof_1` or other `_`-prefixed component.
Definitions, constructors, recursors and axioms never count. Lean lets a theorem
be generated in more than one module; such a name is scanned once, with the first
module in configuration order that lists it. Each bundle is exported from the
declaration Lean loaded from the module's `.olean`; nothing is restated.
Checking the bundles is the Python side's job.
-/

namespace Loeb.Benchmark

open Lean Elab Command

/-- One scanned theorem. `status` is `exported` or `export_failed`. -/
structure Entry where
  name : String
  module : String
  levelParams : Nat
  axioms : Array String
  status : String
  nanos : Nat
  error : Option String := none
  bundle : Option String := none
  deriving ToJson

structure ModuleReport where
  module : String
  theorems : Nat
  candidates : Nat
  deriving ToJson

structure Report where
  lean : String
  modules : Array ModuleReport
  entries : Array Entry
  deriving ToJson

/-- A theorem under a public name. `Name.isInternal` covers `_private` as well as
auxiliary names such as `Nat.add_comm._proof_1`. -/
def isCandidate (env : Environment) (declName : Name) : Bool :=
  !declName.isInternal && match env.find? declName with
    | some (.thmInfo _) => true
    | _ => false

private def bundleText (lines : Array String) : String :=
  String.join (lines.toList.map (· ++ "\n"))

/-- Export, in declaration order, up to `limit` (all when 0) of the public
theorems that `moduleName` lists and no earlier module has already supplied. -/
private def scan (env : Environment) (seen : IO.Ref NameSet) (limit : Nat) (moduleName : Name) :
    CommandElabM (ModuleReport × Array Entry) := do
  let some idx := env.getModuleIdx? moduleName
    | throwError "`{moduleName}` is not imported"
  let theorems := env.header.moduleData[idx.toNat]!.constNames.filter (isCandidate env)
  let mut candidates := #[]
  for declName in theorems do
    if limit > 0 && candidates.size == limit then break
    if (← seen.get).contains declName then continue
    seen.modify (·.insert declName)
    candidates := candidates.push declName
  let mut entries := #[]
  for declName in candidates do
    let some (.thmInfo info) := env.find? declName
      | throwError "`{declName}` is no longer a theorem"
    let axioms ← collectAxioms declName
    let start ← IO.monoNanosNow
    let result := Loeb.Bundle.exportDecl env declName
    let base : Entry :=
      { name := declName.toString, module := moduleName.toString
        levelParams := info.levelParams.length, axioms := axioms.map toString
        status := "export_failed", nanos := (← IO.monoNanosNow) - start }
    let entry : Entry :=
      match result with
      | .ok lines => { base with status := "exported", bundle := some (bundleText lines) }
      | .error reason => { base with error := some reason }
    entries := entries.push entry
  return ({ module := moduleName.toString, theorems := theorems.size, candidates := candidates.size }, entries)

/-- Focused checks of the filter on declarations that `import Lean` provides.
A failure means the benchmark would count the wrong things, so it aborts. -/
private def verifyFilter (env : Environment) : CommandElabM Unit := do
  unless isCandidate env ``Nat.add_comm do
    throwError "the theorem `Nat.add_comm` must be a candidate"
  for non in [``id, ``Nat.add, ``Nat.rec, ``Nat.zero, ``sorryAx, Name.str ``Nat.add_comm "_proof_1", Name.str ``Nat "_private"] do
    if isCandidate env non then throwError "`{non}` must not be a candidate"
  let some idx := env.getModuleIdxFor? ``Nat.add_comm
    | throwError "`Nat.add_comm` has no module"
  unless env.header.moduleData[idx.toNat]!.constNames.contains ``Nat.add_comm do
    throwError "`Nat.add_comm` is not listed in its own module"

-- Visit the selected modules in command-line order.
run_cmd do
  let env ← getEnv
  verifyFilter env
  let seen ← IO.mkRef ({} : NameSet)
  let mut reports := #[]
  let mut entries := #[]
  for moduleName in modules do
    let (report, batch) ← scan env seen limit moduleName.toName
    reports := reports.push report
    entries := entries.append batch
  let report : Report :=
    { lean := Lean.versionString, modules := reports, entries }
  IO.FS.writeFile "export.json" (toJson report).compress
  let exported := (entries.filter (·.status == "exported")).size
  IO.println s!"loeb benchmark: {reports.size} modules, {entries.size} theorems, {exported} exported, {entries.size - exported} export failures"

end Loeb.Benchmark
