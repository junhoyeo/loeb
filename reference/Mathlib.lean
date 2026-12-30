/- Append after Export.lean with the two Mathlib imports first. The examples
   come from imported declarations, not restated terms. See Mathlib.md. -/
namespace LoebMathlib
open Lean Elab Command

/-- Verify that each positive example is a theorem from the expected module,
    and that it does not depend on axioms. -/
def checkTheorem (n module : Name) : CommandElabM Unit := do
  let env ← getEnv
  let some (.thmInfo _) := env.find? n
    | throwError "{n}: not a theorem"
  let some idx := env.getModuleIdxFor? n
    | throwError "{n}: not an imported declaration"
  let defining := env.header.moduleNames[idx.toNat]!
  unless defining == module do throwError "{n}: defined in {defining}, expected {module}"
  let axioms ← liftCoreM <| collectAxioms n
  unless axioms.isEmpty do throwError "{n}: depends on axioms {axioms.toList}"

/-- Missing declarations and other failures are not successful rejections. -/
def expectUnsupported (n : Name) : CommandElabM Unit := do
  match Loeb.Export.exportDecl (← getEnv) n with
  | .ok _ => throwError "{n}: expected an unsupported constant"
  | .error reason =>
    unless reason.startsWith "unsupported: constant" do throwError "{n}: {reason}"

run_cmd do
  checkTheorem ``Mathlib.Tactic.GCongr.imp_mono `Mathlib.Tactic.GCongr
  checkTheorem ``BAll.imp_left `Mathlib.Basic.Logic.Basic
  checkTheorem ``BAll.imp_right `Mathlib.Basic.Logic.Basic
  expectUnsupported ``Mathlib.Tactic.GCongr.and_mono
  expectUnsupported ``bex_def
end LoebMathlib

#loeb_export Mathlib.Tactic.GCongr.imp_mono
#loeb_export BAll.imp_left
#loeb_export BAll.imp_right
