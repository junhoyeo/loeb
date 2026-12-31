/-
Loeb interchange v1 exporter for Lean 4.35.

`#loeb_export DeclName` prints one closed theorem or definition as a UTF-8
postfix stack program, one opcode per line, and nothing else:

    loeb 1
    name DECL.NAME
    <opcodes that leave the type on the stack, then the value>
    end

Levels and terms share one typed stack. `zero` and `param N` push levels, where
`N` is the 0-based rank of the universe parameter's name among the parameters of
the declaration, in the kernel's name order (`nameCmp`). It is not the position in
`Foo.{v, u}`: the kernel's level normalization depends on the order of the names.
`succ` pops one level; `max` and `imax` pop `rhs` then `lhs`; `sort` pops a level
and pushes `Sort`. `var N` pushes de Bruijn variable `N`. `app` pops `arg` then
`fun`; `lam` and `pi` pop `body` then `domain`; `let` pops `body`, `value`, `ty`.
At `end` the stack is exactly `[type, value]`.

Only `bvar`, `sort`, `app`, `lam`, `forallE` (printed as `pi`) and `letE` are
exported; `mdata` is erased. Binder names and annotations are not part of the
wire format. Constants (which is how axioms and `sorry` appear), free variables,
metavariables, literals and projections are refused, as are axioms, opaque,
unsafe and partial definitions and inductive-family declarations.
Nothing is printed unless the whole export succeeds.
-/
import Lean

namespace Loeb.Export

open Lean Elab Command

/-- Collects wire lines or fails with a reason. -/
abbrev EmitM := EStateM String (Array String)

private def emit (line : String) : EmitM Unit := modify (·.push line)

private def unsupported (what : String) : EmitM Unit := throw s!"unsupported: {what}"

/-- The limbs of a name, root first. -/
private def limbs : Name → List (Nat ⊕ String)
  | .anonymous => []
  | .num p n => limbs p ++ [.inl n]
  | .str p s => limbs p ++ [.inr s]

/-- `name::cmp_core` in Lean's src/util/name.cpp, the order in which the kernel sorts
    universe parameters. `Name.cmp` differs for names of different depth: it puts `b`
    before `a.b`. `compare` on strings is the bytewise order of the C++ `string_ref`. -/
private def nameCmp (a b : Name) : Ordering := go (limbs a) (limbs b)
where
  go : List (Nat ⊕ String) → List (Nat ⊕ String) → Ordering
    | [], [] => .eq
    | [], _ :: _ => .lt
    | _ :: _, [] => .gt
    | .inl m :: as, .inl n :: bs => (compare m n).then (go as bs)
    | .inr s :: as, .inr t :: bs => (compare s t).then (go as bs)
    | .inl _ :: _, .inr _ :: _ => .lt
    | .inr _ :: _, .inl _ :: _ => .gt

/-- Opcodes for one level; `params` is in rank order. -/
private def levelOps (params : List Name) : Level → EmitM Unit
  | .zero => emit "zero"
  | .succ l => do levelOps params l; emit "succ"
  | .max a b => do levelOps params a; levelOps params b; emit "max"
  | .imax a b => do levelOps params a; levelOps params b; emit "imax"
  | .param n =>
    match params.idxOf? n with
    | some i => emit s!"param {i}"
    | none => throw s!"undeclared universe parameter `{n}`"
  | .mvar _ => unsupported "universe metavariable"

private partial def exprOps (params : List Name) : Expr → EmitM Unit
  | .bvar n => emit s!"var {n}"
  | .sort l => do levelOps params l; emit "sort"
  | .app f a => do exprOps params f; exprOps params a; emit "app"
  | .lam _ t b _ => do exprOps params t; exprOps params b; emit "lam"
  | .forallE _ t b _ => do exprOps params t; exprOps params b; emit "pi"
  | .letE _ t v b _ => do exprOps params t; exprOps params v; exprOps params b; emit "let"
  | .mdata _ e => exprOps params e
  | .const n _ => unsupported s!"constant `{n}` (axioms and `sorry` are constants)"
  | .fvar _ => unsupported "free variable (the declaration is not closed)"
  | .mvar _ => unsupported "metavariable"
  | .lit l => unsupported s!"literal `{repr l}`"
  | .proj n i _ => unsupported s!"projection `{n}.{i}`"

/-- Universe parameters, type and value of an exportable declaration. -/
private def declParts : ConstantInfo → Except String (List Name × Expr × Expr)
  | .defnInfo v =>
    if v.safety == .unsafe then .error s!"`{v.name}` is an unsafe definition"
    else if v.safety == .partial then .error s!"`{v.name}` is a partial definition"
    else .ok (v.levelParams, v.type, v.value)
  | .thmInfo v => .ok (v.levelParams, v.type, v.value)
  | .axiomInfo v => .error s!"`{v.name}` is an axiom"
  | .opaqueInfo v => .error s!"`{v.name}` is opaque"
  | .quotInfo v | .inductInfo v | .ctorInfo v | .recInfo v =>
    .error s!"`{v.name}` belongs to an inductive declaration"

/-- Wire lines for one theorem or definition. -/
def exportConstantInfo (info : ConstantInfo) : Except String (Array String) := do
  let segmentOK := fun (s : String) => match s.toList with
    | [] => false
    | c :: cs => (c.isAlpha || c == '_') && cs.all (fun x => x.isAlphanum || x == '_')
  unless (info.name.toString.splitOn ".").all segmentOK do
    throw s!"declaration name `{info.name}` is not a dotted ASCII identifier"
  let (levelParams, type, value) ← declParts info
  let ranked := levelParams.mergeSort (nameCmp · · |>.isLE)
  let program : EmitM (Array String) := do
    emit "loeb 1"
    emit s!"name {info.name}"
    exprOps ranked type
    exprOps ranked value
    emit "end"
    get
  match program.run #[] with
  | .ok lines _ =>
    if lines.size > 1024 + 3 || lines.foldl (fun n s => n + s.utf8ByteSize + 1) 0 > 65536 then
      throw "declaration exceeds Loeb v1 importer limits"
    .ok lines
  | .error msg _ => .error msg

/-- Wire lines for the theorem or definition with the exact name `declName`. -/
def exportDecl (env : Environment) (declName : Name) : Except String (Array String) := do
  let some info := env.find? declName | throw s!"unknown declaration `{declName}`"
  exportConstantInfo info

syntax (name := loebExport) "#loeb_export " ident : command

/-- `DeclName` resolved against the current namespace and `open` declarations. -/
private def resolveDeclName (declName : Name) : CommandElabM Name := do
  let env ← getEnv
  let found := (← resolveGlobalName declName).filterMap fun (n, projs) =>
    if projs.isEmpty && env.contains n then some n else none
  match found with
  | [] => throwError "unknown declaration `{declName}`"
  | [n] => return n
  | _ => throwError "ambiguous declaration `{declName}`: {String.intercalate ", " (found.map toString)}"

/-- Print `DeclName` in the loeb interchange v1 wire format (see the module comment). -/
@[command_elab loebExport] def loebExportElab : CommandElab := fun stx => do
  let declName ← resolveDeclName (stx[1].getId)
  match exportDecl (← getEnv) declName with
  | .error msg => throwError msg
  | .ok lines => for line in lines do IO.println line

end Loeb.Export
