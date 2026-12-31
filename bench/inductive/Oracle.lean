import Lean

/-!
The answers of the real Lean kernel for `inductive` declarations. `oracle.py`, next to this file,
runs it and writes the answers to `kernel/inductive_oracle_tests.blood`.

For each case the output has a line `case NAME`, then the declarations that the case needs, in
order, then the case. All tokens are separated by one space.

    axiom NAME ARITY TYPE
    def NAME ARITY TYPE VALUE
    begin ARITY NPARAMS NTYPES (NAME TYPE)*
    finish ELIM_RANK (NCTORS (NAME TYPE)*)*                      one count for each type
    type NAME NINDICES NNESTED IS_REC IS_REFLEXIVE
    ctor NAME INDUCT CIDX NFIELDS
    rec NAME ARITY NINDICES NMOTIVES NMINORS K TYPE NRULES (CTOR NFIELDS RHS)*
    reject MESSAGE                                               instead of the last three

Terms are in prefix notation: `S L` sort, `V I` variable, `C NAME N L*` constant with `N` levels,
`A F X` application, `L D B` lambda, `P D B` product, `T TYPE VALUE BODY` let and
`J TYPE INDEX VALUE` projection. Levels are one token: `0`, `S` succ, `M` max, `I` imax, and `a`,
`b`, .. for the parameters 0, 1, ... The number of a parameter is the rank of its name in the
order of the kernel, and the levels of a constant are in that order.
-/

namespace Cases

mutual
inductive Even : Nat → Prop
  | zero : Even Nat.zero
  | succ (n : Nat) : Odd n → Even (Nat.succ n)
inductive Odd : Nat → Prop
  | succ (n : Nat) : Even n → Odd (Nat.succ n)
end

mutual
inductive Tree (α : Type u) : Type u
  | node : α → Forest α → Tree α
inductive Forest (α : Type u) : Type u
  | nil : Forest α
  | cons : Tree α → Forest α → Forest α
end

inductive Nested | node : List Nested → Nested
inductive Rose (α : Type u) : Type u | node : α → List (Rose α) → Rose α
inductive RoseU.{u_1} (α : Type u_1) : Type u_1 | node : α → List (RoseU α) → RoseU α
inductive RoseV.{v} (α : Type v) : Type v | node : α → List (RoseV α) → RoseV α
inductive TwoLists | mk : List TwoLists → Option TwoLists → List TwoLists → TwoLists
inductive ListOfPairs | mk : List (Prod ListOfPairs Nat) → ListOfPairs
inductive InMutual | mk : Tree InMutual → InMutual
inductive ReflexiveNested | mk : (Nat → List ReflexiveNested) → ReflexiveNested
inductive W | sup : (Nat → W) → W
inductive WType.{u, v} (α : Type u) (β : α → Type v) : Type (max u v)
  | sup (a : α) (f : β a → WType α β) : WType α β
inductive Vect (α : Type u) : Nat → Type u
  | nil : Vect α Nat.zero
  | cons (n : Nat) (a : α) (v : Vect α n) : Vect α (Nat.succ n)
inductive NestedVect | mk (n : Nat) : Vect NestedVect n → NestedVect
inductive NestedExists : Nat → Prop
  | mk : Exists (fun n => NestedExists n) → NestedExists Nat.zero
inductive NestedAnd (p : Prop) : Prop | mk : And (NestedAnd p) p → NestedAnd p
mutual
inductive NestedLeft (α : Type) : Type | mk : List (NestedRight α) → NestedLeft α
inductive NestedRight (α : Type) : Type | mk : α → Option (NestedLeft α) → NestedRight α
end
inductive TwoInProp : Prop | left | right
inductive RecInProp : Prop | mk : RecInProp → RecInProp
inductive FieldInIndex (α : Type u) : α → Prop | mk (a : α) : FieldInIndex α a
inductive FieldHidden (α : Type u) : Prop | mk (a : α) : FieldHidden α
inductive ProofField (p : Prop) : Prop | mk (h : p) : ProofField p
inductive SortMax.{v, u} (α : Sort u) (β : Sort v) : Sort (max 1 u v) | mk (a : α) (b : β) : SortMax α β
inductive Unsorted.{w, u, u_1} (α : Type w) (β : Type u) (γ : Type u_1) : Type (max w u u_1)
  | mk (a : α) (b : β) (c : γ) : Unsorted α β γ
