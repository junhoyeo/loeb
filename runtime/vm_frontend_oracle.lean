import Lean

/-- A minimal, real frontend entry for replay. A zero result means that Lean
    reported errors; a successful environment must also contain Tiny.answer. -/
unsafe def vmFrontendProbe (_ : Unit) : IO Nat := do
  Lean.enableInitializersExecution
  let env? ← Lean.Elab.runFrontend "prelude\naxiom Tiny.answer : Prop\n" {} "Tiny.lean" `Tiny
  let some env := env? | return 0
  let some c := env.find? `Tiny.answer | return 0
  return if c.type == Lean.mkSort .zero && (c.value? (allowOpaque := true)).isNone then 1 else 0

unsafe def main : IO Unit := do
  IO.println (← vmFrontendProbe ())
