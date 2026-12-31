/-
Löb interchange v2 exporter for Lean 4.35.

`#loeb_bundle DeclName…` prints one bundle as UTF-8 lines, and nothing else:

    loeb 2
    def NAME ARITY      or      theorem NAME ARITY
    <v1 opcodes that leave the type on the stack, then the value>
    end
    ...
    end

Blocks come dependency first: every `const NAME K` names a whitelist builtin or
an earlier block, so a single declaration's block is the last one. `ARITY` is the
declaration's number of universe parameters and `param N` the one whose name has
the 0-based rank `N` in the kernel's name order (`nameCmp`), because the kernel's
level normalization depends on that order. `const NAME K` pops `K` level arguments
and pushes the instantiated constant. The level for parameter 0 is pushed first:
rank order for an earlier block, Lean's declaration order for a builtin. Safe
definitions become `def` blocks, which the importer installs transparently, and
theorems become `theorem` blocks, installed opaquely but checked against their
exported value.

Constants are followed, never unfolded, specialised or dropped, so the bundle also
holds every non-builtin declaration that a type or value mentions, exactly once,
in depth-first order of first mention with the type before the value. Nothing is
printed unless the whole export succeeds. Refused, with a reason naming the
declaration that mentions the offender: axioms (which is how `sorry` appears),
opaque, partial and unsafe definitions, inductive families, constructors and
recursors that are not builtins, quotient declarations, projections, free
variables, metavariables, universe metavariables, string literals, `Nat` literals
above `maxNatLiteral`, names that are not single whitespace-free tokens,
dependency cycles, and bundles beyond the importer's limits: 256 declarations,
65 536 opcodes in total and 4 096 in one declaration, 32 universe parameters,
511 nesting levels, 2 MiB.
`mdata` is erased and `Nat` literals become `Nat.succ` applications over
`Nat.zero`.
-/
import Lean

namespace Loeb.Bundle

open Lean Elab Command

/-- The importer's limits. -/
private def maxDecls := 256
private def maxOps := 65536
private def maxDeclOps := 4096
private def maxArity := 32
/-- Deepest nesting of levels and terms the importer reads; each opcode adds one. -/
private def maxDepth := 511
private def maxBytes := 2097152
/-- A `Nat` literal costs 2n + 1 opcodes and n + 1 levels; this keeps both far below the limits. -/
private def maxNatLiteral := 256

/-- Universe parameter counts of the importer's builtin constants. -/
def builtinArity : Name → Option Nat
  | ``Eq | ``Eq.refl => some 1
  | ``Eq.rec => some 2
  | ``And | ``And.intro | ``And.left | ``And.right | ``Or | ``Or.inl | ``Or.inr | ``Or.rec => some 0
  | ``And.rec | ``Exists.rec | ``True.rec | ``False.rec | ``Iff.rec | ``Nat.rec | ``Bool.rec => some 1
  | ``Exists | ``Exists.intro | ``List | ``List.nil | ``List.cons => some 1
  | ``True | ``True.intro | ``False | ``Iff | ``Iff.intro | ``Iff.mp | ``Iff.mpr => some 0
  | ``List.rec => some 2
  | ``Nat | ``Nat.zero | ``Nat.succ | ``Bool | ``Bool.true | ``Bool.false => some 0
  | _ => none

/-- The limbs of a name, root first. -/
private def limbs : Name → List (Nat ⊕ String)
  | .anonymous => []
  | .num p n => limbs p ++ [.inl n]
  | .str p s => limbs p ++ [.inr s]

/-- `name::cmp_core` in Lean's src/util/name.cpp, the order in which the kernel sorts
    universe parameters. `Name.cmp` differs for names of different depth: it puts `b`
    before `a.b`. `compare` on strings is the bytewise order of the C++ `string_ref`. -/
def nameCmp (a b : Name) : Ordering := go (limbs a) (limbs b)
where
  go : List (Nat ⊕ String) → List (Nat ⊕ String) → Ordering
    | [], [] => .eq
    | [], _ :: _ => .lt
    | _ :: _, [] => .gt
    | .inl m :: as, .inl n :: bs => (compare m n).then (go as bs)
    | .inr s :: as, .inr t :: bs => (compare s t).then (go as bs)
    | .inl _ :: _, .inr _ :: _ => .lt
    | .inr _ :: _, .inl _ :: _ => .gt

private inductive Kind where
  | defn
  | thm

private inductive Status where
  | visiting
  /-- Universe parameters in Lean's declaration order, which `Expr.const` follows. -/
  | done (params : List Name)