structure Dependent.{u, v} (α : Type u) (β : α → Type v) : Type (max u v) where
  fst : α
  snd : β fst
  third : Eq fst fst
def Pred.{u} (α : Type u) : Type u := α → Prop
inductive ByDef.{u} (α : Type u) (p : Pred α) : Pred α | mk (a : α) (h : p a) : ByDef α p a
def Arrow (α β : Type) : Type := α → β
inductive FieldByDef | mk (f : Arrow Nat FieldByDef) (n : Nat) : FieldByDef
inductive WithLet | mk (n : Nat) (h : let m := Nat.succ n; Eq m m) (t : WithLet) : WithLet
inductive Annotated.{u} (α : outParam (Type u)) : Type u
  | mk (n : optParam Nat Nat.zero) (a : α) (x : Annotated α) : Annotated α
inductive ProjIndex : Nat → Type | mk (p : Prod Nat Nat) : ProjIndex p.1

end Cases

namespace Loeb.Inductive

open Lean

def positive : List Name :=
  [ ``Nat, ``Bool, ``List, ``Eq, ``HEq, ``Acc, ``And, ``Or, ``Iff, ``Exists, ``False, ``True, ``PUnit
  , ``PEmpty, ``Prod, ``PProd, ``Sigma, ``PSigma, ``Subtype, ``Decidable, ``Option, ``Sum, ``PSum
  , ``Except, ``WellFounded, ``Nonempty, ``Inhabited, ``ULift, ``PLift, ``Nat.le
  , ``Cases.Even, ``Cases.Tree, ``Cases.Nested, ``Cases.Rose, ``Cases.RoseU, ``Cases.RoseV
  , ``Cases.TwoLists, ``Cases.ListOfPairs, ``Cases.InMutual, ``Cases.ReflexiveNested, ``Cases.W
  , ``Cases.WType, ``Cases.Vect, ``Cases.NestedVect, ``Cases.NestedExists, ``Cases.NestedAnd
  , ``Cases.NestedLeft, ``Cases.TwoInProp, ``Cases.RecInProp, ``Cases.FieldInIndex
  , ``Cases.FieldHidden, ``Cases.ProofField, ``Cases.SortMax, ``Cases.Unsorted
  , ``Cases.Dependent, ``Cases.ByDef, ``Cases.FieldByDef, ``Cases.WithLet, ``Cases.Annotated
  , ``Cases.ProjIndex ]

/-! ## Declarations that no elaborator writes -/

/-- A hand-written declaration. -/
structure Hand where
  name : String
  lparams : List Name := []
  nparams : Nat := 0
  types : List InductiveType
  deriving Inhabited

def type0 : Expr := .sort (.succ .zero)
def type1 : Expr := .sort (.succ (.succ .zero))
def prop : Expr := .sort .zero
def nat : Expr := .const ``Nat []
def T : Expr := .const `T []
def U : Expr := .const `U []
def pi (d b : Expr) : Expr := .forallE `x d b .default
def lam (d b : Expr) : Expr := .lam `x d b .default
def v (i : Nat) : Expr := .bvar i
def list (l : Level) (α : Expr) : Expr := .app (.const ``List [l]) α
def eq (l : Level) (α a b : Expr) : Expr := mkAppN (.const ``Eq [l]) #[α, a, b]
def one (type : Expr) (ctors : List (Name × Expr)) : List InductiveType :=
  [{ name := `T, type, ctors := ctors.map fun (name, type) => { name, type } }]
def two (type : Expr) (ctors : List (Name × Expr)) (type' : Expr) (ctors' : List (Name × Expr)) : List InductiveType :=
  one type ctors ++ [{ name := `U, type := type', ctors := ctors'.map fun (name, type) => { name, type } }]

