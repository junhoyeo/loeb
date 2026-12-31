import Lean
open Lean

-- Some builtin handlers execute from the elaborator's own image without being
-- imported in the source module. Resolve their owners in the full Lean environment.
unsafe def main (args : List String) : IO Unit := do
  let [input] := args | throw <| IO.userError "usage: HANDLER_NAMES"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `Lean}] {}
  for line in (← IO.FS.readFile input).splitOn "\n" do
    unless line.isEmpty do
      if let some idx := env.getModuleIdxFor? line.toName then
        IO.println (toJson (line, toString env.allImportedModuleNames[idx.toNat]!)).compress
