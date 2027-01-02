import Lean

open Lean Meta

namespace Loeb.Runtime

private def withLocals {α : Type} (target : Expr) (hidden : Array Bool)
    (k : Array Expr → Expr → MetaM α) (xs : Array Expr := #[]) : Nat → MetaM α
  | 0 => k xs target
  | n+1 => do
    let kind : LocalDeclKind := if hidden[xs.size]! then .implDetail else .default
    match target with
    | .forallE name ty body bi =>
      withLocalDecl name bi ty (kind := kind) fun x =>
        withLocals (body.instantiate1 x) hidden k (xs.push x) n
    | .letE name ty value body nondep =>
      withLetDecl name ty value (nondep := nondep) (kind := kind) fun x =>
        withLocals (body.instantiate1 x) hidden k (xs.push x) n
    | _ => throwError "closed native target lacks a binder for an exported local"

/-- Run the registered elaborator for this exact syntax in the supplied environment.
    The caller provided a closed target; only the proof escapes this MetaM state. -/
def runClosed (env : Environment) (target : Expr) (hidden : Array Bool)
    (currNamespace : Name) (stx : Syntax) : IO Expr := do
  unless stx.getKind == ``Parser.Tactic.omega || stx.getKind == ``Parser.Tactic.grind do
    throw <| IO.userError "unsupported compiled tactic"
  let ctx : PPContext := { env, currNamespace }
  ctx.runMetaM do
    let (proof, extended) ← withoutModifyingEnv' <| withLocals target hidden (fun xs ty => do
      let goal ← mkFreshExprMVar ty .syntheticOpaque
      let (remaining, _) ← Elab.runTactic goal.mvarId! stx
      unless remaining.isEmpty && (← goal.mvarId!.isAssigned) do throwError "tactic left goals"
      let proof ← instantiateMVars goal
      let closed ← mkLambdaFVars xs proof (usedLetOnly := false) (generalizeNondepLet := false)
      if closed.hasMVar || closed.hasFVar || closed.hasSorry then throwError "incomplete tactic proof"
      unless ← isDefEq target (← inferType closed) do throwError "incorrect tactic result type"
      return closed) #[] hidden.size
    unfoldDeclsFrom extended proof

/-- For the test driver: no declarations from the module being checked are imported. -/
unsafe def importForProbe : IO Environment := do
  enableInitializersExecution
  importModules #[{module := `Init}] {} (loadExts := true)

end Loeb.Runtime

namespace Loeb.Runtime

/-- A theorem that the current command made before this request, or made by it, or a definition that
    Lean makes on demand, as the splitter of a matcher. -/
structure AuxTheorem where
  name : Name
  levelParams : List Name
  type : Expr
  value : Expr
  /-- 1 when `mkAuxLemma` may reuse it, 2 for a definition, 3 for a matcher, 4 for an eliminator that
      a sparse matcher uses. -/
  cached : Nat
  /-- For a matcher: the numbers of parameters and discriminants, the position of the elimination
      universe plus one, the number of alternatives, and for each of them twice the number of its
      fields, or 1 for the artificial `Unit` argument. In an answer the pairs of overlapping
      alternatives follow, the later one first. For an eliminator: the positions of its constructors.
      For a theorem: a 1 when its key for `mkAuxLemma` has `defeq`. -/
  data : Array Nat := #[]

def AuxTheorem.toDeclaration (d : AuxTheorem) : Declaration :=
  if d.cached >= 2 then
    if d.cached == 2 && d.data[0]? == some 3 then
      .opaqueDecl {name := d.name, levelParams := d.levelParams, type := d.type, value := d.value, isUnsafe := false, all := [d.name]}
    else
      let hints : ReducibilityHints :=
        if d.cached == 2 then
          match d.data[0]? with
          | some 1 => .regular (d.data[1]?.getD 0).toUInt32
          | some 2 => .opaque
          | _ => .abbrev
        else .abbrev
      .defnDecl {name := d.name, levelParams := d.levelParams, type := d.type, value := d.value, hints, safety := .safe, all := [d.name]}
  else .thmDecl {name := d.name, levelParams := d.levelParams, type := d.type, value := d.value, all := [d.name]}

