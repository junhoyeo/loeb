import Lean

/-!
The answers of the kernel of Lean 4.35.0 that `kernel/safety_tests.blood` expects of Löb's.

    elan run leanprover/lean4:v4.35.0 lean bench/safety/Safety.lean

Each case is a list of declarations: Lean's kernel must accept all of them, or all but the last.
The script fails when an answer differs.
-/

open Lean

namespace Script

def prop : Expr := .sort .zero
def type : Expr := .sort (.succ .zero)
def false' : Expr := .const ``False []
def c (n : Name) : Expr := .const n []

def ax (n : Name) (type : Expr) (isUnsafe := false) : Declaration :=
  .axiomDecl { name := n, levelParams := [], type, isUnsafe }
def defVal (n : Name) (type value : Expr) (safety : DefinitionSafety) : DefinitionVal :=
  { name := n, levelParams := [], type, value, hints := .opaque, safety, all := [n] }
def defn (n : Name) (type value : Expr) (safety : DefinitionSafety := .safe) : Declaration :=
  .defnDecl (defVal n type value safety)
def thm (n : Name) (type value : Expr) : Declaration :=
  .thmDecl { name := n, levelParams := [], type, value, all := [n] }
def opq (n : Name) (type value : Expr) (isUnsafe := false) : Declaration :=
  .opaqueDecl { name := n, levelParams := [], type, value, isUnsafe, all := [n] }
def ind (n : Name) (type : Expr) (ctors : List (Name × Expr)) (isUnsafe := false) (nparams := 0) : Declaration :=
  .inductDecl [] nparams [{ name := n, type, ctors := ctors.map fun (n, t) => { name := n, type := t } }] isUnsafe

/-- `none` when the kernel accepts all declarations, else the number of the first it refuses. -/
def firstRefused (env : Kernel.Environment) (ds : List Declaration) : Option Nat := Id.run do
  let mut env := env
  let mut i := 0
  for d in ds do
    match env.addDeclCore 0 0 d none with
    | .ok e => env := e
    | .error _ => return some i
    i := i + 1
  return none

def accepted (what : String) (ds : List Declaration) : CoreM Unit := do
  if let some i := firstRefused (← getEnv).toKernelEnv ds then
    throwError "{what}: Lean refuses declaration {i}"

def refused (what : String) (ds : List Declaration) : CoreM Unit := do
  let r := firstRefused (← getEnv).toKernelEnv ds
  unless r == some (ds.length - 1) do throwError "{what}: Lean's first refusal is {r}"

/-! The safety of a declaration and of its check. -/

/-- `unsafe axiom any : ∀ p : Prop, p` and `unsafe def bad : False := any False`. -/
def bad : List Declaration :=
  [ax `any (.forallE `p prop (.bvar 0) .default) true, defn `bad false' (.app (c `any) false') .unsafe]
