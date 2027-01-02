import Lean

/-! Differential oracle for Lean 4.35.0. See harness.md for the JSONL protocol. -/
open Lean

namespace Harness

def nameParts (n : Name) : Array Json :=
  match n with
  | .anonymous => #[]
  | .str p s => (nameParts p).push (.str s)
  | .num p i => (nameParts p).push (toJson i)

def names (ns : List Name) := toJson (ns.map nameParts)

def binder : BinderInfo → String
  | .default => "default" | .implicit => "implicit"
  | .strictImplicit => "strictImplicit" | .instImplicit => "instImplicit"

structure Arena where
  exprs : ExprStructMap Nat := {}
  levels : Std.HashMap Level Nat := {}
  nodes : Array Json := #[]

abbrev Emit := StateT Arena (Except String)

def emit (fields : Array Json) : Emit Nat := do
  let i := (← get).nodes.size
  modify fun a => { a with nodes := a.nodes.push (.arr fields) }
  return i

partial def level (l : Level) : Emit Nat := do
  if let some i := (← get).levels[l]? then return i
  let row : Array Json ← match l with
    | .zero => pure #["zero"]
    | .succ v => pure #["succ", toJson (← level v)]
    | .max x y => pure #["max", toJson (← level x), toJson (← level y)]
    | .imax x y => pure #["imax", toJson (← level x), toJson (← level y)]
    | .param n => pure #["param", .arr (nameParts n)]
    | .mvar _ => throw "unassigned universe metavariable"
  let i ← emit row
  modify fun a => { a with levels := a.levels.insert l i }
  return i

partial def expr (e : Expr) : Emit Nat := do
  if let some i := (← get).exprs[(⟨e⟩ : ExprStructEq)]? then return i
  let row : Array Json ← match e with
    | .sort l => pure #["sort", toJson (← level l)]
    | .bvar i => pure #["bvar", toJson i]
    | .const n ls => pure #["const", .arr (nameParts n), toJson (← ls.mapM level)]
    | .app f x => pure #["app", toJson (← expr f), toJson (← expr x)]
    | .lam n d b bi => pure #["lam", .arr (nameParts n), binder bi, toJson (← expr d), toJson (← expr b)]
    | .forallE n d b bi => pure #["pi", .arr (nameParts n), binder bi, toJson (← expr d), toJson (← expr b)]
    | .letE n d v b nd => pure #["let", .arr (nameParts n), toJson (← expr d), toJson (← expr v), toJson (← expr b), toJson nd]
    | .proj n i x => pure #["proj", .arr (nameParts n), toJson i, toJson (← expr x)]
    | .lit (.natVal i) => pure #["nat", toJson i]
    | .lit (.strVal s) => pure #["str", .str s]
    | .mdata _ b => return ← expr b
    | .fvar _ | .mvar _ => throw "open expression"
  let i ← emit row
  modify fun a => { a with exprs := a.exprs.insert e i }
  return i

def describe (c : ConstantInfo) : Emit Json := do
  let t ← expr c.type
  let v ← (c.value? true).mapM expr
  let info : Array Json ← match c with
    | .axiomInfo a => pure #["axiom", toJson a.isUnsafe]
    | .thmInfo _ => pure #["theorem"]
    | .opaqueInfo a => pure #["opaque", toJson a.isUnsafe]
    | .defnInfo a =>
      let hint : Json := match a.hints with
        | .opaque => "opaque" | .abbrev => "abbrev" | .regular h => toJson h.toNat
      pure #["def", .str (reprStr a.safety), hint]
    | .quotInfo a => pure #["quot", .str (match a.kind with
        | .type => "type" | .ctor => "ctor" | .lift => "lift" | .ind => "ind")]
    | .ctorInfo a => pure #["ctor", .arr (nameParts a.induct), toJson a.cidx, toJson a.numParams,
        toJson a.numFields, toJson a.isUnsafe]
    | .inductInfo a => pure #["induct", names a.all, names a.ctors, toJson a.numParams,
        toJson a.numIndices, toJson a.numNested, toJson a.isRec, toJson a.isUnsafe, toJson a.isReflexive]
    | .recInfo a =>
      let rules ← a.rules.mapM fun r => do pure <| Json.arr #[.arr (nameParts r.ctor), toJson r.nfields, toJson (← expr r.rhs)]
      pure #["rec", names a.all, toJson a.numParams, toJson a.numIndices, toJson a.numMotives,
        toJson a.numMinors, toJson a.k, toJson a.isUnsafe, toJson rules]
  return Json.mkObj [("name", toJson c.name), ("id", .arr (nameParts c.name)), ("params", names c.levelParams),
    ("meta", .arr info), ("type", toJson t), ("value", toJson v), ("nodes", .arr (← get).nodes)]

