import Lean

/-! List the definitions of a library file whose value has a `do` block, as JSON lines with the
byte range of the command and of its name, and the ranges of the scope commands before it. Only
scope commands are elaborated. The environment is the finished module: it is used for parsing. -/
open Lean Elab

partial def hasDo (stx : Syntax) : Bool :=
  stx.isOfKind ``Parser.Term.do || stx.getArgs.any hasDo

partial def peel (stx : Syntax) : Syntax :=
  if stx.isOfKind ``Parser.Command.in then peel stx[2] else stx

def scopeKinds : List Name := [``Parser.Command.namespace, ``Parser.Command.section, ``Parser.Command.end,
  ``Parser.Command.open, ``Parser.Command.variable, ``Parser.Command.universe, ``Parser.Command.set_option]

def rangeOf (stx : Syntax) : Option (Nat × Nat) := do
  return ((← stx.getPos?).byteIdx, (← stx.getTailPos?).byteIdx)

unsafe def main (args : List String) : IO Unit := do
  let [path, mod] := args | throw <| IO.userError "usage: do_candidates.lean FILE MODULE"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let ictx := Parser.mkInputContext (← IO.FS.readFile path) path
  let (_, start, _) ← Parser.parseHeader ictx
  let env ← importModules #[{ module := mod.toName, importAll := true }] {} (loadExts := true)
  let state ← IO.mkRef (Command.mkState env)
  let mut ps := start
  let mut scopes : Array (Nat × Nat) := #[]
  repeat
    let st ← state.get
    let scope := st.scopes.head!
    let pmctx := { env := st.env, options := scope.opts, currNamespace := scope.currNamespace, openDecls := scope.openDecls }
    let (stx, next, _) := Parser.parseCommand ictx pmctx ps {}
    if Parser.isTerminalCommand stx || next.pos <= ps.pos then break
    ps := next
    let some range := rangeOf stx | continue
    if scopeKinds.contains stx.getKind then
      scopes := scopes.push range
      let ctx : Command.Context := { cmdPos := 0, fileName := path, fileMap := ictx.fileMap, snap? := none, cancelTk? := none }
      let (_, st) ← EIO.toIO (fun _ => IO.userError "scope command") <| (Command.elabCommand stx).run ctx |>.run st
      state.set st
      continue
    let decl := peel stx
    unless decl.isOfKind ``Parser.Command.declaration && decl[1].isOfKind ``Parser.Command.definition do continue
    unless hasDo decl[1][3] do continue
    let some name := rangeOf decl[1][1][0] | continue
    IO.println <| (Json.mkObj [("range", toJson range), ("name", toJson name), ("scopes", toJson scopes)]).compress
