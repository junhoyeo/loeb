import Lean

/-! The command driver is the one used by ProfileUses. Unlike the declaration-level
coverage report, visit command and synthetic contexts too. Count expansion nodes,
not handler entries: a macro can be registered without running. -/
open Lean Elab

private partial def shape : Syntax → Json
  | .missing => Json.null
  | .atom _ v => Json.arr #[Json.str "a", toJson v]
  | .ident _ raw n _ => Json.arr #[Json.str "i", toJson raw.toString, toJson (n.toString (escape := false))]
  | .node _ k xs => Json.arr #[toJson (k.toString (escape := false)), Json.arr (xs.map shape)]

private structure Stats where
  counts : Std.HashMap (Name × Name × Bool) Nat := {}
  holes : Nat := 0

-- evalTactic wraps the input and recursively evaluates the output, without
-- creating MacroExpansionInfo. Use its first nested tactic invocation.
private partial def firstTactic : InfoTree → Option Syntax
  | .context _ t => firstTactic t
  | .node (.ofTacticInfo i) _ => some i.stx
  | .node _ cs => cs.toArray.findSome? firstTactic
  | .hole _ => none

private def writeCase (env : Environment) (out : IO.FS.Handle) (handler : Name) (input observed : Syntax) : IO Unit := do
  let some entry := (macroAttribute.getEntries env input.getKind).find? (·.declName == handler) | return
  let ctx : Command.Context := { fileName := "", fileMap := default, ref := input, quotContext? := some env.mainModule, snap? := none, cancelTk? := none }
  let st := { Command.mkState env with nextMacroScope := 2 }
  let step : Command.CommandElabM Syntax := liftMacroM <| withFreshMacroScope <| entry.value input
  let next := match ← EIO.toIO' ((step ctx).run st) with
    | .ok (result, _) => shape result
    | .error _ => Json.null
  out.putStrLn <| (Json.arr #[toJson input.getKind.toString, toJson handler.toString, shape input, shape observed, next]).compress

private partial def walk (env : Environment) (out : IO.FS.Handle) (ctx : Option ElabInfo)
    (tree : InfoTree) : StateT Stats IO Unit := do
  match tree with
  | .hole _ => modify fun s => { s with holes := s.holes + 1 }
  | .context (.commandCtx c) child => walk c.env out ctx child
  | .context _ child => walk env out ctx child
  | .node i children =>
    if let .ofTacticInfo t := i then
      if (macroAttribute.getEntries env t.stx.getKind).any (·.declName == t.elaborator) then
        let key := (t.stx.getKind,t.elaborator,true)
        modify fun s => { s with counts := s.counts.insert key (s.counts[key]?.getD 0 + 1) }
        if let some next := children.toArray.findSome? firstTactic then
          writeCase env out t.elaborator t.stx next
    if let .ofMacroExpansionInfo x := i then
      let k := x.stx.getKind
      let handler := ctx.map (·.elaborator) |>.getD .anonymous
      let registered := (macroAttribute.getEntries env k).any (·.declName == handler)
      let key := (k,handler,registered)
      modify fun s => { s with counts := s.counts.insert key (s.counts[key]?.getD 0 + 1) }
      if registered then
        writeCase env out handler x.stx x.output
    for child in children do walk env out (i.toElabInfo?.orElse fun _ => ctx) child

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


unsafe def main (args : List String) : IO Unit := do
  let [path, mod, syntaxOut, cases] := args | throw <| IO.userError "expected FILE MODULE SYNTAX CASES_OR_DASH"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let ictx := Parser.mkInputContext (← IO.FS.readFile path) path
  let mut opts := profiler.set (({} : Options).setBool `Elab.async true) true
  if (`Mathlib).isPrefixOf mod.toName then
    -- mathlibLeanOptions of Mathlib's lakefile, as far as they decide whether a file elaborates.
    opts := Meta.maxSynthPendingDepth.set (Elab.autoImplicit.set opts false) 3
  let (header, ps, msgs) ← Parser.parseHeader ictx
  let (env, msgs) ← processHeader header opts msgs ictx (mainModule := mod.toName)
  -- Lean continues with an empty environment, whose syntax is not that of the module.
  if msgs.hasErrors then
    for msg in msgs.toList do IO.eprintln (← msg.toString)
    throw <| IO.userError "import failed"
  let state ← IO.withStdout (← IO.getStderr) <| IO.processCommands ictx ps (Command.mkState env msgs opts)
  if state.commandState.messages.hasErrors then
    for msg in state.commandState.messages.toList do
      if msg.severity == .error then IO.eprintln (← msg.toString)
    throw <| IO.userError "source elaboration failed"
  let stream := IO.FS.Stream.ofHandle (← IO.FS.Handle.mk syntaxOut .write)
  for cmd in state.commands do
    dump stream cmd
    stream.putStrLn "command"
  stream.flush
  displayCumulativeProfilingTimes
  if cases == "-" then return
  let env := state.commandState.env
  let file ← IO.FS.Handle.mk cases .write
  let (_, stats) ← (state.commandState.infoState.trees.forM (walk env file none)).run {}
  for ((k, handler, registered), count) in stats.counts do
    let owner := env.getModuleIdxFor? handler |>.map (env.header.modules[·]!.module) |>.getD env.mainModule
    let range := declRangeExt.find? (level := .exported) env handler <|> declRangeExt.find? env handler <|> (← builtinDeclRanges.get).find? handler
    IO.println <| (Json.arr #[toJson k.toString, toJson handler.toString, toJson registered, toJson count,
      toJson owner.toString, toJson (range.map (·.range.pos.line))]).compress
  IO.eprintln s!"{mod}: {stats.holes} unfilled InfoTree holes"
