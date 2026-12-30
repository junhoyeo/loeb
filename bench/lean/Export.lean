/- Appended to reference/Export.lean by compare.py. Writes every public theorem
   that the Löb v1 format can hold, and an index of their names. -/
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let some out ← IO.getEnv "LOEB_OUT" | throwError "LOEB_OUT is not set"
  let mut scanned := 0
  let mut names := #[]
  for (name, info) in env.constants.map₁.toList do
    let .thmInfo _ := info | continue
    if name.isInternal then continue
    scanned := scanned + 1
    if let .ok lines := Loeb.Export.exportConstantInfo info then
      IO.FS.writeFile s!"{out}/{name}.proof" (String.join (lines.toList.map (· ++ "\n")))
      let some idx := env.getModuleIdxFor? name | throwError "{name}: no module"
      names := names.push s!"{name} {env.header.moduleNames[idx.toNat]!}"
  IO.FS.writeFile s!"{out}/index.txt" (String.intercalate "\n" (toString scanned :: names.toList))
