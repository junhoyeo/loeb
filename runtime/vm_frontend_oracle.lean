import Lean

private theorem expectedAnswer : 1 = 1 := rfl

/-- Run Lean's own frontend and compare the theorem's type, universes and proof
    with the independently compiled reference above. -/
unsafe def vmFrontendProbe (_ : Unit) : IO Nat := do
  Lean.enableInitializersExecution
  let env? ← Lean.Elab.runFrontend "theorem Tiny.answer : 1 = 1 := rfl\n" {} "Tiny.lean" `Tiny
  let some env := env? | return 0
  let some (.thmInfo c) := env.find? `Tiny.answer | return 0
  let reference ← Lean.importModules #[{module := `VmFrontend}] {} (level := .private)
  let some (.thmInfo e) := reference.find? ``expectedAnswer | return 0
  return if c.type == e.type && c.value == e.value && c.levelParams == e.levelParams then 1 else 0

unsafe def main : IO Unit := do
  Lean.initSearchPath (← Lean.findSysroot)
  IO.println (← vmFrontendProbe ())
