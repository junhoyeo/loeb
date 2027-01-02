import Lean
import TacticAdapter
import FileRuntime

open Lean

namespace Loeb.Worker

/-! ### Little-endian binary codec (wire v1) -/

structure Writer where
  buf : ByteArray := .empty

namespace Writer

def putU8 (w : Writer) (x : UInt8) : Writer :=
  ⟨w.buf.push x⟩

def putU32 (w : Writer) (x : UInt32) : Writer :=
  let b := w.buf
    |>.push (x.toUInt8)
    |>.push ((x >>> 8).toUInt8)
    |>.push ((x >>> 16).toUInt8)
    |>.push ((x >>> 24).toUInt8)
  ⟨b⟩

def putU64 (w : Writer) (x : UInt64) : Writer :=
  let b := w.buf
    |>.push (x.toUInt8)
    |>.push ((x >>> 8).toUInt8)
    |>.push ((x >>> 16).toUInt8)
    |>.push ((x >>> 24).toUInt8)
    |>.push ((x >>> 32).toUInt8)
    |>.push ((x >>> 40).toUInt8)
    |>.push ((x >>> 48).toUInt8)
    |>.push ((x >>> 56).toUInt8)
  ⟨b⟩

def putStr (w : Writer) (s : String) : Writer :=
  let bs := s.toUTF8
  ⟨(w.putU32 bs.size.toUInt32).buf ++ bs⟩

def putName (w : Writer) (n : Name) : Writer :=
  let rec limbs (acc : List (Sum String Nat)) : Name → List (Sum String Nat)
    | .anonymous => acc
    | .str p s => limbs (.inl s :: acc) p
    | .num p k => limbs (.inr k :: acc) p
  let ls := limbs [] n
  ls.foldl (init := w.putU32 ls.length.toUInt32) fun w limb =>
    match limb with
    | .inl s => (w.putU8 0).putStr s
    | .inr k => (w.putU8 1).putU64 k.toUInt64

partial def putLevel (w : Writer) : Level → Writer
  | .zero => w.putU8 0
  | .succ l => (w.putU8 1).putLevel l
  | .max a b => ((w.putU8 2).putLevel a).putLevel b
  | .imax a b => ((w.putU8 3).putLevel a).putLevel b
  | .param n => (w.putU8 4).putName n
  | .mvar id => (w.putU8 5).putName id.name

private def biToU8 : BinderInfo → UInt8
  | .default => 0
  | .implicit => 1
  | .strictImplicit => 2
  | .instImplicit => 3