/-- Both accepted and rejected declarations; the kernel says which. -/
def hands : List Hand :=
  [ { name := "negative", types := one type0 [(`T.mk, pi (pi T nat) T)] }
  , { name := "negative-result", types := one type0 [(`T.mk, pi (pi T T) T)] }
  , { name := "double-negative", types := one type0 [(`T.mk, pi (pi (pi T nat) nat) T)] }
  , { name := "negative-in-other-type", types := two type0 [(`T.mk, pi U T)] type0 [(`U.mk, pi (pi T nat) U)] }
  , { name := "field-type0-in-type0", types := one type0 [(`T.mk, pi type0 T)] }
  , { name := "field-type0-in-type1", types := one type1 [(`T.mk, pi type0 T)] }
  , { name := "field-type0-in-prop", types := one prop [(`T.mk, pi type0 T)] }
  , { name := "field-in-param-universe", lparams := [`u], types := one (.sort (.succ (.param `u)))
        [(`T.mk, pi (.sort (.param `u)) (.const `T [.param `u]))] }
  , { name := "field-in-max-universe", lparams := [`v, `u], types := one (.sort (.max (.succ (.param `u)) (.param `v)))
        [(`T.mk, pi (.sort (.param `u)) (.const `T [.param `v, .param `u]))] }
  , { name := "field-in-imax-universe", lparams := [`u], types := one (.sort (.imax (.succ .zero) (.succ (.param `u))))
        [(`T.mk, pi (.const ``PUnit [.imax (.succ .zero) (.succ (.param `u))]) (.const `T [.param `u]))] }
  , { name := "returns-other-type", types := one type0 [(`T.mk, pi nat nat)] }
  , { name := "returns-other-type-of-block", types := two type0 [(`T.mk, U)] type0 [] }
  , { name := "returns-reducible", types := one type0 [(`T.mk, .app (lam type0 (v 0)) T)] }
  , { name := "result-under-let", types := one type0 [(`T.mk, .letE `x type0 nat T false)] }
  , { name := "returns-wrong-parameter", nparams := 1, types := one (pi type0 type0) [(`T.mk, pi type0 (.app T nat))] }
  , { name := "field-at-wrong-parameter", nparams := 1,
      types := one (pi type0 type0) [(`T.mk, pi type0 (pi (.app T nat) (.app T (v 1))))] }
  , { name := "erased-wrong-parameter", nparams := 1,
      types := one (pi type0 type0)
        [(`T.mk, pi type0 (pi (.app (lam type0 nat) (.app T nat)) (.app T (v 1))))] }
  , { name := "unapplied-type", nparams := 1, types := one (pi type0 type0)
        [(`T.mk, pi type0 (pi (.app (lam (pi type0 type0) nat) T) (.app T (v 1))))] }
  , { name := "wrong-parameter-type", nparams := 1, types := one (pi type0 type0) [(`T.mk, pi type1 (.app T (v 0)))] }
  , { name := "parameter-type-by-reduction", nparams := 1,
      types := one (pi nat type0) [(`T.mk, pi (.app (lam type0 (v 0)) nat) (.app T (v 0)))] }
  , { name := "parameter-missing-in-constructor", nparams := 1, types := one (pi nat type0) [(`T.mk, .app T (.const ``Nat.zero []))] }
  , { name := "parameter-as-index", types := one (pi nat type0) [(`T.mk, pi nat (.app T (v 0)))] }
  , { name := "index-mentions-type", types := one (pi type0 type0) [(`T.mk, .app T (.app T nat))] }
  , { name := "field-index-mentions-type", types := one (pi type0 type0) [(`T.mk, pi (.app T (.app T nat)) (.app T nat))] }
  , { name := "type-is-not-a-sort", types := one nat [] }
  , { name := "type-is-ill-typed", types := one (.app nat nat) [] }
  , { name := "type-by-reduction", types := one (.app (lam type1 (v 0)) type0) [(`T.mk, T)] }
  , { name := "parameters-by-reduction", nparams := 1,
      types := one (.app (lam type1 (v 0)) (pi nat type0)) [(`T.mk, pi nat (.app T (v 0)))] }
  , { name := "too-few-parameters", nparams := 1, types := one type0 [(`T.mk, T)] }
  , { name := "mutual-other-parameter", nparams := 1,
      types := two (pi nat type0) [(`T.mk, pi nat (.app T (v 0)))] (pi type0 type0) [(`U.mk, pi type0 (.app U (v 0)))] }
  , { name := "mutual-other-universe", types := two type0 [(`T.mk, T)] type1 [(`U.mk, U)] }
  , { name := "mutual-prop", types := two prop [(`T.mk, T)] prop [(`U.mk, U)] }
  , { name := "mutual-other-indices", types := two (pi nat type0) [(`T.mk, .app T (.const ``Nat.zero []))] type0 [(`U.mk, pi (.app T (.const ``Nat.zero [])) U)] }
  , { name := "no-types", types := [] }
  , { name := "no-constructors", types := one type0 [] }
  , { name := "no-constructors-prop", types := one prop [] }
  , { name := "same-constructor-twice", types := one type0 [(`T.mk, T), (`T.mk, T)] }
  , { name := "constructor-has-name-of-type", types := one type0 [(`T, T)] }
  , { name := "constructor-has-name-of-recursor", types := one type0 [(`T.rec, T)] }
  , { name := "constructor-has-taken-name", types := one type0 [(`Nat.zero, T)] }
  , { name := "constructor-outside-namespace", types := one type0 [(`other, pi nat T)] }
  , { name := "same-type-twice", types := one type0 [(`T.mk, T)] ++ one type0 [(`T.mk', T)] }
  , { name := "ill-typed-constructor", types := one type0 [(`T.mk, pi (.app nat nat) T)] }
  , { name := "constructor-is-not-a-type", types := one type0 [(`T.mk, .const ``Nat.zero [])] }
  , { name := "undeclared-level", types := one type0 [(`T.mk, pi (.const ``PUnit [.param `u]) T)] }
  , { name := "nested", types := one type0 [(`T.mk, pi (list .zero T) T)] }
  , { name := "nested-negative", types := one type0 [(`T.mk, pi (list .zero (pi T nat)) T)] }
  , { name := "nested-under-function", types := one type0 [(`T.mk, pi (list .zero (pi nat T)) T)] }
  , { name := "nested-argument-of-function", types := one type0 [(`T.mk, pi (pi (list .zero T) nat) T)] }
  , { name := "nested-local-variable", types := one (pi nat type0)
        [(`T.mk, pi (pi nat (list .zero (.app T (v 0)))) (.app T (.const ``Nat.zero [])))] }
  , { name := "nested-field-variable", types := one (pi nat type0)
        [(`T.mk, pi nat (pi (list .zero (.app T (v 0))) (.app T (.const ``Nat.zero []))))] }
  , { name := "nested-in-index", types := one type0 [(`T.mk, pi (eq (.succ (.succ .zero)) type0 T T) T)] }
  , { name := "nested-in-eq-type", types := one type0 [(`T.mk, pi T (pi (eq (.succ .zero) T (v 0) (v 0)) T))] }
  , { name := "nested-other-universe", types := one type1 [(`T.mk, pi (list .zero (.app (lam type1 nat) T)) T)] }
  , { name := "nested-smaller-universe", types := one prop [(`T.mk, pi (.app (.const ``Nonempty [.zero]) T) T)] }
  , { name := "nested-larger-universe", types := one prop [(`T.mk, pi (.app (.const ``Option [.zero]) (.app (.const ``PLift [.zero]) T)) T)] }
  , { name := "nested-ill-typed-parameter", types := one type0
        [(`T.mk, pi (.app (.const ``Option [.zero]) (.app (lam type0 T) (.const ``Nat.zero []))) T)] }
  , { name := "nested-erased-parameter", types := one type0
        [(`T.mk, pi (.app (lam type0 nat) (list .zero T)) T)] }
  , { name := "nested-type-of-index", types := one type0
        [(`T.mk, pi nat (pi (mkAppN (.const ``Cases.FieldInIndex [.zero]) #[nat, v 0]) (pi (mkAppN (.const ``Sigma [.zero, .zero]) #[nat, lam nat T]) T)))] }
  , { name := "nested-twice-same", types := one type0
        [(`T.mk, pi (list .zero T) (pi (list .zero T) T)), (`T.mk', pi (list .zero (.app (.const ``Option [.zero]) T)) T)] }
  , { name := "nested-aux-name-taken", types := one type0
        [(`T.mk, pi (list .zero T) T), (.str (.str (.str .anonymous "_nested") "List_1") "nil", T)] }
  , { name := "nested-quoted-aux-name-taken", types := one type0
        [(`T.mk, pi (.app (.const (.mkSimple "a.b") []) T) T), (.str (.str .anonymous "_nested") "a.b_1", T)] }
  , { name := "nested-quoted-aux-name-free", types := one type0
        [(`T.mk, pi (.app (.const (.mkSimple "a.b") []) T) T), (.str (.str (.str .anonymous "_nested") "a.b") "_1", T)] }
  , { name := "nested-recursor-name-taken", types := one type0 [(`T.mk, pi (list .zero T) T), (`T.rec_1, T)] }
  , { name := "nested-container-constructor-outside", types := one type0 [(`T.mk, pi (.app (.const `Out []) T) T)] }
  , { name := "nested-containers-at-other-levels", types := one type0
        [(`T.mk, pi (.app (.const `Phantom [.zero, .succ .zero]) T) (pi (.app (.const `Phantom [.zero, .zero]) T)
          (pi (.app (.const `Phantom [.zero, .succ .zero]) T) T)))] }
  , { name := "nested-container-levels-differ-as-written", types := one type0
        [(`T.mk, pi (.app (.const `Phantom [.zero, .max .zero .zero]) T) (pi (.app (.const `Phantom [.zero, .zero]) T) T))] }
  , { name := "sort-may-be-prop", lparams := [`u], types := one (.sort (.param `u)) [(`T.mk, .const `T [.param `u])] }
  , { name := "sort-may-be-prop-with-field", lparams := [`u], types := one (.sort (.param `u))
        [(`T.mk, pi (.const ``PUnit [.param `u]) (.const `T [.param `u]))] }
  , { name := "sort-is-zero-after-normalization", types := one (.sort (.imax (.succ .zero) .zero)) [(`T.mk, pi nat T)] }
  , { name := "k-target-after-normalization", types := one (.sort (.max .zero .zero)) [(`T.mk, T)] }
  , { name := "unsimplified-levels", lparams := [`v, `u], types := one (.sort (.succ (.max (.param `u) (.param `v))))
        [(`T.mk, pi (.const ``PUnit [.max (.param `u) (.param `u)]) (pi (.sort (.max (.param `v) .zero)) (.const `T [.param `v, .param `u])))] }
  , { name := "level-order-decides", lparams := [`a, `b, `c], types := one
        (.sort (.max (.max (.param `a) (.param `b)) (.max (.succ (.param `b)) (.param `c))))
        [(`T.mk, pi (.const ``PUnit [.max (.max (.param `a) (.param `b)) (.max (.succ (.param `b)) (.param `c))])
          (.const `T [.param `a, .param `b, .param `c]))] }
  ]

/-- Accepted containers that Lean's own syntax cannot write: a constructor outside the namespace
of its type, a universe parameter that occurs nowhere, and a name with a dot in a component. -/
def containers : List Declaration :=
  [ .inductDecl [] 1 [{ name := .mkSimple "a.b", type := pi type0 type0, ctors :=
      [{ name := .str (.mkSimple "a.b") "mk", type := pi type0 (pi (v 0) (.app (.const (.mkSimple "a.b") []) (v 1))) }] }] false
  , .inductDecl [] 1 [{ name := `Out, type := pi type0 type0, ctors :=
      [{ name := `outMk, type := pi type0 (pi (v 0) (.app (.const `Out []) (v 1))) }] }] false
  , .inductDecl [`u, `v] 1 [{ name := `Phantom, type := pi (.sort (.succ (.param `u))) (.sort (.succ (.param `u))), ctors :=
      [{ name := `Phantom.mk, type := pi (.sort (.succ (.param `u))) (.app (.const `Phantom [.param `u, .param `v]) (v 0)) }] }] false ]

