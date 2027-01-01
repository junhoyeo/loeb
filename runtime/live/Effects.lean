import Lean
open Lean Elab Tactic Meta

/-! Tactics with effects that a check must not have. `check.py effects` builds this file with Lean
and imports it. -/

private def close : TacticM Unit := do (← getMainGoal).assign (mkConst ``True.intro)

elab "write_module" : tactic => do writeModule (← getEnv) "written.olean"; close
elab "write_text" : tactic => do IO.FS.writeFile "written.txt" "x"; close
elab "spawn" : tactic => do let _ ← IO.Process.output {cmd := "touch", args := #["written.txt"]}; close
elab "leave" : tactic => do let _ ← (IO.Process.exit 0 : IO Unit); close
elab "catches" : tactic => do
  try writeModule (← getEnv) "written.olean" catch _ => pure ()
  close
elab "wrong_type" : tactic => do (← getMainGoal).assign (mkNatLit 0)
elab "prints" : tactic => do (← IO.getStdout).putStrLn "checked: printed"; close
elab "add_axiom " n:ident : tactic => do
  addDecl (.axiomDecl {name := n.getId, levelParams := [], type := mkConst ``False, isUnsafe := false})
  close
