import Lean

/-!
Print the syntax trees that the parser of Lean 4.35.0 makes of a file, in the format that
elab/syntax_dump.blood reads.

    lean --run bench/elab/DumpSyntax.lean FILE.lean > FILE.syntax

The file is elaborated command by command, because a command can declare notation for the next one.
Set LEAN_PATH when it imports modules outside of Lean's own library.
-/

open Lean Elab

def escape (s : String) : String :=
  let s := ((s.replace "\\" "\\\\").replace " " "\\s").replace "\n" "\\n"
  if s.isEmpty then "\\e" else s

/-- The first and the last byte offset of a node, `0 0` when it has no source text. -/
def range (stx : Syntax) : String :=
  match stx.getPos? true, stx.getTailPos? true with
  | some a, some b => s!"{a.byteIdx} {b.byteIdx}"
  | _, _ => "0 0"

partial def dump (out : IO.FS.Stream) : Syntax → IO Unit
  | .missing => out.putStrLn "missing"
  | stx@(.atom _ val) => out.putStrLn s!"atom {range stx} {escape val}"
  | stx@(.ident _ raw val _) =>
    out.putStrLn s!"ident {range stx} {escape (val.toString (escape := false))} {escape raw.toString}"
  | stx@(.node _ kind args) => do
    args.forM (dump out)
    out.putStrLn s!"node {range stx} {escape (kind.toString (escape := false))} {args.size}"

unsafe def main (args : List String) : IO UInt32 := do
  let [path] := args | do IO.eprintln "usage: DumpSyntax.lean FILE.lean"; return 2
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let input := Parser.mkInputContext (← IO.FS.readFile path) path
  let (header, parserState, messages) ← Parser.parseHeader input
  let (env, messages) ← processHeader header {} messages input
  let state ← IO.processCommands input parserState (Command.mkState env messages {})
  let out ← IO.getStdout
  for cmd in state.commands do
    dump out cmd
    out.putStrLn "command"
  for msg in state.commandState.messages.toList do
    if msg.severity == .error then IO.eprintln (← msg.toString)
  return 0