/-- Scope at the source position, passed independently from the command's environment. -/
structure DispatchScope where
  currNamespace : Name
  quotation : Name
  opens : List OpenDecl
  activeScopes : Array Name
  opts : Array (Name × String)
  universes : List Name
  nextScope : Nat
  /-- The enclosing declaration, or anonymous when its auxiliary theorems are not kept. -/
  declName : Name
  parentIdxs : List Nat
  auxIdx : Nat
  exporting : Nat
  aux : Array AuxTheorem
  /-- 1 inside the tactic `classical`. -/
  classical : Nat
  /-- 1 when the goal comes from `refine_lift`, whose `no_implicit_lambda%` annotates its type. -/
  lifted : Nat

/-- A goal that the tactic left. -/
structure Residual where
  /-- Its place in the list of goals. -/
  position : Nat
  /-- 1 when unification may assign it. -/
  natural : Nat
  locals : Array Nat
  /-- The values of its new `let` variables, each a function of the incoming locals and of the new
      ones before it. The types of the binders have no meaning. -/
  values : Array Expr

structure Answer where
  value : Expr
  type : Expr
  remaining : Array Residual
  aux : Array AuxTheorem
  auxIdx : Nat
  /-- The universe names afterwards, the oldest first: an elaborator as `Type*` adds one. -/
  levels : Array Name
  /-- The first error that the code logged without an exception, or the empty string. -/
  logged : String

/-- The private matcher of this module that has `n` as its splitter or as one of its equations. Lean makes them
    on demand too, but `isReservedName` takes the private prefix away and then finds no such matcher. -/
def privateMatcher? (env : Environment) : Name → Option Name
  | .str p s => do
    guard <| isPrivateName p && (isEqnReservedNameSuffix s || s == "splitter") && isMatcherCore env p
    return p
  | _ => none

def isMadeOnDemand (env : Environment) (n : Name) : Bool :=
  isReservedName env n || (privateMatcher? env n).isSome

/-- The reserved name that Lean makes `n` for: `n` itself, or a prefix as in `m.splitter._sparseCasesOn_1`. -/
def reservedOwner? (env : Environment) : Name → Option Name
  | .anonymous => none
  | n@(.str p _) | n@(.num p _) => reservedOwner? env p <|> if isMadeOnDemand env n then some n else none

/-- The private matcher whose equations or splitter `n` belongs to. Lean reserves these names only
    for a matcher that is not private. -/
def privateMatcherOwner? (env : Environment) : Name → Option Name
  | .str p s =>
    if (s == "splitter" || Meta.isEqnReservedNameSuffix s) && isPrivateName p && Meta.isMatcherCore env p then some p
    else privateMatcherOwner? env p
  | .num p _ => privateMatcherOwner? env p
  | .anonymous => none

/-- Add a declaration that the native side made. Lean makes a reserved one, as `f.hcongr_2` or
    `f.eq_1`, on demand and registers data with it, so it has to come from Lean's own action. -/
def addNative (d : Declaration) (add : Declaration → CoreM Unit) : CoreM Unit := do
  if let [n] := d.getNames then
    if let some owner := reservedOwner? (← getEnv) n then
      if (← getEnv).containsOnBranch n then return
      if let some m := privateMatcher? (← getEnv) owner then discard <| MetaM.run' <| Match.getEquationsFor m
      else executeReservedNameAction owner
      if (← getEnv).containsOnBranch n then return
    else if let some matcher := privateMatcherOwner? (← getEnv) n then
      if (← getEnv).containsOnBranch n then return
      discard <| (Meta.Match.getEquationsFor matcher).run'
      if (← getEnv).containsOnBranch n then return
  add d