/-! ## Output -/

structure Ctx where
  env : Kernel.Environment
  /-- The universe parameters of the declarations that `env` does not have. -/
  extra : List (Name × List Name) := []

def ranked (ps : List Name) : List Name := ps.mergeSort fun a b => (a.cmp b).isLE

def levelText (ps : List Name) : Level → Except String String
  | .zero => return "0"
  | .succ l => return "S" ++ (← levelText ps l)
  | .max a b => return "M" ++ (← levelText ps a) ++ (← levelText ps b)
  | .imax a b => return "I" ++ (← levelText ps a) ++ (← levelText ps b)
  | .param n => return String.singleton (Char.ofNat ('a'.toNat + ((ranked ps).idxOf n)))
  | .mvar _ => throw "a level metavariable"

partial def termText (c : Ctx) (ps : List Name) : Expr → Except String String
  | .sort l => return s!"S {← levelText ps l}"
  | .bvar i => return s!"V {i}"
  | .const n us => do
    let own := match c.extra.lookup n with
      | some ps => ps
      | none => (c.env.find? n).get!.levelParams
    let texts ← (ranked own).mapM fun p => levelText ps (us[own.idxOf p]!)
    return " ".intercalate (["C", toString n, toString us.length] ++ texts)
  | .app f a => return s!"A {← termText c ps f} {← termText c ps a}"
  | .lam _ d b _ => return s!"L {← termText c ps d} {← termText c ps b}"
  | .forallE _ d b _ => return s!"P {← termText c ps d} {← termText c ps b}"
  | .letE _ t v b _ => return s!"T {← termText c ps t} {← termText c ps v} {← termText c ps b}"
  | .proj s i e => return s!"J {s} {i} {← termText c ps e}"
  | .mdata _ e => termText c ps e
  | _ => throw "no notation for this term"

