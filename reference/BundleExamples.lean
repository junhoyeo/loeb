/- Appended to Bundle.lean, as Examples.lean is appended to Export.lean. The
   declarations exercise every opcode and the dependency rules. The checks run at
   elaboration time and print nothing unless they fail, so stdout is exactly the
   final `#loeb_bundle`. -/
namespace LoebBundle

open Lean

/-! ## Positive examples -/

theorem trueIntro : True := True.intro

/-- `id` is a definition with one universe parameter. -/
theorem polyId {α : Sort u} (x : α) : id x = x := Eq.refl x

/-- `Eq.trans` is a theorem. -/
theorem eqTrans {α : Sort u} {a b c : α} (h1 : a = b) (h2 : b = c) : a = c := Eq.trans h1 h2

/-- Rewriting uses `Eq.rec` directly. -/
theorem rewrite {α : Sort u} {a b : α} (h : a = b) : b = a := h ▸ Eq.refl a

theorem andSwap (p q : Prop) (h : p ∧ q) : q ∧ p := ⟨h.right, h.left⟩

theorem iffMp (p q : Prop) (h : p ↔ q) (hp : p) : q := h.mp hp

theorem orSwap (p q : Prop) (h : p ∨ q) : q ∨ p := Or.elim h Or.inr Or.inl

theorem exNat : ∃ n : Nat, n = n := ⟨Nat.zero, Eq.refl Nat.zero⟩

/-- `Exists.elim` is a theorem over the builtin `Exists.rec`. -/
theorem exElim : (∃ n : Nat, n = n) → True := fun h => Exists.elim h (fun _ _ => True.intro)

theorem falseElim (p : Prop) (h : False) : p := False.elim h

theorem trueRec (p : Prop) (h : p) (t : True) : p := True.rec (motive := fun _ => p) h t

theorem letTrue : True := let _x : Nat := Nat.zero; True.intro

def typeOne : Type → Type := fun x => x

def maxSort (_α : Sort u) (_β : Sort v) : Sort (max u v) → Sort (max u v) := fun x => x

def imaxSort (_α : Sort u) (_β : Sort v) : Sort (imax u v) → Sort (imax u v) := fun x => x

/- Numerals written in source become `OfNat.ofNat`, whose projection cannot be
   exported, so `rawLit` is built from raw expressions: it is the only way to
   exercise `Nat` literals. -/
