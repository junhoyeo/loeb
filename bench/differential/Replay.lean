import Lean

/-!
Differential replay harness for Löb proof bundles.

Turns each bundle into `Lean.Declaration`s and feeds them, block by block, to the real
Lean 4 kernel through `Kernel.Environment.addDeclCore` (no elaborator, no global state).
Every bundle starts from the same base environment, so one process handles hundreds of
bundles. For each it prints one compact JSON object:

    {"path":"…","verdict":"accepted"|"rejected"|"malformed","error":"…","ms":N}

`rejected` carries the kernel exception text; `malformed` means the stream broke the
bundle grammar or the importer's structural rules. The manifest, one bundle path per
line, is `$LOEB_MANIFEST` (default `manifest.txt`). Run with
`elan run leanprover/lean4:v4.35.0 lean --run Replay.lean`.
For the recorded primitive-name cases, set `LOEB_REAL_NAMES=1` and use a manifest
of only those cases. That mode installs the builtin inductives from Lean before
adding the bundle under its written names.
-/

namespace Loeb.Replay

open Lean

/-- Builtin constants a bundle may name without defining them: token, Lean name, universe parameter count. -/
def builtins : List (String × Name × Nat) :=
  [ ("Eq", ``Eq, 1), ("Eq.refl", ``Eq.refl, 1), ("Eq.rec", ``Eq.rec, 2)
  , ("And", ``And, 0), ("And.intro", ``And.intro, 0), ("And.left", ``And.left, 0), ("And.right", ``And.right, 0)
  , ("And.rec", ``And.rec, 1), ("Or", ``Or, 0), ("Or.inl", ``Or.inl, 0), ("Or.inr", ``Or.inr, 0), ("Or.rec", ``Or.rec, 0)
  , ("Exists", ``Exists, 1), ("Exists.intro", ``Exists.intro, 1), ("Exists.rec", ``Exists.rec, 1)
  , ("True", ``True, 0), ("True.intro", ``True.intro, 0), ("True.rec", ``True.rec, 1)
  , ("False", ``False, 0), ("False.rec", ``False.rec, 1)
  , ("Iff", ``Iff, 0), ("Iff.intro", ``Iff.intro, 0), ("Iff.mp", ``Iff.mp, 0), ("Iff.mpr", ``Iff.mpr, 0), ("Iff.rec", ``Iff.rec, 1)
  , ("List", ``List, 1), ("List.nil", ``List.nil, 1), ("List.cons", ``List.cons, 1), ("List.rec", ``List.rec, 2)
  , ("Nat", ``Nat, 0), ("Nat.zero", ``Nat.zero, 0), ("Nat.succ", ``Nat.succ, 0), ("Nat.rec", ``Nat.rec, 1)
  , ("Bool", ``Bool, 0), ("Bool.true", ``Bool.true, 0), ("Bool.false", ``Bool.false, 0), ("Bool.rec", ``Bool.rec, 1) ]

/-- One `def NAME ARITY` or `theorem NAME ARITY` block. -/
structure Block where
  kind : String
  name : String
  arity : Nat
  ops : Array String
  deriving Inhabited

inductive Outcome where
  | accepted
  | rejected (msg : String)
  | malformed (msg : String)

/-- A decimal operand as the importer reads it: digits only, no sign, prefix or leading zero. -/
def parseOperand (s : String) : Option Nat :=
  if s.isEmpty || (s.length > 1 && s.front == '0') then none
  else if s.all fun c => '0' ≤ c && c ≤ '9' then s.toNat?
  else none

/-- A name must be one nonempty token without whitespace or control characters. -/
def checkName (s : String) : Except String Unit :=
  if s.isEmpty || s.any fun c => c.toNat < 33 || c.toNat == 127 || c.isWhitespace then
    .error s!"name `{s}` is not a single token"
  else .ok ()

