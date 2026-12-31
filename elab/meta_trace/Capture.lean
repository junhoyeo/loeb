import Lean
set_option compiler.ignoreBorrowAnnotation true
open Lean Meta
namespace LoebTrace
@[extern "loeb_enter"] opaque enter (op : UInt8) : BaseIO UInt64
@[extern "loeb_leave"] opaque leave (op : UInt8) : BaseIO Unit
@[extern "loeb_start"] opaque start (n0 n1 n2 q0 q1 q2 : UInt64) : BaseIO Unit
@[extern "loeb_stop"] opaque stop : BaseIO Unit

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
  ms : Std.HashSet MVarId := {}
  us : Std.HashSet LMVarId := {}
  mdata : Bool := false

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
    | .mvar m => do
      modify fun a => {a with us := a.us.insert m}
      pure #["lm", .arr (nameParts m.name)]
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
    | .mdata _ b => modify (fun a => {a with mdata := true}); return ← expr b
    | .fvar f => pure #["fv", .arr (nameParts f.name)]
    | .mvar m => do
      modify fun a => {a with ms := a.ms.insert m}
      pure #["mv", .arr (nameParts m.name)]
  let i ← emit row
  modify fun a => { a with exprs := a.exprs.insert e i }
  return i


def nameJ (n : Name) := Json.arr (nameParts n)
def context (ctx : LocalContext) : Emit (Array Json) := do
  ctx.getFVarIds.mapM fun f => do
    let some d := ctx.find? f | throw "missing local"
    return Json.arr #[nameJ f.name, nameJ d.userName, binder d.binderInfo, toJson (← expr d.type),
      toJson (← (d.value? true).mapM expr), toJson d.isNondep, toJson (reprStr d.kind)]

def insts (xs : LocalInstances) := xs.map fun x => nameJ x.fvar.fvarId!.name