private partial def encodeExpr (e : Expr) (nodes : Array ByteArray) (memo : Std.HashMap Expr UInt32) :
    (UInt32 × Array ByteArray × Std.HashMap Expr UInt32) :=
  let e := match e with | .mdata _ inner => inner | other => other
  if let some idx := memo.get? e then
    (idx, nodes, memo)
  else
    match e with
    | .mdata _ inner => encodeExpr inner nodes memo
    | .bvar i =>
      let nw := ((Writer.mk .empty).putU8 0).putU64 i.toUInt64
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .fvar id =>
      let nw := ((Writer.mk .empty).putU8 1).putName id.name
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .mvar id =>
      let nw := ((Writer.mk .empty).putU8 2).putName id.name
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .sort l =>
      let nw := ((Writer.mk .empty).putU8 3).putLevel l
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .const n ls =>
      let nw := ((Writer.mk .empty).putU8 4).putName n |>.putU32 ls.length.toUInt32
      let nw := ls.foldl (init := nw) fun acc l => acc.putLevel l
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .app fn arg =>
      let (fi, nodes, memo) := encodeExpr fn nodes memo
      let (ai, nodes, memo) := encodeExpr arg nodes memo
      let nw := (((Writer.mk .empty).putU8 5).putU32 fi).putU32 ai
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .lam n ty body bi =>
      let (ti, nodes, memo) := encodeExpr ty nodes memo
      let (bi_i, nodes, memo) := encodeExpr body nodes memo
      let nw := (((((Writer.mk .empty).putU8 6).putName n).putU8 (biToU8 bi)).putU32 ti).putU32 bi_i
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .forallE n ty body bi =>
      let (ti, nodes, memo) := encodeExpr ty nodes memo
      let (bi_i, nodes, memo) := encodeExpr body nodes memo
      let nw := (((((Writer.mk .empty).putU8 7).putName n).putU8 (biToU8 bi)).putU32 ti).putU32 bi_i
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .letE n ty val body nondep =>
      let (ti, nodes, memo) := encodeExpr ty nodes memo
      let (vi, nodes, memo) := encodeExpr val nodes memo
      let (bi_i, nodes, memo) := encodeExpr body nodes memo
      let nw := ((((((Writer.mk .empty).putU8 8).putName n).putU32 ti).putU32 vi).putU32 bi_i).putU8 (if nondep then 1 else 0)
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .lit (.natVal n) =>
      let nw := ((Writer.mk .empty).putU8 9).putStr (toString n)
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .lit (.strVal s) =>
      let nw := ((Writer.mk .empty).putU8 10).putStr s
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)
    | .proj sn idx' s =>
      let (si, nodes, memo) := encodeExpr s nodes memo
      let nw := ((((Writer.mk .empty).putU8 11).putName sn).putU64 idx'.toUInt64).putU32 si
      let idx := nodes.size.toUInt32
      (idx, nodes.push nw.buf, memo.insert e idx)

/-- Encode `Expr` as a deduplicated bottom-up DAG table, stripping `.mdata`. -/
def putExpr (w : Writer) (root : Expr) : Writer := Id.run do
  let (rootIdx, finalNodes, _) := encodeExpr root #[] {}
  let mut out := w.putU32 finalNodes.size.toUInt32
  for nb in finalNodes do
    out := ⟨out.buf ++ nb⟩
  return out.putU32 rootIdx

private def spanOfInfo : SourceInfo → (UInt64 × UInt64)
  | .original _ pos _ endPos => (pos.byteIdx.toUInt64, endPos.byteIdx.toUInt64)
  | .synthetic pos endPos true => (pos.byteIdx.toUInt64, endPos.byteIdx.toUInt64)
  | _ => (0, 0)

partial def putSyntax (w : Writer) : Syntax → Writer
  | .missing => w.putU8 0
  | .atom info val =>
    let (a, b) := spanOfInfo info
    (((w.putU8 1).putU64 a).putU64 b).putStr val
  | .ident info raw val preresolved =>
    let (a, b) := spanOfInfo info
    let rawStr := raw.toString
    let w := ((((w.putU8 2).putU64 a).putU64 b).putStr rawStr).putName val
    let w := w.putU32 preresolved.length.toUInt32
    preresolved.foldl (init := w) fun acc pr =>
      match pr with
      | .namespace n => (acc.putU8 0).putName n
      | .decl n fields =>
        let acc := ((acc.putU8 1).putName n).putU32 fields.length.toUInt32
        fields.foldl (init := acc) fun a f => a.putStr f
  | .node info kind args =>
    let (a, b) := spanOfInfo info
    let w := ((((w.putU8 3).putU64 a).putU64 b).putName kind).putU32 args.size.toUInt32
    args.foldl (init := w) fun acc child => acc.putSyntax child

def putArray (w : Writer) (xs : Array α) (f : Writer → α → Writer) : Writer :=
  xs.foldl (init := w.putU32 xs.size.toUInt32) f

def putList (w : Writer) (xs : List α) (f : Writer → α → Writer) : Writer :=
  xs.foldl (init := w.putU32 xs.length.toUInt32) f

def putOption (w : Writer) (o : Option α) (f : Writer → α → Writer) : Writer :=
  match o with
  | none => w.putU8 0
  | some x => f (w.putU8 1) x

def putAux (w : Writer) (a : Loeb.Runtime.AuxTheorem) : Writer :=
  let w := w.putName a.name
  let w := w.putList a.levelParams putName
  let w := w.putExpr a.type
  let w := w.putExpr a.value
  let w := w.putU64 a.cached.toUInt64
  w.putArray a.data (fun acc n => acc.putU64 n.toUInt64)

def putResidual (w : Writer) (r : Loeb.Runtime.Residual) : Writer :=
  let w := (w.putU64 r.position.toUInt64).putU64 r.natural.toUInt64
  let w := w.putArray r.locals (fun acc n => acc.putU64 n.toUInt64)
  w.putArray r.values putExpr

def putAnswer (w : Writer) (a : Loeb.Runtime.Answer) : Writer :=
  let w := w.putExpr a.value
  let w := w.putExpr a.type
  let w := w.putArray a.remaining putResidual
  let w := w.putArray a.aux putAux
  let w := w.putU64 a.auxIdx.toUInt64
  let w := w.putArray a.levels putName
  w.putStr a.logged

def putFound (w : Writer) (f : Loeb.FileRuntime.Found) : Writer :=
  let w := (w.putU8 f.kind.toUInt8).putU8 f.safety.toUInt8
  let w := w.putList f.levelParams putName
  let w := w.putExpr f.type
  w.putOption f.value putExpr

end Writer

structure Reader where
  buf : ByteArray
  pos : Nat

abbrev DecodeM := StateT Reader (Except String)

namespace Reader

def getU8 : DecodeM UInt8 := do
  let r ← get
  if r.pos >= r.buf.size then throw "unexpected EOF (u8)"
  let b := r.buf.get! r.pos
  set { r with pos := r.pos + 1 }
  return b

def getU32 : DecodeM UInt32 := do
  let b0 ← getU8; let b1 ← getU8; let b2 ← getU8; let b3 ← getU8
  return b0.toUInt32 ||| (b1.toUInt32 <<< 8) ||| (b2.toUInt32 <<< 16) ||| (b3.toUInt32 <<< 24)

def getU64 : DecodeM UInt64 := do
  let lo ← getU32
  let hi ← getU32
  return lo.toUInt64 ||| (hi.toUInt64 <<< 32)

def getBytes (n : Nat) : DecodeM ByteArray := do
  let r ← get
  if r.pos + n > r.buf.size then throw s!"unexpected EOF (bytes {n})"
  let out := r.buf.extract r.pos (r.pos + n)
  set { r with pos := r.pos + n }
  return out

def getStr : DecodeM String := do
  let n := (← getU32).toNat
  let bs ← getBytes n
  match String.fromUTF8? bs with
  | some s => return s
  | none => throw "invalid UTF-8 string"

def getName : DecodeM Name := do
  let n := (← getU32).toNat
  let mut acc := Name.anonymous
  for _ in [0:n] do
    let tag ← getU8
    match tag with
    | 0 => acc := Name.str acc (← getStr)
    | 1 => acc := Name.num acc (← getU64).toNat
    | _ => throw s!"invalid name limb tag {tag}"
  return acc

partial def getLevel (depth : Nat := 0) : DecodeM Level := do
  if depth > 512 then throw "level depth exceeded"
  let tag ← getU8
  match tag with
  | 0 => return .zero
  | 1 => return .succ (← getLevel (depth + 1))
  | 2 => return .max (← getLevel (depth + 1)) (← getLevel (depth + 1))
  | 3 => return .imax (← getLevel (depth + 1)) (← getLevel (depth + 1))
  | 4 => return .param (← getName)
  | 5 => return .mvar ⟨← getName⟩
  | _ => throw s!"invalid level tag {tag}"

private def u8ToBi : UInt8 → DecodeM BinderInfo
  | 0 => return .default
  | 1 => return .implicit
  | 2 => return .strictImplicit
  | 3 => return .instImplicit
  | t => throw s!"invalid binder info {t}"

private def parseNatDecimal (s : String) : DecodeM Nat := do
  match s.toNat? with
  | some n => return n
  | none => throw s!"invalid nat literal: {s}"

def getExpr : DecodeM Expr := do
  let count := (← getU32).toNat
  if count > 4000000 then throw s!"expr table too large: {count}"
  let mut table : Array Expr := Array.mkEmpty count
  let ref (tbl : Array Expr) (i : UInt32) : DecodeM Expr := do
    if h : i.toNat < tbl.size then return tbl[i.toNat]
    else throw s!"expr ref out of bounds: {i} >= {tbl.size}"
  for _ in [0:count] do
    let tag ← getU8
    let e ← match tag with
      | 0 => pure <| Expr.bvar (← getU64).toNat
      | 1 => pure <| Expr.fvar ⟨← getName⟩
      | 2 => pure <| Expr.mvar ⟨← getName⟩
      | 3 => pure <| Expr.sort (← getLevel)
      | 4 =>
        let n ← getName
        let k := (← getU32).toNat
        let mut ls : List Level := []
        for _ in [0:k] do ls := (← getLevel) :: ls
        pure <| Expr.const n ls.reverse
      | 5 =>
        let fi ← getU32; let ai ← getU32
        pure <| Expr.app (← ref table fi) (← ref table ai)
      | 6 =>
        let n ← getName; let bi ← u8ToBi (← getU8)
        let ti ← getU32; let bdi ← getU32
        pure <| Expr.lam n (← ref table ti) (← ref table bdi) bi
      | 7 =>
        let n ← getName; let bi ← u8ToBi (← getU8)
        let ti ← getU32; let bdi ← getU32
        pure <| Expr.forallE n (← ref table ti) (← ref table bdi) bi
      | 8 =>
        let n ← getName
        let ti ← getU32; let vi ← getU32; let bdi ← getU32
        let nd ← getU8
        pure <| Expr.letE n (← ref table ti) (← ref table vi) (← ref table bdi) (nd != 0)
      | 9 => pure <| Expr.lit (.natVal (← parseNatDecimal (← getStr)))
      | 10 => pure <| Expr.lit (.strVal (← getStr))
      | 11 =>
        let sn ← getName; let idx ← getU64; let si ← getU32
        pure <| Expr.proj sn idx.toNat (← ref table si)
      | _ => throw s!"invalid expr tag {tag}"
    table := table.push e
  let root ← getU32
  ref table root

private def skipSpace (src : String) (pos : Nat) : Nat := Id.run do
  let mut p := pos
  let bytes := src.toUTF8
  let len := bytes.size
  while p < len do
    let c := bytes.get! p
    if c == 32 || c == 9 || c == 10 || c == 13 then
      p := p + 1
    else
      break
  return p

partial def getSyntax (src : String) (depth : Nat := 0) : DecodeM Syntax := do
  if depth > 512 then throw "syntax depth exceeded"
  let tag ← getU8
  match tag with
  | 0 => return .missing
  | 1 =>
    let a := (← getU64).toNat; let b := (← getU64).toNat
    let val ← getStr
    let info :=
      if b > 0 && b <= src.utf8ByteSize && a <= b then
        let after := skipSpace src b
        SourceInfo.original ⟨src, ⟨a⟩, ⟨a⟩⟩ ⟨a⟩ ⟨src, ⟨b⟩, ⟨after⟩⟩ ⟨b⟩
      else SourceInfo.none
    return .atom info val
  | 2 =>
    let a := (← getU64).toNat; let b := (← getU64).toNat
    let raw ← getStr; let val ← getName
    let npre := (← getU32).toNat
    let mut pre : List Syntax.Preresolved := []
    for _ in [0:npre] do
      let pt ← getU8
      match pt with
      | 0 => pre := .namespace (← getName) :: pre
      | 1 =>
        let dn ← getName
        let nf := (← getU32).toNat
        let mut fs : List String := []
        for _ in [0:nf] do fs := (← getStr) :: fs
        pre := .decl dn fs.reverse :: pre
      | _ => throw s!"invalid preresolved tag {pt}"
    let info :=
      if b > 0 && b <= src.utf8ByteSize && a <= b then
        let after := skipSpace src b
        SourceInfo.original ⟨src, ⟨a⟩, ⟨a⟩⟩ ⟨a⟩ ⟨src, ⟨b⟩, ⟨after⟩⟩ ⟨b⟩
      else SourceInfo.none
    return .ident info raw.toRawSubstring val pre.reverse
  | 3 =>
    let _ ← getU64; let _ ← getU64
    let kind ← getName
    let argc := (← getU32).toNat
    let mut args : Array Syntax := Array.mkEmpty argc
    for _ in [0:argc] do
      args := args.push (← getSyntax src (depth + 1))
    return .node .none kind args
  | _ => throw s!"invalid syntax tag {tag}"

def getArray (f : DecodeM α) : DecodeM (Array α) := do
  let n := (← getU32).toNat
  let mut out : Array α := Array.mkEmpty n
  for _ in [0:n] do out := out.push (← f)
  return out

def getList (f : DecodeM α) : DecodeM (List α) := do
  return (← getArray f).toList

def getOption (f : DecodeM α) : DecodeM (Option α) := do
  let tag ← getU8
  match tag with
  | 0 => return none
  | 1 => return some (← f)
  | _ => throw s!"invalid option tag {tag}"

def getAux : DecodeM Loeb.Runtime.AuxTheorem := do
  let name ← getName
  let levelParams ← getList getName
  let type ← getExpr
  let value ← getExpr
  let cached := (← getU64).toNat
  let data ← getArray (return (← getU64).toNat)
  return ⟨name, levelParams, type, value, cached, data⟩

def getScope : DecodeM Loeb.Runtime.DispatchScope := do
  let currNamespace ← getName
  let quotation ← getName
  let opens ← getList do
    let tag ← getU8
    match tag with
    | 0 => return OpenDecl.simple (← getName) (← getList getName)
    | 1 => return OpenDecl.explicit (← getName) (← getName)
    | _ => throw s!"invalid open tag {tag}"
  let activeScopes ← getArray getName
  let opts ← getArray (do return (← getName, ← getStr))
  let universes ← getList getName
  let nextScope := (← getU64).toNat
  let declName ← getName
  let parentIdxs ← getList (return (← getU64).toNat)
  let auxIdx := (← getU64).toNat
  let exporting := (← getU64).toNat
  let aux ← getArray getAux
  let classical := (← getU64).toNat
  let lifted := (← getU64).toNat
  return ⟨currNamespace, quotation, opens, activeScopes, opts, universes, nextScope,
          declName, parentIdxs, auxIdx, exporting, aux, classical, lifted⟩

def getDecl : DecodeM Declaration := do
  let name ← getName
  let us ← getList getName
  let ty ← getExpr
  let kind := (← getU8).toNat
  let val ← getOption getExpr
  let height := (← getU64).toNat
  let hint := (← getU64).toNat
  match Loeb.FileRuntime.makeDecl name us ty kind val height hint with
  | some d => return d
  | none => throw s!"unsupported direct declaration kind {kind} for {name}"

def getDefMode : DecodeM Loeb.FileRuntime.DefMode := do
  let isAbbrev := (← getU64).toNat
  let isNoncomputable := (← getU64).toNat
  let isHidden := (← getU64).toNat
  return ⟨isAbbrev, isNoncomputable, isHidden⟩

end Reader

/-! ### Frame I/O -/

def readExact (s : IO.FS.Stream) (n : Nat) : IO (Option ByteArray) := do
  if n == 0 then return some .empty
  let mut out : ByteArray := ByteArray.emptyWithCapacity n
  while out.size < n do
    let chunk ← s.read (n - out.size).toUSize
    if chunk.isEmpty then
      if out.size == 0 then return none
      throw <| IO.userError "truncated RPC frame"
    out := out ++ chunk
  return some out

def readFrame (s : IO.FS.Stream) : IO (Option ByteArray) := do
  let some hdr ← readExact s 4 | return none
  let len := hdr[0]!.toNat ||| (hdr[1]!.toNat <<< 8) ||| (hdr[2]!.toNat <<< 16) ||| (hdr[3]!.toNat <<< 24)
  if len > 268435456 then throw <| IO.userError s!"RPC frame too large: {len}"
  readExact s len

def writeFrame (s : IO.FS.Stream) (payload : ByteArray) : IO Unit := do
  let len := payload.size.toUInt32
  let hdr := (Writer.mk .empty).putU32 len |>.buf
  s.write hdr
  if payload.size > 0 then s.write payload
  s.flush

/-! ### RPC Loop -/

structure WorkerState where
  session : Option Loeb.FileRuntime.Session := none
  source : String := ""
  undo : List Loeb.FileRuntime.Session := []

private def checkDiff (old new : Loeb.FileRuntime.Session) (expected : Array Name) (diffKind : Nat) : IO Unit := do
  if let some odd := Loeb.FileRuntime.difference old new expected diffKind then
    if Loeb.FileRuntime.isAxiom new odd then
      throw <| IO.Error.unsupportedOperation 0 s!"a command adds the axiom {odd}"
    throw <| IO.Error.unsupportedOperation 0 s!"compiled command added a different declaration set: {odd}"

private def runDecode (m : DecodeM α) (buf : ByteArray) (pos : Nat := 1) : IO α := do
  match m.run ⟨buf, pos⟩ with
  | .ok (v, _) => return v
  | .error e => throw <| IO.Error.unsupportedOperation 0 s!"wire decode error: {e}"

unsafe def handleReq (st : IO.Ref WorkerState) (frame : ByteArray) : IO ByteArray := do
  if frame.size == 0 then throw <| IO.Error.unsupportedOperation 0 "empty RPC frame"
  let op := frame.get! 0
  let errOut (kind : UInt8) (msg : String) : ByteArray :=
    ((Writer.mk .empty).putU8 1).putU8 kind |>.putStr msg |>.buf
  let okOut (w : Writer) : ByteArray := w.buf
  let okEmpty : ByteArray := ((Writer.mk .empty).putU8 0).buf
  try
    match op with
    | 1 => -- BEGIN_FILE
      let (src, path, modName, roots, files) ← runDecode (do
        let s ← Reader.getStr; let p ← Reader.getStr; let m ← Reader.getName
        let rs ← Reader.getArray Reader.getStr
        let r ← get
        let fs ← if r.pos < r.buf.size then
          Reader.getArray (do
            let mn ← Reader.getName
            let olean ← Reader.getArray Reader.getStr
            let ir ← Reader.getArray Reader.getStr
            return (mn, #[olean.map System.FilePath.mk, ir.map System.FilePath.mk]))
        else pure #[]
        return (s, p, m, rs, fs)) frame
      Lean.searchPathRef.set (roots.toList.map System.FilePath.mk)
      let sess ← Loeb.FileRuntime.beginFile src path modName files
      st.set { session := some sess, source := src, undo := [] }
      return okEmpty
    | 2 => -- COMMIT_DIRECT
      let ws ← st.get
      let some old := ws.session | return errOut 4 "worker session not started"
      let (pos, ds, main, cached, rules, prot, attrs, inst, isRfl, mode, sets, expected, diffKind) ← runDecode (do
        let pos := (← Reader.getU64).toNat
        let ds ← Reader.getArray Reader.getDecl
        let main ← Reader.getName
        let cached ← Reader.getArray Reader.getName
        let rules ← Reader.getArray Reader.getName
        let prot := (← Reader.getU8).toNat
        let attrs ← Reader.getSyntax ws.source
        let inst ← Reader.getSyntax ws.source
        let isRfl := (← Reader.getU8).toNat
        let mode ← Reader.getOption Reader.getDefMode
        let sets ← Reader.getArray (Reader.getSyntax ws.source)
        let expected ← Reader.getArray Reader.getName
        let diffKind := (← Reader.getU8).toNat
        return (pos, ds, main, cached, rules, prot, attrs, inst, isRfl, mode, sets, expected, diffKind)) frame
      let cand ← Loeb.FileRuntime.add old pos ds main cached rules prot attrs inst isRfl mode sets
      checkDiff old cand expected diffKind
      st.set { ws with session := some cand }
      return okEmpty
    | 3 => -- COMMIT_VARS
      let ws ← st.get
      let some old := ws.session | return errOut 4 "worker session not started"
      let (pos, stx, scope, expected, diffKind) ← runDecode (do
        let pos := (← Reader.getU64).toNat
        let stx ← Reader.getSyntax ws.source
        let scope := (← Reader.getU64).toNat
        let expected ← Reader.getArray Reader.getName
        let diffKind := (← Reader.getU8).toNat
        return (pos, stx, scope, expected, diffKind)) frame
      let cand ← Loeb.FileRuntime.addVariables old pos stx scope
      checkDiff old cand expected diffKind
      st.set { ws with session := some cand }
      return okEmpty
    | 4 => -- COMMIT_REPLAY
      let ws ← st.get
      let some old := ws.session | return errOut 4 "worker session not started"
      let (pos, stx, expected, diffKind) ← runDecode (do
        let pos := (← Reader.getU64).toNat
        let stx ← Reader.getSyntax ws.source
        let expected ← Reader.getArray Reader.getName
        let diffKind := (← Reader.getU8).toNat
        return (pos, stx, expected, diffKind)) frame
      let cand ← Loeb.FileRuntime.replay old pos stx
      checkDiff old cand expected diffKind
      let founds := expected.map fun n => Loeb.FileRuntime.findDecl cand n
      st.set { ws with session := some cand }
      let w := ((Writer.mk .empty).putU8 0).putArray founds (fun acc o => acc.putOption o Writer.putFound)
      return okOut w
    | 5 => -- RUN_REGISTERED
      let ws ← st.get
      let some sess := ws.session | return errOut 4 "worker session not started"
      let (target, hidden, scope, stx, isTerm, hasExpected) ← runDecode (do
        let target ← Reader.getExpr
        let hidden ← Reader.getArray (return (← Reader.getU8) != 0)
        let scope ← Reader.getScope
        let stx ← Reader.getSyntax ws.source
        let isTerm := (← Reader.getU8) != 0
        let hasExpected := (← Reader.getU8) != 0
        return (target, hidden, scope, stx, isTerm, hasExpected)) frame
      let ans ← Loeb.Runtime.runRegistered (Loeb.FileRuntime.environment sess) target hidden scope stx isTerm hasExpected
      let w := ((Writer.mk .empty).putU8 0).putAnswer ans
      return okOut w
    | 6 => -- RUN_MACRO
      let ws ← st.get
      let some sess := ws.session | return errOut 4 "worker session not started"
      let (scope, decl, stx) ← runDecode (do
        let scope ← Reader.getScope
        let decl ← Reader.getName
        let stx ← Reader.getSyntax ws.source
        return (scope, decl, stx)) frame
      let (out?, next) ← Loeb.Runtime.runRegisteredMacro (Loeb.FileRuntime.environment sess) scope decl stx
      let w := (((Writer.mk .empty).putU8 0).putOption out? Writer.putSyntax).putU64 next.toUInt64
      return okOut w
    | 7 => -- UNDO_BEGIN
      let ws ← st.get
      let some sess := ws.session | return okEmpty
      st.set { ws with undo := sess :: ws.undo }
      return okEmpty
    | 8 => -- UNDO_KEEP
      let ws ← st.get
      match ws.undo with
      | _ :: rest => st.set { ws with undo := rest }
      | [] => pure ()
      return okEmpty
    | 9 => -- UNDO_RESTORE
      let ws ← st.get
      match ws.undo with
      | prev :: rest => st.set { ws with session := some prev, undo := rest }
      | [] => pure ()
      return okEmpty
    | 10 => -- SHUTDOWN
      return okEmpty
    | _ =>
      return errOut 4 s!"unknown worker opcode {op}"
  catch ex =>
    match ex with
    | .unsupportedOperation _ msg => return errOut 4 msg
    | .userError msg => return errOut 18 msg
    | other => return errOut 4 (toString other)

unsafe def mainUnsafe : IO Unit := do
  let protoIn ← IO.getStdin
  let protoOut ← IO.getStdout
  let errStream ← IO.getStderr
  let st ← IO.mkRef ({} : WorkerState)
  let rec loop : IO Unit := do
    let some frame ← readFrame protoIn | return ()
    let op := if frame.size > 0 then frame.get! 0 else 0
    let reply ← IO.withStdout errStream (handleReq st frame)
    writeFrame protoOut reply
    if op == 10 then return ()
    loop
  loop

@[implemented_by mainUnsafe]
opaque mainImpl : IO Unit

end Loeb.Worker

def main : IO Unit := Loeb.Worker.mainImpl