def dump (cs : Array ConstantInfo) : IO Unit := do
  let out ← IO.getStdout
  for c in cs.qsort (fun a b => Name.lt a.name b.name) do
    match (describe c).run' {} with
    | .ok j => out.putStrLn j.compress
    | .error err => throw <| IO.userError s!"{c.name}: {err}"

/-- The `leanOptions` of a package that change terms. Mathlib's are in its lakefile.lean. -/
def packageOptions (mod : Name) : Options :=
  if mod.getRoot == `Mathlib then
    ({} : Options).setBool `autoImplicit false |>.set `maxSynthPendingDepth 3
  else {}

unsafe def fileEnv (path : String) (moduleName? : Option String) : IO Environment := do
  let src := System.FilePath.mk path
  let mod ← match moduleName? with
    | some n => pure n.toName
    | none => do
      let roots := (← getSrcSearchPath) ++ [← IO.currentDir, src.parent.getD "."]
      let some n ← searchModuleNameOfFileName src roots | throw <| IO.userError "no module root"
      pure n
  let some env ← IO.withStdout (← IO.getStderr) <|
      Elab.runFrontend (← IO.FS.readFile src) (packageOptions mod) path mod
    | throw <| IO.userError s!"Lean rejected {path}"
  return env

def moduleConstants (mod : String) : IO (Array ConstantInfo) := do
  let path ← findOLean mod.toName
  let (data, _) ← readModuleData path
  if !data.isModule then return data.constants
  let parts ← readModuleDataParts #[path, OLeanLevel.server.adjustFileName path,
    OLeanLevel.private.adjustFileName path]
  let some part := parts.back? | throw <| IO.userError "missing private module data"
  return part.1.constants

def readName (j : Json) : Except String Name := do
  let mut n := Name.anonymous
  for limb in ← j.getArr? do
    n ← match limb with
      | .str s => pure (n.str s)
      | i => pure (n.num (← i.getNat?))
  return n

def readBinder (j : Json) : Except String BinderInfo := do
  match ← j.getStr? with
  | "default" => pure .default | "implicit" => pure .implicit
  | "strictImplicit" => pure .strictImplicit | "instImplicit" => pure .instImplicit
  | _ => throw "unknown binder info"

inductive Cell where
  | level (l : Level)
  | expr (e : Expr)

def decodeRoot (j : Json) (field : String) : Except String Expr := do
  let rows ← (← j.getObjVal? "nodes").getArr?
  let mut cells : Array Cell := #[]
  let lookup (cs : Array Cell) (v : Json) := do
    let some x := cs[← v.getNat?]? | throw "unknown node"
    pure x
  for r in rows do
    let a := r.getArrVal?
    let l (v : Json) : Except String Level := do
      let .level val ← lookup cells v | throw "expected level"
      pure val
    let e (i : Nat) : Except String Expr := do
      let .expr val ← lookup cells (← a i) | throw "expected expr"
      pure val
    let n (i : Nat) : Except String Name := do readName (← a i)
    let c ← match ← (← a 0).getStr? with
      | "zero" => pure <| Cell.level .zero
      | "succ" => pure <| .level (.succ (← l (← a 1)))
      | "max" => pure <| .level (.max (← l (← a 1)) (← l (← a 2)))
      | "imax" => pure <| .level (.imax (← l (← a 1)) (← l (← a 2)))
      | "param" => pure <| .level (.param (← n 1))
      | "sort" => pure <| .expr (.sort (← l (← a 1)))
      | "bvar" => pure <| .expr (.bvar (← (← a 1).getNat?))
      | "const" => pure <| .expr (.const (← n 1) (← (← (← a 2).getArr?).toList.mapM l))
      | "app" => pure <| .expr (.app (← e 1) (← e 2))
      | "lam" => pure <| .expr (.lam (← n 1) (← e 3) (← e 4) (← readBinder (← a 2)))
      | "pi" => pure <| .expr (.forallE (← n 1) (← e 3) (← e 4) (← readBinder (← a 2)))
      | "let" => pure <| .expr (.letE (← n 1) (← e 2) (← e 3) (← e 4) (← (← a 5).getBool?))
      | "proj" => pure <| .expr (.proj (← n 1) (← (← a 2).getNat?) (← e 3))
      | "nat" => pure <| .expr (.lit (.natVal (← (← a 1).getNat?)))
      | "str" => pure <| .expr (.lit (.strVal (← (← a 1).getStr?)))
      | k => throw s!"unknown node kind {k}"
    cells := cells.push c
  let .expr v ← lookup cells (← j.getObjVal? field) | throw s!"expected expression in {field}"
  return v

/-- Recheck with the original type. Only original direct local dependencies may occur:
a later theorem (or the very theorem under test) cannot supply its own proof. -/
def recheck (env : Environment) (j : Json) : Except String Unit := do
  let n ← readName (← j.getObjVal? "id")
  let some c := env.find? n | throw "no reference declaration"
  let v ← decodeRoot j "value"
  let deps := c.getUsedConstantsAsSet
  for d in v.getUsedConstants do
    if d == n || d == `sorryAx || (!env.isImportedConst d && !deps.contains d) then
      throw s!"unavailable local dependency or sorry: {d}"
  let fresh := Name.str n "_harnessCheck"
  let decl ← match c with
    | .thmInfo a => pure <| Declaration.thmDecl { a with name := fresh, value := v }
    | .defnInfo a => pure <| Declaration.defnDecl { a with name := fresh, value := v }
    | .opaqueInfo a => pure <| Declaration.opaqueDecl { a with name := fresh, value := v }
    | _ => throw "declaration has no value"
  match env.addDeclCore 10000000 10000 decl none (doCheck := true) with
  | .ok _ => pure ()
  | .error _ => throw "Lean kernel rejected candidate value"