/-- `mkAuxLemma` may reuse this theorem for the same statement. -/
def cacheLemma (n : Name) (levelParams : List Name) (type : Expr) (defeq : Bool) : CoreM Unit := do
  let isPrivate := !(← getEnv).header.isModule || isPrivateName n
  modifyEnv (auxLemmasExt.modifyState · fun ⟨m⟩ => ⟨m.insert {type, isPrivate, defeq} (n, levelParams)⟩)
  if defeq && !defeqAttr.hasTag (← getEnv) n then defeqAttr.setTag n

/-- Remove the notes that the kernel ignores and that the native side does not keep. -/
partial def eraseMData (e : Expr) : Expr :=
  e.replace fun
    | .mdata _ b => some (eraseMData b)
    | _ => none

/-- Whether Lean has made the constant that the native side has. -/
def AuxTheorem.checkMade (d : AuxTheorem) : CoreM Unit := do
  let some c := (← getEnv).find? d.name | throwError "Lean gives it another name"
  unless c.levelParams == d.levelParams do throwError "Lean gives it other universes"
  unless eraseMData c.type == d.type do throwError "Lean gives it another type"
  unless c.value?.map eraseMData == some d.value do throwError "Lean gives it another value"

/-- Let Lean make the eliminator of a sparse `match` again, under the same name. -/
def addSparseCasesOn (d : AuxTheorem) : MetaM Unit := do
  let .const (.str ind "rec") _ := d.value.getLambdaBody.getAppFn | throwError "no recursor"
  let info ← getConstInfoInduct ind
  let .str owner last := d.name | throwError "unexpected name"
  let idx :: parentIdxs := ((last.splitOn "_").filterMap String.toNat?).reverse | throwError "unexpected name"
  let saved ← getDeclNGen
  setDeclNGen {namePrefix := owner, idx, parentIdxs}
  try discard <| mkSparseCasesOn ind (d.data.map (info.ctors.toArray[·]!)) finally setDeclNGen saved
  d.checkMade

/-- Let Lean make a matcher of the native side again from its alternatives. So it has Lean's own
    overlaps, and a later `match` can reuse it. The result has to be the same constant. -/
def addMatcher (d : AuxTheorem) : MetaM Unit := do
  let numParams := d.data[0]!
  let numDiscrs := d.data[1]!
  let altInfos := d.data[4:4 + d.data[3]!].toArray.map fun n : Nat =>
    ({numFields := n / 2, numOverlaps := 0, hasUnitThunk := n == 1} : Match.AltParamInfo)
  let uElimPos? := if d.data[2]! == 0 then none else some (d.data[2]! - 1)
  let env ← getEnv
  addDecl d.toDeclaration
  Match.addMatcherInfo d.name
    {numParams, numDiscrs, altInfos, uElimPos?, discrInfos := .replicate numDiscrs {}, overlaps := {}}
  Match.withMkMatcherInput d.name (unfoldNamed := false) fun input => do
    setEnv env
    (← Match.mkMatcher input).addMatcher
  d.checkMade

private def optionsOf (scope : DispatchScope) : IO Options := do
  let decls ← getOptionDecls
  let mut opts : Options := Elab.async.set {} true
  for (n,raw) in scope.opts do
    let some d := decls.find? n | throw <| IO.Error.unsupportedOperation 0 s!"unregistered option {n}"
    match d.defValue with
    | .ofBool _ =>
      unless raw == "true" || raw == "false" do throw <| IO.userError s!"invalid Bool option {n}"
      opts := opts.setBool n (raw == "true")
    | .ofNat _ =>
      let some v := raw.toNat? | throw <| IO.userError s!"invalid Nat option {n}"
      opts := opts.set n v
    | _ => throw <| IO.Error.unsupportedOperation 0 s!"unsupported option type for {n}"
  return opts

/-- The source of the running file. Lean's code looks up the positions of the syntax in it. -/
initialize sourceMap : IO.Ref FileMap ← IO.mkRef default