open Elab Command in
elab "raw_lit" n:num : command => do
  let n := n.getNat
  let mut succ := Expr.const ``Nat.zero []
  for _ in [0:n] do succ := .app (.const ``Nat.succ []) succ
  let lit := mkLit (.natVal n)
  let nat := Expr.const ``Nat []
  liftCoreM <| addDecl (.thmDecl
    { name := `LoebBundle.rawLit, levelParams := [],
      type := mkApp3 (Expr.const ``Eq [.succ .zero]) nat lit succ,
      value := mkApp2 (Expr.const ``Eq.refl [.succ .zero]) nat lit })

raw_lit 3

def double : Nat → Nat := Nat.rec Nat.zero (fun _n ih => Nat.succ (Nat.succ ih))

theorem doubleZero : LoebBundle.double Nat.zero = Nat.zero := Eq.refl _

/-- Definitions that depend on each other. -/
def chain1 : Nat := Nat.succ Nat.zero
def chain2 : Nat := Nat.succ chain1
theorem chainEq : chain2 = Nat.succ (Nat.succ Nat.zero) := Eq.refl _

/-- A theorem that depends on theorems. -/
theorem andTrue : True ∧ True := ⟨trueIntro, letTrue⟩

/-- Recursion through the builtin recursors. -/
noncomputable def length (α : Type) : List α → Nat :=
  List.rec (motive := fun _ => Nat) Nat.zero (fun _ _xs ih => Nat.succ ih)

theorem lengthCons (α : Type) (a : α) (xs : List α) :
    LoebBundle.length α (a :: xs) = Nat.succ (LoebBundle.length α xs) := Eq.refl _

noncomputable def mapList (α β : Type) (f : α → β) : List α → List β :=
  List.rec (motive := fun _ => List β) List.nil (fun a _xs ih => @List.cons β (f a) ih)

/-- A `match` would bring `Unit` and `PUnit`, so recursion uses the builtin recursor. -/
noncomputable def notBool : Bool → Bool := Bool.rec (motive := fun _ => Bool) Bool.false Bool.true

/-- Declared as `v, u`, but the kernel orders the names `u, v`: `u` is parameter 0. -/
def swap.{v, u} (α : Sort v) (_β : Sort u) : Sort v := α

/-- Two instances of `swap`, whose level for `u` goes first on the wire. -/
def useSwap.{b, a} (α : Sort b) (β : Sort a) : Sort b := swap.{b, 1} (swap.{b, a} α β) Nat

/- The elaborator cannot make universe parameters with numeric limbs. `manyParams` has
   the type `Sort p₀ → Sort p₁ → … → Prop` for its parameters in the declared order, and
   `useMany` instantiates each one with its own explicit level. -/
open Elab Command in
run_cmd do
  let declared := [`x.b, .num `x 10, .str .anonymous "x", .num .anonymous 7, `x.a.z, .num `x 9, `w.z.z]
  let sorts (levels : List Level) (body : Expr) :=
    levels.foldr (fun l e => .forallE `x (.sort l) e .default) body
  let lams (levels : List Level) (body : Expr) :=
    levels.foldr (fun l e => .lam `x (.sort l) e .default) body
  let params := declared.map Level.param
  let explicit := (List.range declared.length).map fun n => (List.range n).foldl (fun l _ => .succ l) Level.zero
  let define (name : Name) (levelParams : List Name) (type value : Expr) :=
    liftCoreM <| addDecl <| .defnDecl { name, levelParams, type, value, hints := .abbrev, safety := .safe }
  define `LoebBundle.manyParams declared (sorts params (.sort .zero)) (lams params (.const ``True []))
  define `LoebBundle.useMany [] (sorts explicit (.sort .zero)) (.const `LoebBundle.manyParams explicit)

/-! ## Rejected examples -/

theorem usesPropext : (True → True) = True := propext (Iff.intro (fun _ => True.intro) (fun _ h => h))

theorem usesChoice (p : Prop) (h : p) : p := Classical.choice ⟨h⟩

theorem usesString : "a" = "a" := Eq.refl "a"

partial def partialLoop : Nat → Nat := partialLoop

unsafe def unsafeId (n : Nat) : Nat := n

opaque secret : Nat := Nat.zero

inductive Color where
  | red
  | green

/-! ## Checks -/

namespace Check
open Elab Command

/-- One decoded block. -/
private structure Block where
  kind : String
  name : String
  arity : Nat
  type : Expr
  value : Expr

private inductive Entry where
  | level (l : Level)
  | term (e : Expr)

private def nat (s : String) : Except String Nat := do
  let some n := s.toNat? | throw s!"not a decimal: {s}"
  return n

/-- A dotted token as a hierarchical name, the way the exporter prints names. -/
private def token (s : String) : Name :=
  s.splitOn "." |>.foldl
    (fun n part => match part.toNat? with
      | some k => n.num k
      | none => n.str part) .anonymous

private def popLevel (stack : Array Entry) : Except String (Level × Array Entry) := do
  let some (.level l) := stack.back? | throw "level expected"
  return (l, stack.pop)

private def popTerm (stack : Array Entry) : Except String (Expr × Array Entry) := do
  let some (.term e) := stack.back? | throw "term expected"
  return (e, stack.pop)

/-- Universe parameters in the order of `param N`. -/
private def ranked (params : List Name) : List Name :=
  params.mergeSort (Loeb.Bundle.nameCmp · · |>.isLE)

/-- Apply one opcode line. `const` names a builtin or an earlier block, with its arity.
    `params` is in rank order. -/
private def step (find : Name → Option ConstantInfo) (blocks : Array Block) (params : List Name) (stack : Array Entry) (line : String) :
    Except String (Array Entry) := do
  match line.splitOn " " with
  | ["zero"] => return stack.push (.level .zero)
  | ["param", n] =>
    let i ← nat n
    let some p := params[i]? | throw s!"param {n}: out of range"
    return stack.push (.level (.param p))
  | ["succ"] => do
    let (l, stack) ← popLevel stack
    return stack.push (.level (.succ l))
  | ["max"] =>
    let (rhs, stack) ← popLevel stack
    let (lhs, stack) ← popLevel stack
    return stack.push (.level (.max lhs rhs))
  | ["imax"] =>
    let (rhs, stack) ← popLevel stack
    let (lhs, stack) ← popLevel stack
    return stack.push (.level (.imax lhs rhs))
  | ["sort"] => do
    let (l, stack) ← popLevel stack
    return stack.push (.term (.sort l))
  | ["var", n] => return stack.push (.term (.bvar (← nat n)))
  | ["app"] =>
    let (arg, stack) ← popTerm stack
    let (fun_, stack) ← popTerm stack
    return stack.push (.term (.app fun_ arg))
  | ["lam"] =>
    let (body, stack) ← popTerm stack
    let (domain, stack) ← popTerm stack
    return stack.push (.term (.lam `x domain body .default))
  | ["pi"] =>
    let (body, stack) ← popTerm stack
    let (domain, stack) ← popTerm stack
    return stack.push (.term (.forallE `x domain body .default))
  | ["let"] =>
    let (body, stack) ← popTerm stack
    let (value, stack) ← popTerm stack
    let (ty, stack) ← popTerm stack
    return stack.push (.term (.letE `x ty value body false))
  | ["const", name, k] =>
    let k ← nat k
    let mut stack := stack
    let mut levels : List Level := []
    for _ in [0:k] do
      let (l, rest) ← popLevel stack
      stack := rest
      levels := l :: levels
    let arity ← match Loeb.Bundle.builtinArity (token name), blocks.find? (·.name == name) with
      | some arity, _ => pure arity
      | none, some block => pure block.arity
      | none, none => throw s!"`const {name}` is neither a builtin nor an earlier block"
    unless arity == k do throw s!"`const {name} {k}`: arity {arity}"
    -- Back from rank order to the declaration order of `Expr.const`.
    if (Loeb.Bundle.builtinArity (token name)).isNone then
      let some info := find (token name) | throw s!"unknown constant `{name}`"
      levels := info.levelParams.map fun p => levels[(ranked info.levelParams).idxOf p]!
    return stack.push (.term (.const (token name) levels))
  | _ => throw s!"unknown opcode `{line}`"

