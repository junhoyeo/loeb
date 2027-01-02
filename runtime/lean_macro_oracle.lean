import Lean
open Lean

/-- Run exactly the same compiled transformer on Lean and persist the entire Syntax tree. -/
unsafe def main (args : List String) : IO Unit := do
  let [mod,decl,kind,token,path] := args | throw (IO.userError "MODULE TRANSFORMER KIND TOKEN OUTPUT")
  let name (s : String) := (s.splitOn ".").foldl Name.str Name.anonymous
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := name mod}] {} (trustLevel := 0)
  let f ← IO.ofExcept <| env.evalConst Macro {} (name decl) (checkMeta := false)
  let operand := Syntax.ident .none "f".toRawSubstring' (Name.mkSimple "f") []
  let input := Syntax.node .none (name kind) #[.atom .none token, operand]
  let ctx : Macro.Context := { methods := default, quotContext := .anonymous, currMacroScope := 1024, currRecDepth := 0, maxRecDepth := 1024, ref := input }
  match f input ctx default with
  | .ok result _ =>
    let _ ← CompactedRegion.save path `VmMacroOracle result #[] none
  | .error .. => throw (IO.userError "Lean rejected the probe input")