unsafe def encode (op : UInt8) (idx elapsed : Nat) (cx : Meta.Context) (pre post : MetavarContext)
    (args : Array Expr) (out : Option Expr) (ok : Json) (maxSize : Option Nat)
    (pos : Nat) (postponed : Bool) : Emit Json := do
  let inputs ← args.mapM expr
  let locals ← context cx.lctx
  let res ← out.mapM expr
  let mut ems := #[]
  let mut lus := #[]
  let mut delayed := #[]
  if !ptrEq pre.eAssignment post.eAssignment then
    for (m,v) in post.eAssignment.toList do
      if pre.eAssignment.find? m != some v then
        modify fun s => {s with ms := s.ms.insert m}
        ems := ems.push (Json.arr #[nameJ m.name,toJson (← expr v)])
  if !ptrEq pre.lAssignment post.lAssignment then
    for (m,v) in post.lAssignment.toList do
      if pre.lAssignment.find? m != some v then
        modify fun s => {s with us := s.us.insert m}
        lus := lus.push (Json.arr #[nameJ m.name,toJson (← level v)])
  if !ptrEq pre.dAssignment post.dAssignment then
    for (m,v) in post.dAssignment.toList do
      if !pre.dAssignment.contains m then
        modify fun s => {s with ms := (s.ms.insert m).insert v.mvarIdPending}
        delayed := delayed.push (Json.arr #[nameJ m.name,toJson (← v.fvars.mapM expr),nameJ v.mvarIdPending.name])
  let mut mdecls := #[]
  let mut done : Std.HashSet MVarId := {}
  repeat
    let todo := (← get).ms.toList.filter (!done.contains ·)
    if todo.isEmpty then break
    for m in todo do
      done := done.insert m
      let fresh := !pre.decls.contains m
      let mc := if fresh then post else pre
      let some d := mc.findDecl? m | throw "unknown metavariable"
      let delay ← match mc.dAssignment.find? m with
        | some v => do
          modify fun s => {s with ms := s.ms.insert v.mvarIdPending}
          pure (Json.arr #[toJson (← v.fvars.mapM expr),nameJ v.mvarIdPending.name])
        | none => pure Json.null
      mdecls := mdecls.push <| Json.arr #[nameJ m.name,toJson fresh,toJson d.index,
        nameJ d.userName,toJson d.depth, toJson (reprStr d.kind),toJson (← expr d.type),
        .arr (← context d.lctx),toJson (insts d.localInstances),toJson (← (pre.eAssignment.find? m).mapM expr),
        delay,toJson d.numScopeArgs,toJson (mc.instanceTypedMVars.contains m)]
  let mut ldecls := #[]
  let mut seen : Std.HashSet LMVarId := {}
  repeat
    let todo := (← get).us.toList.filter (!seen.contains ·)
    if todo.isEmpty then break
    for m in todo do
      seen := seen.insert m
      let fresh := !pre.lDecls.contains m
      let some d := (if fresh then post else pre).lDecls.find? m | throw "unknown universe metavariable"
      ldecls := ldecls.push <| Json.arr #[nameJ m.name,toJson fresh,toJson d.index,toJson d.depth,
        toJson (← (pre.lAssignment.find? m).mapM level)]
  let cfg := cx.keyedConfig.config
  return Json.mkObj [("op",toJson op.toNat),("id",toJson idx),("ns",toJson elapsed),("pos",toJson pos),
    ("args",toJson inputs),("out",toJson res),("ok",ok),("locals",.arr locals),
    ("localInst",toJson (insts cx.localInstances)),("m",.arr mdecls),("u",.arr ldecls),
    ("me",.arr ems),("ue",.arr lus),("de",.arr delayed),("d",toJson pre.depth),
    ("ld",toJson pre.levelAssignDepth),("mode",toJson (toString cfg.transparency)),
    ("config",toJson cx.keyedConfig.key.toNat),("custom",toJson cx.customCanUnfoldPredicate?.isSome),
    ("zetaSet",toJson (cx.zetaDeltaSet.toList.map fun f => nameJ f.name)),
    ("univApproxActive",toJson cx.univApprox),("pending",toJson postponed),("cap",toJson maxSize),("md",toJson (← get).mdata),("nodes",.arr (← get).nodes)]

@[extern "loeb_emit_row"] opaque emitRow (line : @& String) : BaseIO Unit

unsafe def observe (op : UInt8) (args : Array Expr) (cap : Option Nat) (act : MetaM α)
    (result : α → Json × Option Expr) : MetaM α := do
  let i ← enter op
  try
    if i == 0 then return ← act
    let pre ← getMCtx
    let pending := !(← getPostponed).isEmpty
    let cx ← read
    let pos := (← getRef).getPos?.map (·.byteIdx) |>.getD 0
    let t ← IO.monoNanosNow
    let r ← try pure (.ok (← act) : Except Exception α) catch ex => pure (.error ex)
    let elapsed := (← IO.monoNanosNow) - t
    let (ok,out) := match r with
      | .ok v => result v
      | .error (.internal id _) => (Json.str (if id == isDefEqStuckExceptionId then "stuck" else "exception"),none)
      | .error (.error ..) => (Json.str "exception",none)
    let row := (encode op i.toNat elapsed cx pre (← getMCtx) args out ok cap pos pending).run' {}
    let j := match row with
      | .ok v => v
      | .error e => Json.mkObj [("op",toJson op.toNat),("id",toJson i.toNat),("unsupported",toJson e)]
    -- Keep the current module's instance boundary without duplicating the
    -- imported instance index in every row.
    let env ← getEnv
    let globals := env.toKernelEnv.constants.map₂.toList.filterMap fun (n, _) =>
      if isInstanceCore env n then some (nameJ n) else none
    let j := j.setObjVal! "moduleInst" (.arr globals.toArray)
    emitRow j.compress
    match r with
    | .ok v => return v
    | .error ex => throw ex
  finally leave op

@[export loeb_probe_eq] unsafe def eq (a b : Expr) (act : MetaM Bool) : MetaM Bool :=
  observe 0 #[a,b] none act fun v => (toJson v,none)
@[export loeb_probe_whnf] unsafe def wh (a : Expr) (act : MetaM Expr) : MetaM Expr :=
  observe 1 #[a] none act fun v => (toJson true,some v)
@[export loeb_probe_instance] unsafe def tc (a : Expr) (cap : Option Nat) (act : MetaM (Option Expr)) : MetaM (Option Expr) :=
  observe 2 #[a] cap act fun v => (toJson v.isSome,v)
end LoebTrace

unsafe def main (args : List String) : IO UInt32 := do
  let [file, mod, a,b,c,x,y,z] := args | throw <| IO.userError "FILE MODULE N0 N1 N2 Q0 Q1 Q2"
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let opts := ({} : Options).setBool `Elab.async false
  let src ← IO.FS.readFile file
  LoebTrace.start a.toNat!.toUInt64 b.toNat!.toUInt64 c.toNat!.toUInt64 x.toNat!.toUInt64 y.toNat!.toUInt64 z.toNat!.toUInt64
  let env ← Lean.Elab.runFrontend src opts file mod.toName
  LoebTrace.stop
  return if env.isSome then 0 else 1