def flag (b : Bool) : String := if b then "1" else "0"

/-- The rank of the universe parameter of the motive: the first of `u`, `u_1`, .. that is free. -/
def elimRank (ps : List Name) : Nat :=
  let free := (`u :: (List.range (ps.length + 1)).map fun i => Name.mkSimple s!"u_{i + 1}").find? (!ps.contains ·)
  (ranked (free.get! :: ps)).idxOf free.get!

def declText (c : Ctx) (ps : List Name) (nparams : Nat) (types : List InductiveType) : Except String (List String) := do
  let heads ← types.mapM fun t => return s!"{t.name} {← termText c ps t.type}"
  let rows ← types.mapM fun t => do
    let ctors ← t.ctors.mapM fun k => return s!"{k.name} {← termText c ps k.type}"
    return " ".intercalate (toString t.ctors.length :: ctors)
  return [ " ".intercalate (s!"begin {ps.length} {nparams} {types.length}" :: heads)
         , " ".intercalate (s!"finish {elimRank ps}" :: rows) ]

/-- The recursors of the block of `I`, in the order of `add_inductive`. -/
def recursors (env : Kernel.Environment) (v : InductiveVal) : List RecursorVal := Id.run do
  let names := v.all.map (.str · "rec") ++ (List.range v.numNested).map fun i => Name.str v.all.head! s!"rec_{i + 1}"
  return names.filterMap fun n => match env.find? n with
    | some (.recInfo r) => some r
    | _ => none

/-- The declaration of the block of `v` as the kernel got it. -/
def blockTypes (env : Kernel.Environment) (v : InductiveVal) : List InductiveType :=
  v.all.filterMap fun n => match env.find? n with
    | some (.inductInfo i) => some { name := n, type := i.type, ctors := i.ctors.map fun k => { name := k, type := (env.find? k).get!.type } }
    | _ => none

def inductiveText (c : Ctx) (v : InductiveVal) : Except String (List String) :=
  declText c v.levelParams v.numParams (blockTypes c.env v)

/-- What the kernel recorded for the block of `v`. -/
def factsText (c : Ctx) (v : InductiveVal) : Except String (List String) := do
  let mut out := []
  for t in blockTypes c.env v do
    let some (.inductInfo i) := c.env.find? t.name | throw "not a type"
    out := out ++ [s!"type {i.name} {i.numIndices} {i.numNested} {flag i.isRec} {flag i.isReflexive}"]
    for k in i.ctors do
      let some (.ctorInfo k) := c.env.find? k | throw "not a constructor"
      out := out ++ [s!"ctor {k.name} {k.induct} {k.cidx} {k.numFields}"]
  for r in recursors c.env v do
    let ps := r.levelParams
    let rules ← r.rules.mapM fun rule => return s!"{rule.ctor} {rule.nfields} {← termText c ps rule.rhs}"
    out := out ++ [" ".intercalate (s!"rec {r.name} {ps.length} {r.numIndices} {r.numMotives} {r.numMinors} {flag r.k}"
      :: (← termText c ps r.type) :: toString r.rules.length :: rules)]
  return out

abbrev Out := StateT (List Name × List String) (Except String)

/-- The declarations that `n` needs and `n`, each once. -/
partial def declare (c : Ctx) (n : Name) : Out Unit := do
  if (← get).1.contains n || (c.extra.lookup n).isSome then return
  let some info := c.env.find? n | throw s!"unknown constant {n}"
  let seen (ns : List Name) : Out Unit := modify fun (a, b) => (ns ++ a, b)
  let needs (e : Expr) : Out Unit := e.getUsedConstants.forM (declare c)
  let emit (ls : List String) : Out Unit := modify fun (a, b) => (a, b ++ ls)
  let ps := info.levelParams
  match info with
  | .ctorInfo k => declare c k.induct
  | .recInfo r => declare c r.all.head!
  | .inductInfo v =>
    seen v.all
    for t in blockTypes c.env v do
      needs t.type
      seen (t.ctors.map (·.name))
      for k in t.ctors do needs k.type
    emit (← inductiveText c v)
  | .defnInfo d =>
    seen [n]
    needs d.type
    needs d.value
    emit [s!"def {n} {ps.length} {← termText c ps d.type} {← termText c ps d.value}"]
  | _ =>
    seen [n]
    needs info.type
    emit [s!"axiom {n} {ps.length} {← termText c ps info.type}"]

def positiveCase (env : Kernel.Environment) (n : Name) : Except String (List String) := do
  let c : Ctx := { env }
  let some (.inductInfo v) := env.find? n | throw s!"{n} is not an inductive type"
  let (_, _, lines) ← (declare c n).run ([], [])
  return s!"case {n}" :: lines ++ (← factsText c v)

def message : Kernel.Exception → String
  | .other msg => msg
  | .alreadyDeclared .. => "already declared"
  | .unknownConstant .. => "unknown constant"
  | .declHasFVars .. => "free variable"
  | .funExpected .. => "function expected"
  | .typeExpected .. => "type expected"
  | .declTypeMismatch .. => "declaration type mismatch"
  | .appTypeMismatch .. => "application type mismatch"
  | .invalidProj .. => "invalid projection"
  | _ => "another error"

def handCase (env : Kernel.Environment) (h : Hand) : Except String (List String) := do
  let names := h.types.map (·.name) ++ h.types.flatMap (·.ctors.map (·.name))
  let extra := (h.types.map (·.name)).map (·, h.lparams)
  let c : Ctx := { env, extra }
  let used := h.types.flatMap fun t => t.type.getUsedConstants.toList ++ t.ctors.flatMap (·.type.getUsedConstants.toList)
  -- A name that the declaration takes a second time must be there.
  let taken := names.filter fun n => (env.find? n).isSome
  let (_, _, lines) ← ((used ++ taken).forM (declare c)).run ([], [])
  let head := s!"case {h.name}" :: lines
  match env.addDeclCore 0 0 (.inductDecl h.lparams h.nparams h.types false) none with
  | .error e => return head ++ (← declText c h.lparams h.nparams h.types) ++ [s!"reject {message e}"]
  | .ok env' =>
    let some (.inductInfo v) := env'.find? h.types.head!.name | throw "no type"
    let c' : Ctx := { env := env' }
    return head ++ (← inductiveText c' v) ++ (← factsText c' v)

/-! ## Mutations -/

/-- The block of an inductive type under new names. -/
def renamed (env : Kernel.Environment) (n : Name) : Option Hand := do
  let some (.inductInfo v) := env.find? n | none
  let names := v.all ++ (blockTypes env v).flatMap (·.ctors.map (·.name))
  let new (n : Name) : Name := if names.contains n then `F ++ n else n
  let go (e : Expr) : Expr := e.replace fun
    | .const n us => some (.const (new n) us)
    | _ => none
  return { name := toString n, lparams := v.levelParams, nparams := v.numParams
         , types := (blockTypes env v).map fun t =>
            { name := new t.name, type := go t.type, ctors := t.ctors.map fun k => { name := new k.name, type := go k.type } } }

partial def subterms (e : Expr) : List Expr :=
  e :: match e with
  | .app f a => subterms f ++ subterms a
  | .lam _ d b _ | .forallE _ d b _ => subterms d ++ subterms b
  | .letE _ t v b _ => subterms t ++ subterms v ++ subterms b
  | .proj _ _ e => subterms e
  | _ => []

abbrev Rand := StateM StdGen

def pick (n : Nat) : Rand Nat := modifyGet fun g => randNat g 0 (n - 1)

def oneOf [Inhabited α] (xs : List α) : Rand α := return xs[← pick xs.length]!

/-- `e` with `f` at the subterm with the number `i`, in the order of `subterms`. -/
partial def modifyAt (f : Expr → Expr) (e : Expr) (i : Nat) : Expr :=
  if i == 0 then f e else
  let size (e : Expr) := (subterms e).length
  match e with
  | .app g a => if i - 1 < size g then .app (modifyAt f g (i - 1)) a else .app g (modifyAt f a (i - 1 - size g))
  | .lam n d b bi =>
    if i - 1 < size d then .lam n (modifyAt f d (i - 1)) b bi else .lam n d (modifyAt f b (i - 1 - size d)) bi
  | .forallE n d b bi =>
    if i - 1 < size d then .forallE n (modifyAt f d (i - 1)) b bi else .forallE n d (modifyAt f b (i - 1 - size d)) bi
  | _ => f e

def randomLevel (ps : List Name) : Rand Level := do
  let atoms := [.zero, .succ .zero, .succ (.succ .zero)] ++ ps.map .param
  let a ← oneOf atoms
  let b ← oneOf atoms
  oneOf [a, a, .succ a, .max a b, .imax a b]

/-- Another term for the subterm `e`, often of the same kind. -/
def mutant (h : Hand) (e : Expr) : Rand Expr := do
  let consts := h.types.map fun t => Expr.const t.name (h.lparams.map .param)
  let l ← randomLevel h.lparams
  let t ← oneOf consts
  let i ← pick 4
  let near := match e with
    | .sort _ => [.sort l, .sort l]
    | .const n us => [.const n (us.map fun _ => l), t]
    | .bvar j => [.bvar (j + 1), .bvar (j - 1)]
    | .app f a => [.app f (.bvar i), f, a]
    | .forallE n d b bi => [.forallE n b d bi, .forallE n (.forallE `x d nat .default) b bi, d, .forallE n (.app (.const ``List [.zero]) d) b bi]
    | _ => []
  let others := [t, .app t (.bvar i), nat, .sort l, .bvar i, list .zero e, .app (.const ``Option [l]) e
    , .app (.const ``PLift [l]) e, .app (.const ``ULift [l, .zero]) e, mkAppN (.const ``Prod [l, .zero]) #[e, nat]
    , .app (.const ``Nonempty [l]) e, pi nat e, pi e e, .app (lam type0 (.bvar 0)) e, .letE `x type0 nat e false]
  if near.isEmpty || (← pick 3) == 0 then oneOf others else oneOf near

def mutate (h : Hand) : Rand Hand := do
  if h.types.isEmpty then return h
  if (← pick 12) == 0 then return { h with nparams := (← oneOf [h.nparams + 1, h.nparams - 1]) }
  let i ← pick h.types.length
  let t := h.types[i]!
  let change (e : Expr) : Rand Expr := do
    let at_ ← pick (subterms e).length
    let new ← mutant h ((subterms e)[at_]!)
    return modifyAt (fun _ => new) e at_
  let t' ← if t.ctors.isEmpty || (← pick 8) == 0 then pure { t with type := (← change t.type) } else do
    let j ← pick t.ctors.length
    let k := t.ctors[j]!
    let k' := { k with type := (← change k.type) }
    pure { t with ctors := t.ctors.set j k' }
  return { h with types := h.types.set i t' }

/-- `count` declarations with one to three mutations each. -/
def fuzz (env : Kernel.Environment) (count seed : Nat) : List Hand := Id.run do
  let pool := hands ++ positive.filterMap (renamed env)
  let go : Rand (List Hand) := (List.range count).mapM fun i => do
    let mut h ← oneOf pool
    for _ in [0:(← pick 3) + 1] do h ← mutate h
    return { h with name := s!"{h.name}-{i}" }
  return (go.run (mkStdGen seed)).1

end Loeb.Inductive

open Loeb.Inductive Lean in
/-- Without arguments the fixed cases, with `COUNT SEED` that many mutations of them. -/
def main (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  let env := (← importModules #[{ module := `Oracle }] {} (loadExts := false)).toKernelEnv
  let .ok env := containers.foldlM (·.addDeclCore 0 0 · none) env | IO.eprintln "a container is rejected"; return 1
  let results := match args with
    | [count, seed] => (fuzz env count.toNat! seed.toNat!).map (handCase env)
    | _ => positive.map (positiveCase env) ++ hands.map (handCase env)
  for r in results do
    match r with
    | .ok lines => for l in lines do IO.println l
    | .error e => IO.eprintln e; return 1
  return 0
