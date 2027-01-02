import Lean
open Lean

/-- Return the actual frontend declaration, including the proof. Do not reload
    this module or trust a name-only success marker. -/
unsafe def vmFrontendProbe (_ : Unit) : IO (Expr × Expr) := do
  enableInitializersExecution
  let opts := Elab.async.set {} false
  let env? ← Elab.runFrontend "theorem Tiny.answer : 1 = 1 := rfl\n" opts "Tiny.lean" `Tiny
  let some env := env? | throw (IO.userError "frontend rejected Tiny.lean")
  let some (.thmInfo c) := env.find? `Tiny.answer | throw (IO.userError "missing Tiny.answer theorem")
  unless c.levelParams.isEmpty do throw (IO.userError "unexpected universe parameters")
  return (c.type,c.value)

unsafe def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let result ← vmFrontendProbe ()
  if let [path] := args then
    let _ ← CompactedRegion.save path `VmFrontendOracle result #[] none
  IO.println "Tiny.answer: theorem, type and proof available"

/-- A deliberately ill-typed declaration submitted directly to the same checked
    add-declaration boundary. Both kernels must refuse to put it in env. -/
unsafe def vmRejectBadProof (_ : Unit) : IO Bool := do
  enableInitializersExecution
  let env ← importModules #[{module := `Init}] {} (loadExts := true)
  let invalid : Declaration := .thmDecl { name := `Tiny.bad, levelParams := [], type := mkConst `False, value := mkConst `True.intro }
  return (env.addDeclCore 1000000 1000 invalid none).isOk

/-- A deliberately ill-typed declaration submitted directly to the same checked
    add-declaration boundary. The VM must refuse even when Lean requests unchecked insertion. -/
unsafe def vmRejectUncheckedBadProof (_ : Unit) : IO Bool := do
  enableInitializersExecution
  let env ← importModules #[{module := `Init}] {} (loadExts := true)
  let invalid : Declaration := .thmDecl { name := `Tiny.badUnchecked, levelParams := [], type := mkConst `False, value := mkConst `True.intro }
  return (env.addDeclCore 1000000 1000 invalid none (doCheck := false)).isOk