/-- Decode a bundle, enforcing the format: header, blocks, typed stack, whitelist
    arity, dependency-first `const`s, single tokens and the limits. -/
private def decode (find : Name → Option ConstantInfo) (lines : Array String) : Except String (Array Block) := do
  unless lines[0]? == some "loeb 2" do throw "missing `loeb 2` header"
  let mut blocks : Array Block := #[]
  let mut ops := 0
  let mut i := 1
  while i < lines.size do
    let header := lines[i]!
    let (kind, name, arity) ← match header.splitOn " " with
      | ["def", name, arity] => pure ("def", name, arity)
      | ["theorem", name, arity] => pure ("theorem", name, arity)
      | _ => throw s!"bad block header `{header}`"
    let arity ← nat arity
    if arity > 32 then throw s!"`{name}`: arity {arity}"
    if name.isEmpty || name.any Char.isWhitespace then throw s!"bad name `{name}`"
    if blocks.any (·.name == name) then throw s!"duplicate block `{name}`"
    let params := match find (token name) with
      | some info => ranked info.levelParams
      | none => (List.range arity).map (fun i => Name.mkSimple s!"u{i}")
    i := i + 1
    let mut stack : Array Entry := #[]
    let mut count := 0
    while i < lines.size && lines[i]! != "end" do
      stack ← step find blocks params stack lines[i]!
      count := count + 1
      i := i + 1
    unless i < lines.size do throw "missing `end`"
    if count > 4096 then throw s!"`{name}`: {count} opcodes"
    match stack with
      | #[.term type, .term value] => blocks := blocks.push ⟨kind, name, arity, type, value⟩
      | _ => throw s!"`{name}`: the stack must hold exactly the type and the value"
    ops := ops + count
    i := i + 1
  if blocks.size > 256 then throw s!"{blocks.size} blocks"
  if ops > 65536 then throw s!"{ops} opcodes"
  return blocks

