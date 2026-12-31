/- Times Lean's own kernel on proof bundles. compare.py puts this after the parser
   in bench/differential/Replay.lean and compiles the result. -/

/-- The declarations of a bundle, with the unfolding heights Lean gives its own definitions. -/
def declarations (text : String) : Except String (Array Declaration) := do
  let mut names : Std.HashMap String (Name × Nat) := {}
  let mut heights : Std.HashMap Name UInt32 := {}
  let mut out := #[]
  for b in ← parseBundle text do
    let (name, decl) ← buildDecl { names, arity := b.arity } b
    names := names.insert b.name (name, b.arity)
    match decl with
    | .defnDecl v =>
      let h := v.value.getUsedConstants.foldl (fun h c => max h (heights.getD c 0)) 0 + 1
      heights := heights.insert name h
      out := out.push (.defnDecl { v with hints := .regular h })
    | _ => out := out.push decl
  return out

@[noinline] def addAll (base : Kernel.Environment) (decls : Array Declaration) : IO Unit := do
  let mut env := base
  for d in decls do
    match env.addDeclCore 0 0 d none with
    | .ok env' => env := env'
    | .error _ => throw (IO.userError "rejected")

def batch (base : Kernel.Environment) (decls : Array Declaration) (rounds : Nat) : IO Nat := do
  let start ← IO.monoNanosNow
  for _ in [0:rounds] do addAll base decls
  return ((← IO.monoNanosNow) - start) / rounds

def fastest (base : Kernel.Environment) (decls : Array Declaration) : IO Nat := do
  let rounds := 1 + 1000000 / (1 + (← batch base decls 3))
  let mut best ← batch base decls rounds
  for _ in [0:40] do best := min best (← batch base decls rounds)
  return best

end Loeb.Replay

open Loeb.Replay

def main (args : List String) : IO UInt32 := do
  Lean.initSearchPath (← Lean.findSysroot)
  let base := (← Lean.importModules #[{ module := `Init }] {}).toKernelEnv
  for path in (← IO.FS.readFile args.head!).splitOn "\n" |>.filter (!·.isEmpty) do
    match declarations (← IO.FS.readFile path) with
    | .error e => throw (IO.userError s!"{path}: {e}")
    | .ok decls => IO.println s!"{← fastest base decls} {path} {decls.size}"
  return 0