private def scopedMeta (env : Environment) (scope : DispatchScope) (act : MetaM α) : IO α := do
  let ctx : PPContext := {env, currNamespace := scope.currNamespace, openDecls := scope.opens, opts := ← optionsOf scope}
  -- An error here is no answer of the tactic.
  let missing ← IO.mkRef (none : Option String)
  let fileMap ← sourceMap.get
  let run : IO α := ctx.runMetaM <| withTheReader Core.Context ({ · with fileMap }) <| withCurrHeartbeats do
    for ns in scope.activeScopes do activateScoped ns
    if scope.classical == 1 then addInstance ``Classical.propDecidable .local 10
    for d in scope.aux do
      if d.cached >= 3 then
        try if d.cached == 3 then addMatcher d else addSparseCasesOn d
        catch ex =>
          missing.set (some s!"matcher {d.name} of the native side: {← ex.toMessageData.toString}")
          throw ex
        continue
      -- The driver has not checked the auxiliaries of the running command yet.
      addNative d.toDeclaration addDecl
      if d.cached == 1 then cacheLemma d.name d.levelParams d.type (!d.data.isEmpty)
    withTheReader Core.Context (fun c => { c with quotContext := scope.quotation, currMacroScope := scope.nextScope }) do
      modifyThe Core.State fun st => { st with
        nextMacroScope := scope.nextScope+1
        auxDeclNGen := {namePrefix := scope.declName, idx := scope.auxIdx, parentIdxs := scope.parentIdxs} }
      withExporting (isExporting := scope.exporting == 1) act
  try run catch ex =>
    let some text ← missing.get | throw ex
    throw <| IO.Error.unsupportedOperation 0 text

/-- One generator numbers all auxiliary names, so its index gives the order of creation. -/
private def auxOrder (n : Name) : Nat :=
  match n with
  | .str _ s => ((s.splitOn "_").getLast?.bind String.toNat?).getD 0
  | _ => 0

/-- Move each theorem behind the ones that it uses. A reserved theorem has no number of the generator. -/
private def dependencyOrder (ds : Array AuxTheorem) : Array AuxTheorem := Id.run do
  let mut out := #[]
  let mut done : NameSet := {}
  let mut stack := ds.toList.map (·, false)
  while !stack.isEmpty do
    let (d, ready) :: rest := stack | break
    stack := rest
    if done.contains d.name then continue
    if ready then
      out := out.push d
      done := done.insert d.name
    else
      let used := d.type.getUsedConstants ++ d.value.getUsedConstants
      let deps := ds.filter fun e => e.name != d.name && used.contains e.name && !done.contains e.name
      stack := deps.toList.map (·, false) ++ (d, true) :: rest
  return out