/-- What a declaration's expression must decode to: no `mdata`, `Nat` literals as numerals. -/
private partial def expected (e : Expr) : Expr :=
  match e with
  | .mdata _ e => expected e
  | .app f a => .app (expected f) (expected a)
  | .lam _ t b _ => .lam `x (expected t) (expected b) .default
  | .forallE _ t b _ => .forallE `x (expected t) (expected b) .default
  | .letE _ t v b _ => .letE `x (expected t) (expected v) (expected b) false
  | .lit (.natVal n) =>
    (List.range n).foldl (fun e _ => .app (.const ``Nat.succ []) e) (.const ``Nat.zero [])
  | e => e

/-- Every block must decode to its declaration, and the last root must end the bundle. -/
private def checkBundle (env : Environment) (roots : Array Name) (lines : Array String) : CommandElabM Unit := do
  let blocks ← match decode env.find? lines with
    | .error msg => throwError msg
    | .ok blocks => pure blocks
  for block in blocks do
    let some info := env.find? (token block.name) | throwError "unknown block `{block.name}`"
    let (kind, value) ← match info with
      | .defnInfo v => do
        unless v.safety == .safe do throwError "`{block.name}`: unsafe"
        pure ("def", v.value)
      | .thmInfo v => pure ("theorem", v.value)
      | _ => throwError "`{block.name}`: not a definition or theorem"
    unless block.kind == kind && block.arity == info.levelParams.length do
      throwError "`{block.name}`: wrong header `{block.kind} {block.arity}`"
    unless block.type == expected info.type && block.value == expected value do
      throwError "`{block.name}`: the decoded block differs from Lean's declaration"
  let names := blocks.map (·.name)
  unless names.toList.eraseDups.length == names.size do throwError "duplicate blocks"
  unless blocks.back?.map (·.name) == roots.back?.map toString do
    throwError "the last block must be the last root"

/-- A successful export round-trips. -/
private def expectOk (env : Environment) (roots : Array Name) : CommandElabM Unit := do
  match Loeb.Bundle.exportDecls env roots with
  | .error msg => throwError "{roots}: {msg}"
  | .ok lines => checkBundle env roots lines

/-- A failed export names the reason. -/
private def expectError (r : Except String (Array String)) (needle : String) : CommandElabM Unit := do
  match r with
  | .ok lines => throwError "expected failure mentioning `{needle}`, got {lines.size} lines"
  | .error msg => unless msg.contains needle do throwError "expected `{needle}` in `{msg}`"

/-- A definition over `Nat` in a synthetic environment. -/
private def defn (n : Name) (value : Expr) (levelParams : List Name := [])
    (safety : DefinitionSafety := .safe) : ConstantInfo :=
  .defnInfo { name := n, levelParams, type := .const ``Nat [], value, hints := .regular 0, safety }

private def synthetic (decls : List ConstantInfo) (root : Name) : Except String (Array String) :=
  let map : Std.HashMap Name ConstantInfo := decls.foldl (fun m d => m.insert d.name d) ∅
  Loeb.Bundle.exportWith (fun n => map.get? n) #[root]

private def numerals (n : Nat) (e : Expr) : Expr :=
  (List.range n).foldl (fun e _ => .app (.const ``Nat.succ []) e) e

private def numeralsLevel (n : Nat) (l : Level) : Level :=
  (List.range n).foldl (fun l _ => .succ l) l

/-- A full binary application tree with 2^n leaves. -/
private def wide : Nat → Expr → Expr
  | 0, leaf => leaf
  | k + 1, leaf => .app (wide k leaf) (wide k leaf)

/-- Block headers of `lines`. -/
private def headers (lines : Array String) : Array String :=
  lines.filter fun l => l.startsWith "def " || l.startsWith "theorem "

/-- Names in the kernel's order. The last two would change places in UTF-16. -/
private def ascending : List Name :=
  let root := Name.str .anonymous
  [.anonymous, .num .anonymous 2, .str (.num .anonymous 2) "a", .num .anonymous 10, root "", root "B",
   root "a", .num `a 2, .num (.num `a 2) 0, .num `a 10, .num `a (2 ^ 64), `a.B, `a.b, .str (.num `a.b 1) "z", `a.b.c,
   `a.c, `b, `b.a, `u, `u_1, `u_10, `u_2, `v, root "é", root "α", root "α₁", root "ａ", root "𝒰"]

/-- Lean's kernel on the question whether `p` precedes `q`. With `r` after both, and
    `N` the normal form of `R = max p (max (q+1) r)`, `mk_imax p N` is `mk_max p N`, which
    is `N` only if `p` is the left child of `N`, the least of the three. So `imax p R` and
    `R` are equivalent exactly when `p` is the least. They are compared as sorts, without
    a successor around them, because `normalize` moves a successor into `max` but not
    into `imax`. -/
private def kernelLt (env : Environment) (p q : Name) : CommandElabM Bool := do
  let r := Name.mkSimple (String.singleton (Char.ofNat 0x10ffff))
  let rhs : Level := .max (.param p) (.max (.succ (.param q)) (.param r))
  let lhs : Level := .imax (.param p) rhs
  let prop : Expr := .sort .zero
  let predicate : Expr := .forallE `x (.sort lhs) prop .default
  let decl : Declaration := .defnDecl {
    name := `LoebBundle.probe, levelParams := [q, r, p]
    type := .forallE `f predicate (.forallE `x (.sort rhs) prop .default) .default
    value := .lam `f predicate (.lam `x (.sort rhs) (.app (.bvar 1) (.bvar 0)) .default) .default
    hints := .abbrev, safety := .safe }
  match env.toKernelEnv.addDeclCore 0 0 decl none with
  | .ok _ => return true
  | .error (.appTypeMismatch ..) => return false
  | .error e => throwError "probe {p} {q}: {e.toMessageData {}}"

/-- Export `root` and compare the text of the bundle. -/
private def expectLines (env : Environment) (root : Name) (expected : List String) : CommandElabM Unit := do
  match Loeb.Bundle.exportDecl env root with
  | .error msg => throwError msg
  | .ok lines => unless lines.toList == expected do throwError "{root}: {lines}"

run_cmd do
  let env ← getEnv
  -- `nameCmp` is the kernel's order of universe parameters, for every pair in both directions.
  let names := ascending.toArray
  for i in [0:names.size] do
    for j in [0:names.size] do
      let (p, q) := (names[i]!, names[j]!)
      unless Loeb.Bundle.nameCmp p q == compare i j do throwError "nameCmp {p} {q}"
      if i != j then
        unless (← kernelLt env p q) == (i < j) do throwError "Lean's kernel: {p} {q}"
  -- `param N` is a rank, and the levels of `const` follow the ranks of its declaration.
  expectLines env ``useSwap [
    "loeb 2",
    "def LoebBundle.swap 2",
    "param 1", "sort", "param 0", "sort", "param 1", "sort", "pi", "pi",
    "param 1", "sort", "param 0", "sort", "var 1", "lam", "lam",
    "end",
    "def LoebBundle.useSwap 2",
    "param 1", "sort", "param 0", "sort", "param 1", "sort", "pi", "pi",
    "param 1", "sort", "param 0", "sort",
    "zero", "succ", "param 1", "const LoebBundle.swap 2",
    "param 0", "param 1", "const LoebBundle.swap 2", "var 1", "app", "var 0", "app", "app",
    "const Nat 0", "app",
    "lam", "lam",
    "end"]
  -- Ranks: 7, w.z.z, x, x.9, x.10, x.a.z, x.b. Declared: x.b, x.10, x, 7, x.a.z, x.9, w.z.z.
  let sorts (levels : List (List String)) (body close : String) :=
    levels.flatMap (· ++ ["sort"]) ++ body :: levels.map fun _ => close
  let params := [6, 4, 2, 0, 5, 3, 1].map fun n : Nat => [s!"param {n}"]
  let explicit (n : Nat) := "zero" :: List.replicate n "succ"
  let telescope (levels : List (List String)) :=
    levels.flatMap (· ++ ["sort"]) ++ ["zero", "sort"] ++ levels.map fun _ => "pi"
  expectLines env `LoebBundle.useMany <|
    ["loeb 2", "def LoebBundle.manyParams 7"] ++ telescope params ++ sorts params "const True 0" "lam" ++ ["end"]
    ++ ["def LoebBundle.useMany 0"] ++ telescope ((List.range 7).map explicit)
    ++ [3, 6, 2, 5, 1, 4, 0].flatMap explicit ++ ["const LoebBundle.manyParams 7", "end"]
  let positives : Array Name := #[``trueIntro, ``polyId, ``eqTrans, ``rewrite, ``andSwap, ``iffMp, ``orSwap, ``exNat,
    ``exElim, ``falseElim, ``trueRec, ``letTrue, ``typeOne, ``maxSort, ``imaxSort, ``rawLit, ``double, ``doubleZero,
    ``chain1, ``chain2, ``chainEq, ``andTrue, ``length, ``lengthCons, ``mapList, ``notBool,
    ``swap, ``useSwap, `LoebBundle.manyParams, `LoebBundle.useMany]
  -- The whitelist agrees with Lean 4.35.0.
  for (n, k) in [(``Eq, 1), (``Eq.refl, 1), (``Eq.rec, 2), (``And, 0), (``And.intro, 0),
      (``And.left, 0), (``And.right, 0), (``And.rec, 1), (``Exists, 1), (``Exists.intro, 1), (``Exists.rec, 1),
      (``True, 0), (``True.intro, 0), (``True.rec, 1), (``False, 0), (``False.rec, 1), (``Or, 0), (``Or.inl, 0),
      (``Or.inr, 0), (``Or.rec, 0), (``Iff, 0), (``Iff.intro, 0), (``Iff.mp, 0), (``Iff.mpr, 0), (``Iff.rec, 1),
      (``List, 1), (``List.nil, 1), (``List.cons, 1), (``List.rec, 2), (``Nat, 0), (``Nat.zero, 0), (``Nat.succ, 0),
      (``Nat.rec, 1), (``Bool, 0), (``Bool.true, 0), (``Bool.false, 0), (``Bool.rec, 1)] do
    unless Loeb.Bundle.builtinArity n == some k do throwError "whitelist: {n} {k}"
    unless (env.find? n).map (·.levelParams.length) == some k do throwError "Lean: {n} {k}"
  for n in [``id, ``Eq.ndrec, ``Eq.trans, ``Or.elim, ``String, ``OfNat.ofNat] do
    unless Loeb.Bundle.builtinArity n |>.isNone do throwError "not a builtin: {n}"
  -- The wire format, pinned opcode by opcode.
  match Loeb.Bundle.exportDecl env ``trueIntro with
  | .ok lines =>
    unless lines == #["loeb 2", "theorem LoebBundle.trueIntro 0", "const True 0", "const True.intro 0", "end"] do
      throwError "{lines}"
  | .error msg => throwError msg
  expectError (Loeb.Bundle.exportDecls env #[]) "no declaration to export"
  -- Dependencies come first, each once, with the root last.
  match Loeb.Bundle.exportDecl env ``polyId with
  | .ok lines => unless headers lines == #["def id 1", "theorem LoebBundle.polyId 1"] do throwError "{lines}"
  | .error msg => throwError msg
  match Loeb.Bundle.exportDecl env ``lengthCons with
  | .ok lines =>
    unless headers lines == #["def LoebBundle.length 0", "theorem LoebBundle.lengthCons 0"] do throwError "{lines}"
  | .error msg => throwError msg
  for root in positives do expectOk env #[root]
  expectOk env positives
  expectOk env #[``chainEq, ``chain2, ``polyId, ``polyId]
  -- Rejected declarations.
  expectError (Loeb.Bundle.exportDecl env ``usesPropext) "`propext` is an axiom (referenced by `LoebBundle.usesPropext`)"
  expectError (Loeb.Bundle.exportDecl env ``usesChoice) "`Classical.choice` is an axiom"
  expectError (Loeb.Bundle.exportDecl env ``usesString) "`String` belongs to an inductive declaration"
  expectError (Loeb.Bundle.exportDecl env ``partialLoop) "`LoebBundle.partialLoop` is opaque"
  expectError (Loeb.Bundle.exportDecl env ``unsafeId) "`LoebBundle.unsafeId` is an unsafe definition"
  expectError (Loeb.Bundle.exportDecl env ``secret) "`LoebBundle.secret` is opaque"
  expectError (Loeb.Bundle.exportDecl env ``Color) "`LoebBundle.Color` belongs to an inductive declaration"
  expectError (Loeb.Bundle.exportDecl env ``Color.red) "`LoebBundle.Color.red` belongs to an inductive declaration"
  expectError (Loeb.Bundle.exportDecl env ``Color.rec) "`LoebBundle.Color.rec` belongs to an inductive declaration"
  expectError (Loeb.Bundle.exportDecl env (Name.mkSimple "missing")) "unknown declaration `missing`"
  expectError (Loeb.Bundle.exportDecl env ``Nat.zero) "`Nat.zero` is a builtin, nothing to export"
  expectError (Loeb.Bundle.exportDecl env ``Quot) "`Quot` belongs to a quotient declaration"
  -- Synthetic environments reach the remaining refusals.
  expectError (synthetic [defn `a (.const `b []), defn `b (.const `a [])] `a) "dependency cycle: a → b → a"
  expectError (synthetic [defn `a (.const `mystery [])] `a) "unknown declaration `mystery` (referenced by `a`)"
  expectError (synthetic [defn `a (.const ``Nat [.zero])] `a) "`Nat` has 0 universe parameters but is applied to 1"
  expectError (synthetic [defn `a (.bvar 0) ((List.range 33).map fun i => Name.mkSimple s!"u{i}")] `a)
    "`a` has 33 universe parameters, more than 32"
  expectError (synthetic [defn `a (.const `b [.zero, .succ .zero]), defn `b (.bvar 0) [`u]] `a)
    "`b` has 1 universe parameters but is applied to 2"
  expectError (synthetic [defn `a (.sort (.param `u))] `a) "undeclared universe parameter `u`"
  expectError (synthetic [defn `a (.sort (.mvar { name := `m }))] `a) "universe metavariable"
  expectError (synthetic [defn (Name.mkSimple "a b") (.const ``Nat.zero [])] (Name.mkSimple "a b"))
    "declaration name `«a b»` is not a single token without whitespace"
  expectError (synthetic [defn `a (.lit (.strVal "x"))] `a) "string literal"
  expectError (synthetic [defn `a (.fvar (FVarId.mk `x))] `a) "free variable"
  expectError (synthetic [defn `a (.mvar (MVarId.mk `m))] `a) "metavariable"
  expectError (synthetic [defn `a (.proj ``Prod 0 (.bvar 0))] `a) "projection `Prod.0`"
  expectError (synthetic [defn `a (.lit (.natVal 257))] `a) "`Nat` literal 257 exceeds the bound 256"
  unless (synthetic [defn `a (.lit (.natVal 256))] `a).isOk do throwError "literal 256"
  -- Nesting: 510 successors reach 511 levels, one more is refused.
  unless (synthetic [defn `a (numerals 510 (.const ``Nat.zero []))] `a).isOk do throwError "depth 511"
  expectError (synthetic [defn `a (numerals 511 (.const ``Nat.zero []))] `a)
    "`a` nests 512 levels, more than 511"
  expectError (synthetic [defn `a (.sort (numeralsLevel 511 (.param `u))) [`u]] `a)
    "`a` nests 513 levels, more than 511"
  -- Two wide blocks of 4 095 opcodes with long names exceed 2 MiB but no other limit.
  let long := Name.mkSimple (String.ofList (List.replicate 600 'a'))
  let tree := wide 11 (.const long [])
  let find := fun n =>
    if n == `a then some (defn `a tree)
    else if n == `b then some (defn `b tree)
    else if n == long then some (defn long (.const ``Nat.zero []))
    else none
  expectError (Loeb.Bundle.exportWith find #[`a, `b]) "bundle exceeds 2097152 bytes"
  unless (Loeb.Bundle.exportWith find #[`a]).isOk do throwError "one wide block"
  expectError (synthetic [defn `a (.bvar 0) [] .partial] `a) "`a` is a partial definition"
  expectError (synthetic [defn `a (numerals 3000 (.const ``Nat.zero []))] `a) "`a` exceeds 4096 opcodes"
  -- Sixteen blocks of 4 096 opcodes and one more exceed the 65 536 total but no single block.
  let many := ((List.range 16).map fun i : Nat =>
      defn (Name.mkSimple s!"d{i}") (wide 11 (.const (Name.mkSimple s!"d{i + 1}") [])))
    ++ [defn (Name.mkSimple "d16") (wide 11 (.const ``Nat.zero []))]
  expectError (synthetic many (Name.mkSimple "d0")) "bundle exceeds 65536 opcodes"
  expectError (synthetic (List.take 16 many) (Name.mkSimple "d0")) "unknown declaration `d16`"
  let chain := (List.range 300).map fun i : Nat =>
    defn (Name.mkSimple s!"d{i}") (.const (Name.mkSimple s!"d{i + 1}") [])
  expectError (synthetic chain (Name.mkSimple "d0")) "bundle exceeds 256 declarations"
  let full := List.take 255 chain ++ [defn (Name.mkSimple "d255") (.const ``Nat.zero [])]
  match synthetic full (Name.mkSimple "d0") with
  | .ok lines => unless (headers lines).size == 256 && lines.back? == some "end" do throwError "{lines.size}"
  | .error msg => throwError msg

run_cmd do
  -- The command exports every name that it is given.
  let roots := #[``trueIntro, ``polyId, ``eqTrans]
  let names ← Loeb.Bundle.resolveDeclNames (← `(#loeb_bundle $(roots.map mkIdent)*))
  unless names == roots do throwError "{names}"

end Check

/-- error: `propext` is an axiom (referenced by `LoebBundle.usesPropext`) -/
#guard_msgs (error) in
#loeb_bundle LoebBundle.usesPropext

/-- error: unknown declaration `LoebBundle.missing` -/
#guard_msgs (error) in
#loeb_bundle LoebBundle.missing

#loeb_bundle LoebBundle.trueIntro LoebBundle.polyId LoebBundle.eqTrans LoebBundle.rewrite LoebBundle.andSwap
  LoebBundle.iffMp LoebBundle.orSwap LoebBundle.exNat LoebBundle.exElim LoebBundle.falseElim LoebBundle.trueRec
  LoebBundle.letTrue LoebBundle.typeOne LoebBundle.maxSort LoebBundle.imaxSort LoebBundle.rawLit LoebBundle.double
  LoebBundle.doubleZero LoebBundle.chainEq LoebBundle.andTrue LoebBundle.length LoebBundle.lengthCons
  LoebBundle.mapList LoebBundle.notBool LoebBundle.useSwap LoebBundle.useMany

end LoebBundle