private structure State where
  /-- Lookup in the exported environment. -/
  find : Name → Option ConstantInfo
  /-- Completed blocks: a header, its opcodes and `end`. -/
  lines : Array String := #[]
  /-- Opcodes of the declaration being written; its dependencies finish earlier blocks meanwhile. -/
  block : Array String := #[]
  /-- Blocks started so far. -/
  decls : Nat := 0
  /-- Opcodes in all blocks, including the open one. -/
  ops : Nat := 0
  /-- Bytes of the finished text, one LF per line, counting `loeb 2`. -/
  bytes : Nat := 7
  status : Std.HashMap Name Status := ∅
  /-- The declarations being visited, outermost first. -/
  path : Array Name := #[]

/-- Collects wire lines or fails with a reason. -/
abbrev EmitM := EStateM String State

private def emit (line : String) : EmitM Unit := do
  let st ← get
  let current := st.path.back?.getD Name.anonymous
  if st.ops + 1 > maxOps then throw s!"bundle exceeds {maxOps} opcodes"
  if st.block.size + 1 > maxDeclOps then throw s!"`{current}` exceeds {maxDeclOps} opcodes"
  if st.bytes + line.utf8ByteSize + 1 > maxBytes then throw s!"bundle exceeds {maxBytes} bytes"
  set { st with block := st.block.push line, ops := st.ops + 1, bytes := st.bytes + line.utf8ByteSize + 1 }

/-- Opcodes for one level; `params` is in rank order; the result is its nesting depth. -/
private def levelOps (params : List Name) : Level → EmitM Nat
  | .zero => do emit "zero"; return 1
  | .succ l => do
    let d ← levelOps params l
    emit "succ"
    return d + 1
  | .max a b => do
    let da ← levelOps params a
    let db ← levelOps params b
    emit "max"
    return max da db + 1
  | .imax a b => do
    let da ← levelOps params a
    let db ← levelOps params b
    emit "imax"
    return max da db + 1
  | .param p =>
    match params.idxOf? p with
    | some i => do emit s!"param {i}"; return 1
    | none => throw s!"undeclared universe parameter `{p}`"
  | .mvar _ => throw "universe metavariable"

/-- Opcodes for one expression, then its nesting depth; `visit` exports a constant that is
    not a builtin and returns its universe parameters in declaration order. -/
private partial def exprOps (params : List Name) (visit : Name → EmitM (List Name)) : Expr → EmitM Nat
  | .bvar n => do emit s!"var {n}"; return 1
  | .sort l => do
    let d ← levelOps params l
    emit "sort"
    return d + 1
  | .const n ls => do
    let checkArity (arity : Nat) : EmitM Unit :=
      unless ls.length == arity do
        throw s!"`{n}` has {arity} universe parameters but is applied to {ls.length}"
    let ranked ← match builtinArity n with
      | some arity => do checkArity arity; pure ls
      | none => do
        let declared ← visit n
        checkArity declared.length
        pure <| (declared.zip ls).mergeSort (fun a b => nameCmp a.1 b.1 |>.isLE) |>.map (·.2)
    let mut depth := 0
    for l in ranked do depth := max depth (← levelOps params l)
    emit s!"const {n} {ls.length}"
    return depth + 1
  | .app f a => do
    let df ← exprOps params visit f
    let da ← exprOps params visit a
    emit "app"
    return max df da + 1
  | .lam _ t b _ => do
    let dt ← exprOps params visit t
    let db ← exprOps params visit b
    emit "lam"
    return max dt db + 1
  | .forallE _ t b _ => do
    let dt ← exprOps params visit t
    let db ← exprOps params visit b
    emit "pi"
    return max dt db + 1
  | .letE _ t v b _ => do
    let dt ← exprOps params visit t
    let dv ← exprOps params visit v
    let db ← exprOps params visit b
    emit "let"
    return max (max dt dv) db + 1
  | .mdata _ e => exprOps params visit e
  | .lit (.natVal n) => do
    if n > maxNatLiteral then throw s!"`Nat` literal {n} exceeds the bound {maxNatLiteral}"
    for _ in [0:n] do emit "const Nat.succ 0"
    emit "const Nat.zero 0"
    for _ in [0:n] do emit "app"
    return n + 1
  | .lit (.strVal s) => throw s!"string literal \"{s}\""
  | .fvar _ => throw "free variable (the declaration is not closed)"
  | .mvar _ => throw "metavariable"
  | .proj s i _ => throw s!"projection `{s}.{i}`"

/-- Universe parameters, type and value of an exportable declaration. -/
private def declParts : ConstantInfo → EmitM (Kind × List Name × Expr × Expr)
  | .defnInfo v =>
    if v.safety == .unsafe then throw s!"`{v.name}` is an unsafe definition"
    else if v.safety == .partial then throw s!"`{v.name}` is a partial definition"
    else pure (.defn, v.levelParams, v.type, v.value)
  | .thmInfo v => pure (.thm, v.levelParams, v.type, v.value)
  | .axiomInfo v => throw s!"`{v.name}` is an axiom"
  | .opaqueInfo v => throw s!"`{v.name}` is opaque"
  | .quotInfo v => throw s!"`{v.name}` belongs to a quotient declaration"
  | .inductInfo v | .ctorInfo v | .recInfo v =>
    throw s!"`{v.name}` belongs to an inductive declaration"