def part : List Declaration := [defn `part type prop .partial]

#eval do
  accepted "an unsafe definition of False" bad
  refused "a theorem that uses it" (bad ++ [thm `t false' (c `bad)])
  refused "a definition that uses it" (bad ++ [defn `d false' (c `bad)])
  refused "an opaque declaration that uses it" (bad ++ [opq `o false' (c `bad)])
  refused "an unsafe opaque declaration that uses it" (bad ++ [opq `o false' (c `bad) true])
  refused "a partial definition that uses it" (bad ++ [defn `d false' (c `bad) .partial])
  accepted "an unsafe definition that uses it" (bad ++ [defn `d false' (c `bad) .unsafe])
  accepted "an unsafe opaque declaration" [opq `o type prop true]
  accepted "the type of an unsafe axiom" [defn `u type prop .unsafe, ax `a (c `u) true]
  refused "the type of a safe axiom" [defn `u type prop .unsafe, ax `a (c `u)]
  accepted "a partial definition" part
  refused "a definition that uses it" (part ++ [defn `d type (c `part)])
  refused "a single partial definition that uses it" (part ++ [defn `d type (c `part) .partial])
  accepted "an unsafe definition that uses it" (part ++ [defn `d type (c `part) .unsafe])
  refused "a field of an unsafe type" [defn `u type prop .unsafe,
    ind `I type [(`I.mk, .forallE `x (c `u) (c `I) .default)]]

/-! Definitions that use themselves or each other. -/

def block (ds : List DefinitionVal) : Declaration := .mutualDefnDecl ds
def nat : Expr := .const ``Nat []
def natFn : Expr := .forallE `n nat nat .default
/-- `fun n => f n` -/
def call (f : Name) : Expr := .lam `n nat (.app (c f) (.bvar 0)) .default

#eval do
  let loop : List Declaration := [defn `loop false' (c `loop) .unsafe]
  accepted "an unsafe definition that uses itself" loop
  refused "a theorem that uses it" (loop ++ [thm `t false' (c `loop)])
  refused "a definition that uses itself" [defn `loop false' (c `loop)]
  refused "a single partial definition that uses itself" [defn `loop false' (c `loop) .partial]
  accepted "a partial block of one definition" [block [defVal `f natFn (call `f) .partial]]
  let two (s s' : DefinitionSafety) := block [defVal `f natFn (call `g) s, defVal `g natFn (call `f) s']
  accepted "a partial block" [two .partial .partial]
  accepted "an unsafe block" [two .unsafe .unsafe]
  refused "a safe block" [two .safe .safe]
  refused "a safe block without a cycle" [block [defVal `d type prop .safe]]
  refused "a block with mixed safety" [two .partial .unsafe]
  refused "a block with mixed safety" [two .unsafe .partial]
  refused "a block with a safe member" [two .partial .safe]
  refused "an empty block" [block []]
  refused "a block with the same name twice" [block [defVal `f type prop .partial, defVal `f type prop .partial]]
  refused "a safe definition that uses a partial block" [two .partial .partial, defn `d natFn (c `f)]
  accepted "a partial block that uses a partial one" [two .partial .partial, block [defVal `d natFn (c `f) .partial]]
  refused "a partial block that uses an unsafe definition" (bad ++ [block [defVal `d false' (c `bad) .partial]])
  refused "a wrong value" [block [defVal `f natFn (call `g) .partial, defVal `g natFn prop .partial]]
  -- The value of `x` needs that `T` unfolds to `Prop`.
  let unfold (value : Expr) := block [defVal `T type value .partial,
    defVal `x type (.letE `z (c `T) (c ``True) prop false) .partial]
  accepted "a value that needs the value of another member" [unfold prop]
  refused "the same with another value" [unfold nat]
  refused "a header that needs the header before it" [block [defVal `T type prop .partial, defVal `x (c `T) (c ``True) .partial]]

/-! Unsafe inductive types. -/

def fn (a b : Expr) : Expr := .forallE `x a b .default
/-- `inductive D : Type | mk : (D → False) → D` -/
def negative (isUnsafe : Bool) : Declaration := ind `D type [(`D.mk, fn (fn (c `D) false') (c `D))] isUnsafe
/-- `inductive Box (α : Type) : Type | mk : field → Box α`, where `α` is variable 0 of `field`. -/
def box (field : Expr) : Declaration :=
  ind `Box (fn type type) [(`Box.mk, .forallE `α type (fn field (.app (c `Box) (.bvar 1))) .default)] true 1
/-- `inductive T : Type | mk : Box T → T` -/
def nested (isUnsafe : Bool) : Declaration := ind `T type [(`T.mk, fn (.app (c `Box) (c `T)) (c `T))] isUnsafe
/-- `let x := n; True.intro` after `ds`: a value of a type that does not mention `n`. -/
def hidden (ds : List Declaration) (n : Name) : CoreM Expr := do
  let mut env := (← getEnv).toKernelEnv
  for d in ds do
    match env.addDeclCore 0 0 d none with
    | .ok e => env := e
    | .error _ => throwError "a declaration before {n} is refused"
  let some i := env.find? n | throwError "no {n}"
  let us := i.levelParams.map fun _ => Level.zero
  return .letE `x (i.instantiateTypeLevelParams us) (.const n us) (c ``True.intro) false

#eval do
  let d := negative true
  refused "a negative type" [negative false]
  accepted "an unsafe negative type" [d]
  refused "a definition that uses the type" [d, defn `d type (c `D)]
  for n in [`D, `D.mk, `D.rec] do
    refused s!"a theorem that uses {n}" [d, thm `t (c ``True) (← hidden [d] n)]
    accepted s!"an unsafe definition that uses {n}" [d, defn `t (c ``True) (← hidden [d] n) .unsafe]
  refused "a partial definition that uses the type" [d, defn `d type (c `D) .partial]
  accepted "an unsafe definition that uses the type" [d, defn `d type (c `D) .unsafe]
  refused "a field in a larger universe" [ind `I type [(`I.mk, fn type (c `I))] true]
  refused "a constructor of another type" [ind `I type [(`I.mk, false')] true]
  for field in [Expr.bvar 0, fn (.bvar 0) false'] do
    refused "a type nested in an unsafe one" [box field, nested false]
    accepted "an unsafe type nested in an unsafe one" [box field, nested true]
    let ds := [box field, nested true]
    refused "a theorem that uses the second recursor" (ds ++ [thm `t (c ``True) (← hidden ds `T.rec_1)])
    accepted "an unsafe definition that uses it" (ds ++ [defn `t (c ``True) (← hidden ds `T.rec_1) .unsafe])
