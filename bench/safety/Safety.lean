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
