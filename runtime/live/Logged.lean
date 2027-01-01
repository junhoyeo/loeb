import Lean
open Lean Elab Tactic

/-! Tactics that log an error. `check.py` builds this file with Lean and imports it. -/

elab "logs" : tactic => do logError "logged"; (← getMainGoal).assign (mkConst ``True.intro)
elab "logs_and_throws" : tactic => do logError "logged"; throwError "thrown"
