import Lean

/-! Measure actual tactic handlers and macro expansions under named declaration contexts.
TermInfo and TacticInfo identify the handler that actually ran. -/
open Lean Elab

structure Uses where
  declarations : NameSet := {}
  tactics : NameSet := {}
  extensions : NameSet := {}
  handwritten : NameSet := {}
  macros : NameSet := {}
  handlers : NameMap Nat := {}
  macroHandlers : NameMap Nat := {}
  syntaxKinds : NameMap Nat := {}
  holes : Nat := 0

def inc (m : NameMap Nat) (n : Name) := m.insert n (m.find? n |>.getD 0 |>.succ)

def macroUse (env : Environment) (s : Uses) (p k handler : Name) : Uses := Id.run do
  unless (macroAttribute.getEntries env k).any (·.declName == handler) do return s
  -- AuxDef.lean gives generated macro_rules/notation a single "_aux_" name limb.
  -- A generated rule may have an arbitrary Lean RHS, so do not claim it is declarative.
  let generated := handler.components.any fun n => (n.toString (escape := false)).startsWith "_aux_"
  return { s with
    macroHandlers := inc s.macroHandlers handler
    handwritten := if generated then s.handwritten else s.handwritten.insert p }

partial def visit (env : Environment) (parent : Option Name) (tree : InfoTree) : StateM Uses Unit := do
  match tree with
  | .context (.parentDeclCtx n) t =>
    let localDecl := env.toKernelEnv.constants.map₂.contains n
    if localDecl then modify fun s => { s with declarations := s.declarations.insert n }
    visit env (if localDecl then some n else parent) t
  | .context _ t => visit env parent t
  | .hole _ => modify fun s => { s with holes := s.holes + 1 }
  | .node i cs =>
    if let some p := parent then
      match i with
      | .ofTacticInfo t =>
        modify fun s => macroUse env s p t.stx.getKind t.elaborator
        -- The elaborator field can also name a macro or a synthetic tacticSequence.
        if (Tactic.tacticElabAttribute.getEntries env t.stx.getKind).any (·.declName == t.elaborator) then
          let mod := env.getModuleIdxFor? t.elaborator |>.map (env.header.modules[·]!.module)
          let external := mod.any fun n => n.getRoot == `Mathlib || n.getRoot == `Batteries || n.getRoot == `Aesop
          modify fun s => { s with
            tactics := s.tactics.insert p
            handlers := inc s.handlers t.elaborator
            extensions := if external then s.extensions.insert p else s.extensions }
      | .ofTermInfo t => modify fun s => macroUse env s p t.stx.getKind t.elaborator
      | .ofMacroExpansionInfo m => modify fun s => { s with
          macros := s.macros.insert p
          syntaxKinds := inc s.syntaxKinds m.stx.getKind }
      | _ => pure ()
    for c in cs do visit env parent c

/-- The `leanOptions` of a package that change terms. Keep in step with DumpEnv.lean. -/
def packageOptions (mod : Name) : Options :=
  if mod.getRoot == `Mathlib then
    ({} : Options).setBool `autoImplicit false |>.set `maxSynthPendingDepth 3
  else {}

unsafe def main (args : List String) : IO Unit := do
  let [path, mod] := args | throw <| IO.userError "usage: ProfileUses.lean FILE MODULE"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let ictx := Parser.mkInputContext (← IO.FS.readFile path) path
  let opts := (packageOptions mod.toName).setBool `Elab.async true
  let (header, ps, msgs) ← Parser.parseHeader ictx
  let (env, msgs) ← processHeader header opts msgs ictx (mainModule := mod.toName)
  let s ← IO.withStdout (← IO.getStderr) <| IO.processCommands ictx ps (Command.mkState env msgs opts)
  if s.commandState.messages.hasErrors then
    for m in s.commandState.messages.toList do
      if m.severity == .error then IO.eprintln (← m.toString)
    throw <| IO.userError "source elaboration failed"
  let env := s.commandState.env
  let trees := s.commandState.infoState.trees
  let u := ((trees.forM (visit env none)) : StateM Uses Unit).run {} |>.2
  let histogram (m : NameMap Nat) := Json.mkObj (m.toList.map fun (n, v) => (toString n, toJson v))
  IO.println <| (Json.mkObj [("constants", toJson env.toKernelEnv.constants.map₂.toList.length),
    ("contexts", toJson u.declarations.toList.length), ("tactics", toJson u.tactics.toList.length),
    ("extensions", toJson u.extensions.toList.length), ("macros", toJson u.macros.toList.length),
    ("tactic_or_macro", toJson (u.tactics ++ u.macros).toList.length),
    ("known_code", toJson (u.tactics ++ u.handwritten).toList.length),
    ("holes", toJson u.holes), ("macro_handlers", histogram u.macroHandlers), ("handlers", histogram u.handlers), ("syntax_kinds", histogram u.syntaxKinds)]).compress
