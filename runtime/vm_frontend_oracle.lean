import Lean

/-- A minimal, real frontend entry for replay. A zero result means that Lean
    reported errors; a successful environment must also contain Tiny.answer. -/
unsafe def vmFrontendProbe (_ : Unit) : IO Nat := do
  Lean.enableInitializersExecution
  let env? ← Lean.Elab.runFrontend "prelude\naxiom Tiny.answer : Prop\n" {} "Tiny.lean" `Tiny
  return if env?.any (·.contains `Tiny.answer) then 1 else 0

unsafe def main : IO Unit := do
  IO.println (← vmFrontendProbe ())
