/- Rechecks one imported theorem LOEB_ROUNDS times with Lean's own kernel. -/
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let some name ← IO.getEnv "LOEB_THEOREM" | throwError "LOEB_THEOREM is not set"
  let some rounds := (← IO.getEnv "LOEB_ROUNDS").bind String.toNat? | throwError "bad LOEB_ROUNDS"
  let some (.thmInfo info) := env.find? name.toName | throwError "{name}: not a theorem"
  let decl := Declaration.thmDecl { info with name := `loebBench, all := [`loebBench] }
  for _ in [0:rounds] do
    if let .error _ := env.addDeclCore 0 0 decl none then throwError "{name}: rejected"