/-- Split a bundle into its blocks, accepting only the `loeb 2` grammar. -/
def parseBundle (text : String) : Except String (Array Block) := do
  let mut lines := text.splitOn "\n" |>.map (fun s => if s.back? == some '\r' then s.dropEnd 1 |>.toString else s)
  if lines.getLast? == some "" then lines := lines.dropLast
  if lines.isEmpty || lines.head! != "loeb 2" then throw "missing `loeb 2` header"
  let mut blocks : Array Block := #[]
  let mut i := 1
  while i < lines.length do
    let header := lines[i]!.splitOn " "
    if header.length != 3 then throw s!"line {i + 1}: malformed block header"
    if header.head! != "def" && header.head! != "theorem" then throw s!"line {i + 1}: unknown block kind"
    checkName header[1]!
    let some arity := parseOperand header[2]! | throw s!"line {i + 1}: malformed arity"
    if arity > 32 then throw s!"block `{header[1]!}` has more than 32 universe parameters"
    i := i + 1
    let start := i
    while i < lines.length && lines[i]! != "end" do
      if lines[i]!.isEmpty then throw s!"line {i + 1}: empty line"
      i := i + 1
    if i == lines.length then throw s!"block `{header[1]!}`: missing `end`"
    if i - start > 4096 then throw s!"block `{header[1]!}`: more than 4096 opcodes"
    blocks := blocks.push { kind := header.head!, name := header[1]!, arity, ops := lines.extract start i |>.toArray }
    i := i + 1
  if blocks.isEmpty then throw "no blocks"
  if blocks.size > 256 then throw "more than 256 blocks"
  if (blocks.map (·.ops.size)).sum > 65536 then throw "more than 65536 opcodes"
  let names := blocks.map (·.name)
  if names.toList.eraseDups.length != names.size then throw "duplicate block name"
  for b in blocks do
    if builtins.any fun (tok, _, _) => tok == b.name then throw s!"block `{b.name}` shadows a builtin"
  return blocks

inductive Entry where
  | lvl : Level → Entry
  | term : Expr → Entry

structure Ctx where
  /-- Blocks already added: their tokens map to fresh names, with their universe parameter counts. -/
  names : Std.HashMap String (Name × Nat) := {}
  arity : Nat := 0

abbrev Step := Except String

def pop (stack : Array Entry) : Step (Entry × Array Entry) :=
  match stack.back? with
  | some e => .ok (e, stack.pop)
  | none => .error "stack underflow"

def popLevel (stack : Array Entry) : Step (Level × Array Entry) := do
  let (e, s) ← pop stack
  match e with | .lvl l => return (l, s) | .term _ => throw "expected a level"

def popTerm (stack : Array Entry) : Step (Expr × Array Entry) := do
  let (e, s) ← pop stack
  match e with | .term t => return (t, s) | .lvl _ => throw "expected a term"

/-- Lean's `normalize` sorts parameters with `name::cmp`, and `param N` is the N-th name in that
order. Numeric components compare as numbers; as strings, `u10` would sort before `u2`. -/
def levelParam (n : Nat) : Name := .num (.mkSimple "u") n

/-- `const NAME K`: an earlier block under its fresh name, or a builtin; `K` must be its arity. -/
def resolveConst (ctx : Ctx) (name : String) (k : Nat) : Step Name :=
  match ctx.names[name]? with
  | some (n, arity) =>
    if arity != k then throw s!"`{name}` takes {arity} levels, not {k}" else return n
  | none =>
    match builtins.find? fun (tok, _, _) => tok == name with
    | some (_, n, arity) =>
      if arity != k then throw s!"`{name}` takes {arity} levels, not {k}" else return n
    | none => throw s!"unknown constant `{name}`"