def kernelIssue (err : Kernel.Exception) : String :=
  match err with
  | .appTypeMismatch .. | .exprTypeMismatch .. | .letTypeMismatch .. | .funExpected ..
  | .typeExpected .. | .invalidProj .. => "ill-typed"
  | .unknownConstant .. => "unknown constant"
  | _ => "check error"

def usedImplicitBinders (e : Expr) : IO (List Name) := do
  let result ← IO.mkRef ({} : NameSet)
  e.forEach fun t => do
    if let .forallE n _ body bi := t then
      if (bi == .implicit || bi == .strictImplicit) && body.hasLooseBVar 0 then
        result.modify (·.insert n)
  return (← result.get).toList

/-- Compare closed declaration types, aligning universe binders by position, never
by the spelling of their names. Do not turn a kernel exception into a negative verdict. -/
def compareType (env : Environment) (j : Json) : IO Json := do
  let n ← IO.ofExcept <| readName (← IO.ofExcept <| j.getObjVal? "id")
  let some c := env.find? n | throw <| IO.userError s!"no declaration {n}"
  let a ← IO.ofExcept <| decodeRoot j "type"
  let ps ← IO.ofExcept <| (← IO.ofExcept <| (← IO.ofExcept <| j.getObjVal? "params").getArr?).toList.mapM readName
  let candidateBinders ← usedImplicitBinders a
  let referenceBinders ← usedImplicitBinders c.type
  let result (status reason : String) := Json.mkObj [
    ("kernel", .str status), ("detail", .str reason), ("id", .arr (nameParts n)),
    ("reference_type_constants", names c.type.getUsedConstants.toList),
    ("candidate_type_constants", names a.getUsedConstants.toList),
    ("candidate_implicit", names candidateBinders), ("reference_implicit", names referenceBinders)]
  if ps.eraseDups != ps || (collectLevelParams {} a).params.any (!ps.contains ·) then
    return result "invalid" "malformed universe parameter list"
  let levels := c.levelParams.map Level.param
  let a := if ps.length == levels.length then a.instantiateLevelParams ps levels else a
  -- isDefEq alone assumes well-typed inputs. Check the candidate, including that
  -- it denotes a type, before asking about conversion.
  match Kernel.check env {} a with
  | .error err => return result (kernelIssue err) (← (err.toMessageData {}).toString)
  | .ok ty =>
    match Kernel.whnf env {} ty with
    | .error err => return result (kernelIssue err) (← (err.toMessageData {}).toString)
    | .ok (.sort _) => pure ()
    | .ok _ => return result "invalid" "candidate expression is not a type"
  if ps.length != levels.length then
    return result "different signature" s!"universe arity: candidate {ps.length}, reference {levels.length}"
  match Kernel.isDefEq env {} a c.type with
  | .ok true => return result "equal" ""
  | .ok false => return result "unequal" ""
  | .error err => return result (kernelIssue err) (← (err.toMessageData {}).toString)