private def matcherData (info : MatcherInfo) : Option (Array Nat) := do
  guard <| info.altInfos.all (·.numOverlaps == 0) && info.discrInfos.all (·.hName?.isNone)
  let uElim := info.uElimPos?.elim 0 (· + 1)
  let alts := info.altInfos.map fun a => if a.hasUnitThunk then 1 else 2 * a.numFields
  let overlaps := (Array.range alts.size).flatMap fun i => (info.overlaps.overlapping i).flatMap (#[i, ·])
  return #[info.numParams, info.numDiscrs, uElim, alts.size] ++ alts ++ overlaps

private def sparseData (env : Environment) (info : SparseCasesOnInfo) : Option (Array Nat) := do
  let some (.inductInfo ind) := env.find? info.indName | none
  info.insterestingCtors.mapM fun c => ind.ctors.idxOf? c

/-- The theorems, matchers and eliminators of `ext` that `env` lacks and the definitions that Lean
    made on demand, or the name of another new constant. -/
private def newConstants (env ext : Environment) : Except Name (Array AuxTheorem) := do
  let old := env.toKernelEnv
  let lemmas := (auxLemmasExt.getState ext).lemmas
  let mut out := #[]
  for (n,c) in ext.toKernelEnv.constants.map₂.toList do
    -- The kernel also knows what the proof of an earlier theorem made on its own branch. This one
    -- made it again when it is on the branch of `ext` only.
    if (old.find? n).isSome && (env.containsOnBranch n || !ext.containsOnBranch n) then continue
    if let .defnInfo d := c then
      unless d.hints matches .abbrev && d.safety matches .safe do throw n
      let (kind, data) ←
        if (reservedOwner? ext n).isSome then pure (2, #[])
        else if let some data := getMatcherInfoCore? ext n >>= matcherData then pure (3, data)
        else if let some data := getSparseCasesOnInfoCore ext n >>= sparseData ext then pure (4, data)
        else throw n
      out := out.push ⟨n, d.levelParams, d.type, d.value, kind, data⟩
      continue
    let .thmInfo t := c | throw n
    let known (defeq isPrivate : Bool) := match lemmas.find? {type := t.type, isPrivate, defeq} with
      | some (m,_) => m == n
      | none => false
    let isRule := known true true || known true false
    out := out.push ⟨n, t.levelParams, t.type, t.value,
      if isRule || known false true || known false false then 1 else 0, if isRule then #[1] else #[]⟩
  return dependencyOrder (out.qsort fun a b => auxOrder a.name < auxOrder b.name)

/-- The locals of a residual goal in order. An incoming local with the same declaration is its
    index plus four. Every other local is new: zero, plus one when it is an implementation detail,
    plus two when it is a `let`. The new ones are returned too, with the values of the `let`s. -/
private def residualLocals (xs : Array Expr) (g : MVarId) :
    MetaM (Except String (Array Expr × Array Nat × Array Expr)) := do
  let outer ← getLCtx
  let mut extra : Array Expr := #[]
  let mut order := #[]
  let mut values := #[]
  for d in (← g.getDecl).lctx do
    let kept ← do
      let some i := xs.idxOf? d.toExpr | pure none
      let some old := outer.find? d.fvarId | pure none
      let news := extra
      let same (a b : Expr) : MetaM Bool := do
        let b ← instantiateMVars b
        return (← instantiateMVars a) == b && !b.hasAnyFVar fun f => news.contains (.fvar f)
      let sameValue ← match old.value? (allowNondep := true), d.value? (allowNondep := true) with
        | some a, some b => same a b
        | none, none => pure true
        | _, _ => pure false
      if old.userName == d.userName && old.kind == d.kind && old.binderInfo == d.binderInfo && sameValue
          && (← same old.type d.type) then pure (some i) else pure none
    if let some i := kept then order := order.push (i + 4)
    else
      if let some v := d.value? then
        let v ← instantiateMVars v
        if v.hasMVar then return .error s!"residual goal with an open value of {d.userName}"
        let binders := xs ++ extra
        values := values.push <| binders.foldr (fun _ e => .lam `x (.sort .zero) e .default) (v.abstract binders)
      extra := extra.push d.toExpr
      order := order.push ((if d.isImplementationDetail then 1 else 0) + if d.isLet then 2 else 0)
  return .ok (extra, order, values)

/-- Each residual goal becomes a typed argument of the closed proof: a function of the locals that
    the incoming goal does not have. Its binder name carries Lean's goal tag. A goal comes after the
    goals that its statement mentions, and keeps its place in Lean's list. An error is the reason why
    there is no such proof. -/
private def abstractRemaining (xs : Array Expr) (goal : Expr) (rest : List MVarId) :
    MetaM (Except String (Expr × Array Residual)) :=
  go rest.length (rest.toArray.zipIdx) #[] #[]
where
  /-- The statement as a function of `extra`. A `let` variable is bound like any other, so its use
      as an argument stays the variable of the proof around it. -/
  statement (g : MVarId) (extra : Array Expr) : MetaM Expr := g.withContext do
    let t ← instantiateMVars (← g.getType)
    if ← extra.allM fun x => return !(← x.fvarId!.isLetVar) then
      return ← instantiateMVars (← mkForallFVars extra t (usedLetOnly := false))
    extra.foldrM (init := t) fun x t => do
      let d ← x.fvarId!.getDecl
      return .forallE d.userName (← instantiateMVars d.type) (t.abstract #[x]) d.binderInfo
  ready (g : MVarId) : MetaM (Except String (Expr × Array Expr × Array Nat × Array Expr)) := do
    if (← g.isAssigned) || (← g.isDelayedAssigned) then return .error "residual goal is already solved"
    match ← residualLocals xs g with
    | .error why => return .error why
    | .ok (extra, order, values) =>
      let t ← statement g extra
      if t.hasMVar then return .error s!"residual goal with open metavariables: {← ppExpr t}"
      return .ok (t, extra, order, values)
  go : Nat → Array (MVarId × Nat) → Array Expr → Array Residual → MetaM (Except String (Expr × Array Residual))
  | 0, _, hs, gs => do
    let p ← instantiateMVars goal
    if p.hasMVar then return .error "compiled proof with open metavariables"
    return .ok (← mkLambdaFVars hs p, gs)
  | n+1, todo, hs, gs => do
    let mut why := "residual goals"
    for h : i in [0:todo.size] do
      let (g, position) := todo[i]
      match ← ready g with
      | .error w => why := w
      | .ok (t, extra, order, values) =>
        let natural := if (← g.getKind) matches .natural then 1 else 0
        return ← withLocalDeclD (← g.getTag) t fun h => do
          g.assign (mkAppN h extra)
          go n (todo.eraseIdxIfInBounds i) (hs.push h) (gs.push ⟨position, natural, order, values⟩)
    return .error why

/-- The open universe levels of the native side arrive as parameters `_runtimeUniverse.i`. An
    elaborator may assign them and sorts them behind parameters, so they are metavariables while it runs. -/
private def openLevels (scope : DispatchScope) (target : Expr) :
    MetaM (List (Name × Level) × DispatchScope × Expr) := do
  let (opened, universes) := scope.universes.partition (· matches .num (.str .anonymous "_runtimeUniverse") _)
  -- The newest name is the first, and Lean orders metavariables by age.
  let levels ← opened.reverse.mapM fun u => return (u, ← mkFreshLevelMVar)
  return (levels, { scope with universes }, target.instantiateLevelParams (levels.map (·.1)) (levels.map (·.2)))

/-- A level that stayed open gets its parameter back. -/
private def closeLevels (levels : List (Name × Level)) : MetaM Unit := do
  for (u, l) in levels do
    if let .mvar id ← instantiateLevelMVars l then assignLevelMVar id (.param u)

/-- Both term and tactic calls use the active attribute table. New theorems and matchers are returned
    with Lean's names for them. The constants of an `example` are inlined, and in a proof any other
    new constant is. In data that would hide the helper proofs of the constant and give their names
    to other statements, so there it is no answer. -/
unsafe def runRegistered (env : Environment) (target : Expr) (hidden : Array Bool)
    (scope : DispatchScope) (stx : Syntax) (isTerm : Bool) (hasExpected : Bool) : IO Answer := do
  -- Why the bridge has no answer. That is not an error of the tactic, which would reject the file.
  let gap ← IO.mkRef (none : Option String)
  let r ← scopedMeta env scope do
    let ctx : Elab.Term.Context := {declName? := if scope.declName.isAnonymous then none else some scope.declName}
    if isTerm then
      unless !(Elab.Term.termElabAttribute.getEntries (← getEnv) stx.getKind).isEmpty do
        return none
    else
      unless !(Elab.Tactic.tacticElabAttribute.getEntries (← getEnv) stx.getKind).isEmpty do
        return none
    let (opened, scope, target) ← openLevels scope target
    let (out, ext) ← withoutModifyingEnv' <| withLocals target hidden (fun xs body => do
      let (val, goals, levels) ← if isTerm then do
        let (v, s) ← Elab.Term.TermElabM.run (Elab.Term.elabTermAndSynthesize stx (if hasExpected then some body else none))
          ctx {levelNames := scope.universes}
        pure (v, #[], s.levelNames)
      else do
        let hole ← mkFreshExprMVar (if scope.lifted == 1 then Elab.Term.mkNoImplicitLambdaAnnotation body else body) .syntheticOpaque
        let (rest, s) ← Elab.runTactic hole.mvarId! stx ctx {levelNames := scope.universes}
        closeLevels opened
        match ← abstractRemaining xs hole rest with
        | .ok (v, goals) => pure (v, goals, s.levelNames)
        | .error why =>
          gap.set (some s!"{why} ({stx.getKind})")
          return none
      let levels := levels.reverse.toArray
      let ty ← inferType val
      let solved := hasExpected && !isTerm && goals.isEmpty
      -- The expected type of a term is a hint: the caller adds the coercion.
      if hasExpected && goals.isEmpty then unless (← isDefEq ty body) || isTerm do
        gap.set (some "compiled result has wrong type")
        return none
      closeLevels opened
      let val ← instantiateMVars val
      let ty ← instantiateMVars (if solved then body else ty)
      let val ← instantiateMVars (← mkLambdaFVars xs val (usedLetOnly := false) (generalizeNondepLet := false))
      let ty ← instantiateMVars (← mkForallFVars xs ty (usedLetOnly := false) (generalizeNondepLet := false))
      if val.hasMVar || ty.hasMVar || val.hasFVar || ty.hasFVar || val.hasSorry || ty.hasSorry then
        -- Lean's tactics log an error of a nested proof and go on with `sorry`.
        for msg in (← Core.getMessageLog).toList do
          if msg.severity matches .error then throwError "incomplete compiled result: {msg.data}"
        gap.set (some "incomplete compiled result")
        return none
      let error? := (← Core.getMessageLog).toList.find? (·.severity matches .error)
      let logged ← match error? with
        | some msg => do
          let text ← msg.data.toString
          pure (if text.isEmpty then "error without a text" else text)
        | none => pure ""
      return some (val,ty,goals,levels,logged)) #[] hidden.size
    let some (val,ty,goals,levels,logged) := out | return none
    let auxIdx := (← getDeclNGen).idx
    if !scope.declName.isAnonymous then
      match newConstants (← getEnv) ext with
      | .ok aux =>
        if aux.any fun d => d.type.hasSorry || d.value.hasSorry then
          gap.set (some "incomplete compiled result")
          return none
        return some ⟨val, ty, goals, aux, auxIdx, levels, logged⟩
      | .error n =>
        unless ← isProp ty do
          gap.set (some s!"{stx.getKind} made the constant {n}")
          return none
    let old := (← getEnv).toKernelEnv
    for (n, c) in ext.toKernelEnv.constants.map₂.toList do
      if c matches .axiomInfo _ && (old.find? n).isNone then gap.set (some s!"a tactic adds the axiom {n}")
    return some ⟨← unfoldDeclsFrom ext val, ← unfoldDeclsFrom ext ty, goals, #[], auxIdx, levels, logged⟩
  if let some text ← gap.get then throw <| IO.Error.unsupportedOperation 0 text
  let some answer := r | throw <| IO.Error.unsupportedOperation 0 s!"unhandled syntax: {stx.getKind}"
  return answer

unsafe def runRegisteredMacro (env : Environment) (scope : DispatchScope) (decl : Name) (stx : Syntax) :
    IO (Option Syntax × Nat) := scopedMeta env scope do
  let some entry := (Elab.macroAttribute.getEntries (← getEnv) stx.getKind).find? (·.declName == decl)
    | throwError "macro {decl} is not registered for {stx.getKind}"
  let action : Elab.Term.TermElabM (Option Syntax × Nat) := do
    let out ← withRef stx <| Elab.liftMacroM do
      try return some (← entry.value stx)
      catch
        | .unsupportedSyntax => return none
        | ex => throw ex
    return (out, ← Elab.MonadMacroAdapter.getNextMacroScope)
  action.run' {} {levelNames := scope.universes}

end Loeb.Runtime

namespace Loeb.Runtime
unsafe def importBatch (imports : Array Import) (isModule : Bool) : IO Environment := do
  enableInitializersExecution
  importModules imports {} (level := if isModule then .exported else .private) (loadExts := true)
end Loeb.Runtime