/-- Apply one opcode line to the stack. -/
def step (ctx : Ctx) (stack : Array Entry) (line : String) : Step (Array Entry) :=
  match line with
  | "zero" => .ok (stack.push (.lvl .zero))
  | "succ" => do let (l, s) ← popLevel stack; return s.push (.lvl (.succ l))
  | "max" => do let (rhs, s1) ← popLevel stack; let (lhs, s2) ← popLevel s1; return s2.push (.lvl (.max lhs rhs))
  | "imax" => do let (rhs, s1) ← popLevel stack; let (lhs, s2) ← popLevel s1; return s2.push (.lvl (.imax lhs rhs))
  | "sort" => do let (l, s) ← popLevel stack; return s.push (.term (.sort l))
  | "app" => do let (arg, s1) ← popTerm stack; let (f, s2) ← popTerm s1; return s2.push (.term (.app f arg))
  | "lam" => do let (b, s1) ← popTerm stack; let (t, s2) ← popTerm s1; return s2.push (.term (.lam `x t b .default))
  | "pi" => do let (b, s1) ← popTerm stack; let (t, s2) ← popTerm s1; return s2.push (.term (.forallE `x t b .default))
  | "let" =>
    do let (b, s1) ← popTerm stack; let (v, s2) ← popTerm s1; let (t, s3) ← popTerm s2
       return s3.push (.term (.letE `x t v b false))
  | _ =>
    if let some n := (line.dropPrefix? "var ").map (·.toString) then do
      let some n := parseOperand n | throw s!"malformed `{line}`"
      return stack.push (.term (.bvar n))
    else if let some n := (line.dropPrefix? "param ").map (·.toString) then do
      let some n := parseOperand n | throw s!"malformed `{line}`"
      if n ≥ ctx.arity then throw s!"`{line}` outside {ctx.arity} universe parameters"
      return stack.push (.lvl (.param (levelParam n)))
    else if let some rest := (line.dropPrefix? "const ").map (·.toString) then do
      let parts := rest.splitOn " "
      if parts.length != 2 then throw s!"malformed `{line}`"
      let some k := parseOperand parts.tail!.head! | throw s!"malformed `{line}`"
      let name ← resolveConst ctx parts.head! k
      let mut s := stack
      let mut levels : List Level := []
      for _ in [0:k] do
        let (l, s') ← popLevel s
        s := s'
        levels := l :: levels
      return s.push (.term (.const name levels))
    else throw s!"unknown opcode `{line}`"

/-- The `[type, value]` a block must leave on the stack. -/
def finalPair (b : Block) (stack : Array Entry) : Step (Expr × Expr) :=
  match stack.toList with
  | [.term ty, .term val] => .ok (ty, val)
  | _ => .error s!"block `{b.name}` ends with {stack.size} entries, not [type, value]"

/-- Run a block's opcodes and turn the final `[type, value]` into a declaration under a fresh name. -/
def buildDecl (realNames : Bool) (ctx : Ctx) (b : Block) : Step (Name × Declaration) := do
  let mut stack : Array Entry := #[]
  for line in b.ops do
    stack ← step { ctx with arity := b.arity } stack line
  let (ty, val) ← finalPair b stack
  let name := if realNames then b.name.toName else Name.mkSimple ("loeb:" ++ b.name)
  let params := (List.range b.arity).map levelParam
  let decl : Declaration :=
    if b.kind == "def" then
      .defnDecl { name, levelParams := params, type := ty, value := val, hints := .abbrev, safety := .safe }
    else
      .thmDecl { name, levelParams := params, type := ty, value := val }
  return (name, decl)

/-- Replay one bundle from `base`: every block is added to the growing environment; the first failure wins. -/
def replay (base : Kernel.Environment) (text : String) (realNames : Bool := false) : IO Outcome := do
  match parseBundle text with
  | .error msg => return .malformed msg
  | .ok blocks => go base {} 0 blocks
where
  go (env : Kernel.Environment) (names : Std.HashMap String (Name × Nat)) (i : Nat) (blocks : Array Block) : IO Outcome := do
    if i < blocks.size then
      let b := blocks[i]!
      match buildDecl realNames { names, arity := b.arity } b with
      | .error msg => return .malformed msg
      | .ok (name, decl) =>
        match env.addDeclCore 0 0 decl none with
        | .ok env' => go env' (names.insert b.name (name, b.arity)) (i + 1) blocks
        | .error e => return .rejected (← (e.toMessageData {}).toString)
    else return .accepted

/-- Copy a builtin inductive from Lean, without installing ordinary Init definitions. -/
def installBuiltinInductive (source env : Kernel.Environment) (name : Name) : IO Kernel.Environment := do
  let some (.inductInfo info) := source.find? name
    | throw (IO.userError s!"missing builtin inductive {name}")
  let constructors ← info.ctors.mapM fun c => do
    let some (.ctorInfo ci) := source.find? c
      | throw (IO.userError s!"missing builtin constructor {c}")
    pure { name := ci.name, type := ci.type : Constructor }
  let decl := Declaration.inductDecl info.levelParams info.numParams
    [{ name, type := info.type, ctors := constructors }] false
  match env.addDeclCore 0 0 decl none with
  | .ok env' => return env'
  | .error e => throw (IO.userError (← (e.toMessageData {}).toString))

def realNameBase (source : Kernel.Environment) : IO Kernel.Environment := do
  let env ← mkEmptyEnvironment
  [``Eq, ``Nat, ``Bool, ``And, ``Or, ``Exists, ``True, ``False, ``Iff, ``List].foldlM
    (installBuiltinInductive source) env.toKernelEnv

def jsonString (s : String) : String :=
  let esc := s.foldl (fun out c =>
    if c == '"' then out ++ "\\\""
    else if c == '\\' then out ++ "\\\\"
    else if c == '\n' then out ++ "\\n"
    else if c == '\r' then out ++ "\\r"
    else if c == '\t' then out ++ "\\t"
    else if c.toNat < 32 then out ++ "\\u00" ++ (if c.toNat < 16 then "0" else "") ++ String.ofList (Nat.toDigits 16 c.toNat)
    else out.push c) ""
  "\"" ++ esc ++ "\""

def truncate (n : Nat) (s : String) : String :=
  if s.length ≤ n then s else (s.take n).toString ++ "…"

def jsonLine (path : String) (r : Outcome) (ms : Nat) : String :=
  let head := "{\"path\":" ++ jsonString path ++ ",\"verdict\":"
  let tail := ",\"ms\":" ++ toString ms ++ "}"
  match r with
  | .accepted => head ++ "\"accepted\"" ++ tail
  | .rejected msg => head ++ "\"rejected\",\"error\":" ++ jsonString (truncate 500 msg) ++ tail
  | .malformed msg => head ++ "\"malformed\",\"error\":" ++ jsonString (truncate 500 msg) ++ tail

end Loeb.Replay

open Loeb.Replay

/-- Read the manifest and replay every bundle from one base environment, one JSON line each. -/
def main : IO UInt32 := do
  let manifest := (← IO.getEnv "LOEB_MANIFEST") |>.getD "manifest.txt"
  let source := (← Lean.importModules #[{ module := `Lean }] {}).toKernelEnv
  let realNames := (← IO.getEnv "LOEB_REAL_NAMES") == some "1"
  let base ← if realNames then realNameBase source else pure source
  for (_, n, arity) in builtins do
    unless (source.find? n).map (·.levelParams.length) == some arity do
      (← IO.getStderr).putStrLn s!"builtin {n}: universe parameter count differs from the whitelist"
      return 2
  let out ← IO.getStdout
  for path in (← IO.FS.readFile manifest).splitOn "\n" |>.filter (!·.isEmpty) do
    let text ← IO.FS.readFile path
    let start ← IO.monoMsNow
    let r ← replay base text realNames
    out.putStrLn (jsonLine path r ((← IO.monoMsNow) - start))
    out.flush
  return 0
