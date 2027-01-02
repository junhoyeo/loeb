import Lean

/-! For each local kernel constant, locate the first post-command snapshot containing it.
Only local names are searched; imported environments are never enumerated. -/
open Lean Elab

/-- The `leanOptions` of a package that change terms. Keep in step with DumpEnv.lean. -/
def packageOptions (mod : Name) : Options :=
  if mod.getRoot == `Mathlib then
    ({} : Options).setBool `autoImplicit false |>.set `maxSynthPendingDepth 3
  else {}

unsafe def main (args : List String) : IO Unit := do
  let [path, mod] := args | throw <| IO.userError "usage: CommandOrigins.lean FILE MODULE"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let ictx := Parser.mkInputContext (← IO.FS.readFile path) path
  let opts := (packageOptions mod.toName).setBool `Elab.async true
  let (header, ps, msgs) ← Parser.parseHeader ictx
  let (base, msgs) ← processHeader header opts msgs ictx (mainModule := mod.toName)
  let s ← IO.withStdout (← IO.getStderr) <|
    IO.processCommandsIncrementally ictx ps (Command.mkState base msgs opts) none
  if s.commandState.messages.hasErrors then throw <| IO.userError "Lean rejected the source"
  let mut snap := s.initialSnap
  let mut snapshots := #[]
  repeat
    let env := snap.elabSnap.resultSnap.get.cmdState.env.toKernelEnv
    let start := (snap.stx.getPos? true).getD snap.parserState.pos
    let stop := (snap.stx.getTailPos? true).getD snap.parserState.pos
    snapshots := snapshots.push (env, start.byteIdx, stop.byteIdx)
    let some next := snap.nextCmdSnap? | break
    snap := next.get
  let mut groups := Array.replicate snapshots.size (#[] : Array String)
  for (n, _) in s.commandState.env.toKernelEnv.constants.map₂.toList do
    let mut lo := 0
    let mut hi := snapshots.size
    while lo < hi do
      let mid := (lo + hi) / 2
      if (snapshots[mid]?.any fun s => s.1.constants.map₂.contains n) then hi := mid else lo := mid + 1
    if lo == snapshots.size then throw <| IO.userError s!"no command introduced {n}"
    groups := groups.modify lo (·.push n.toString)
  for h : i in [:snapshots.size] do
    let (_, start, stop) := snapshots[i]
    IO.println <| (Json.mkObj [("start", toJson start), ("end", toJson stop),
      ("names", toJson groups[i]!.qsort)]).compress