/-- Compute command origins and term evidence from the same source elaboration. -/
unsafe def survey (path mod : String) : IO Unit := do
  let ictx := Parser.mkInputContext (← IO.FS.readFile path) path
  let opts := (packageOptions mod.toName).setBool `Elab.async true
  let (header, ps, msgs) ← Parser.parseHeader ictx
  let (base, msgs) ← Elab.processHeader header opts msgs ictx (mainModule := mod.toName)
  let s ← IO.withStdout (← IO.getStderr) <|
    Elab.IO.processCommandsIncrementally ictx ps (Elab.Command.mkState base msgs opts) none
  if s.commandState.messages.hasErrors then
    for msg in s.commandState.messages.toList do
      if msg.severity == .error then IO.eprintln (← msg.toString)
    throw <| IO.userError "Lean rejected the source"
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
    IO.println <| (Json.mkObj [("origin", toJson true), ("start", toJson start), ("end", toJson stop),
      ("names", toJson groups[i]!.qsort)]).compress
  dump <| s.commandState.env.toKernelEnv.constants.foldStage2 (fun cs _ c => cs.push c) #[]

end Harness

unsafe def main (args : List String) : IO Unit := do
  enableInitializersExecution
  initSearchPath (← findSysroot)
  match args with
  | ["--survey", path, mod] => Harness.survey path mod
  | "--counts" :: mods =>
    for mod in mods do
      IO.println <| (Json.mkObj [("module", toJson mod),
        ("count", toJson (← Harness.moduleConstants mod).size)]).compress
  | ["--types", path, mod, candidates] =>
    let env ← Harness.fileEnv path (some mod)
    for line in (← IO.FS.readFile candidates).splitOn "\n" do
      unless line.isEmpty do
        let j ← IO.ofExcept (Json.parse line)
        IO.println (← Harness.compareType env j).compress
  | ["--check", path, mod, candidates] =>
    let env ← Harness.fileEnv path (some mod)
    for line in (← IO.FS.readFile candidates).splitOn "\n" do
      unless line.isEmpty do
        let j ← IO.ofExcept (Json.parse line)
        let check := Harness.recheck env j
        IO.println <| (Json.mkObj [("id", ← IO.ofExcept (j.getObjVal? "id")),
          ("accepted", toJson check.isOk), ("reason", (match check with | .ok _ => Json.null | .error e => .str e))]).compress
  | [arg] | [arg, _] =>
    if arg.endsWith ".lean" then
      let env ← Harness.fileEnv arg args[1]?
      Harness.dump <| env.toKernelEnv.constants.foldStage2 (fun cs _ c => cs.push c) #[]
    else Harness.dump (← Harness.moduleConstants arg)
  | _ => throw <| IO.userError "usage: DumpEnv.lean FILE.lean [MODULE] | MODULE"