/-- `n` must print as one nonempty token without whitespace or control characters. -/
private def checkName (n : Name) : EmitM Unit := do
  let s := n.toString
  if n.isAnonymous || s.any fun c => c.val < 33 || c.val == 127 || c.isWhitespace then
    throw s!"declaration name `{s}` is not a single token without whitespace"

private def cycleError (path : Array Name) (n : Name) : String :=
  s!"dependency cycle: {String.intercalate " → " ((path.push n).map toString).toList}"

/-- A constant mentioned by the declaration being visited: its block comes first,
    and a refusal names the declaration that mentions it. -/
private def useConst (visit : Name → EmitM (List Name)) (n : Name) : EmitM (List Name) := do
  let st ← get
  match st.status.get? n with
  | some .visiting => throw (cycleError st.path n)
  | _ =>
    try visit n
    catch msg =>
      let suffix := match st.path.back? with
        | some r => s!" (referenced by `{r}`)"
        | none => ""
      throw (msg ++ suffix)

/-- Append the block for `n` after its dependencies, unless already exported; its universe
    parameters in declaration order. -/
private partial def visitDecl (n : Name) : EmitM (List Name) := do
  let st ← get
  match st.status.get? n with
  | some (.done params) => return params
  | some .visiting => throw (cycleError st.path n)
  | none =>
    let some info := st.find n | throw s!"unknown declaration `{n}`"
    checkName n
    let (kind, params, type, value) ← declParts info
    let arity := List.length params
    let ranked := params.mergeSort (nameCmp · · |>.isLE)
    if arity > maxArity then throw s!"`{n}` has {arity} universe parameters, more than {maxArity}"
    if st.decls + 1 > maxDecls then throw s!"bundle exceeds {maxDecls} declarations"
    let outer := st.block
    set { st with decls := st.decls + 1, status := st.status.insert n .visiting,
                  path := st.path.push n, block := #[] }
    for expression in [type, value] do
      let depth ← exprOps ranked (useConst visitDecl) expression
      if depth > maxDepth then throw s!"`{n}` nests {depth} levels, more than {maxDepth}"
    let st ← get
    let header := match kind with
      | .defn => s!"def {n} {arity}"
      | .thm => s!"theorem {n} {arity}"
    -- The header and `end` lines, each with its LF.
    let frame := header.utf8ByteSize + "end".utf8ByteSize + 2
    if st.bytes + frame > maxBytes then throw s!"bundle exceeds {maxBytes} bytes"
    set { st with lines := (st.lines.push header).append st.block |>.push "end", block := outer,
                  bytes := st.bytes + frame, status := st.status.insert n (.done params),
                  path := st.path.pop }
    return params

/-- Bundle lines for `roots` and their dependency closure, looked up with `find`:
    every block follows the blocks it mentions, and the roots are visited in order. -/
def exportWith (find : Name → Option ConstantInfo) (roots : Array Name) : Except String (Array String) :=
  let program : EmitM Unit := do
    if roots.isEmpty then throw "no declaration to export"
    for root in roots do
      checkName root
      if builtinArity root |>.isSome then throw s!"`{root}` is a builtin, nothing to export"
    for root in roots do discard <| visitDecl root
  match program.run { find } with
  | .ok _ st => .ok (#["loeb 2"].append st.lines)
  | .error msg _ => .error msg

/-- Bundle lines for the declarations `roots` of `env`, their blocks last. -/
def exportDecls (env : Environment) (roots : Array Name) : Except String (Array String) :=
  exportWith env.find? roots

/-- Bundle lines for the theorem or definition `n` of `env`, its block last. -/
def exportDecl (env : Environment) (n : Name) : Except String (Array String) :=
  exportDecls env #[n]

syntax (name := loebBundle) "#loeb_bundle " ident+ : command

/-- Each `DeclName` resolved against the current namespace and `open` declarations. -/
private def resolveDeclNames (stx : Syntax) : CommandElabM (Array Name) := do
  let env ← getEnv
  stx[1].getArgs.mapM fun arg => do
    let declName := arg.getId
    let found := (← resolveGlobalName declName).filterMap fun (n, projs) =>
      if projs.isEmpty && env.contains n then some n else none
    match found with
    | [] => throwError "unknown declaration `{declName}`"
    | [n] => return n
    | _ => throwError "ambiguous declaration `{declName}`: {String.intercalate ", " (found.map toString)}"

/-- Print the declarations in the loeb interchange v2 wire format (see the module comment). -/
@[command_elab loebBundle] def loebBundleElab : CommandElab := fun stx => do
  let names ← resolveDeclNames stx
  match exportDecls (← getEnv) names with
  | .error msg => throwError msg
  | .ok lines => for line in lines do IO.println line

end Loeb.Bundle
