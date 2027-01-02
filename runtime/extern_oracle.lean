import Lean

-- Each checksum covers 128 reproducible input pairs, including zero divisors,
-- sign changes, values crossing the immediate boundary and values over 128 bits.
def Int.toUInt64 (x : Int) : UInt64 := (x % (2^64)).toNat.toUInt64

def step (x : UInt64) := x * 6364136223846793005 + 1442695040888963407
def mix (h v : UInt64) := (h ^^^ v) * 1099511628211
def flag (b : Bool) : UInt64 := if b then 1 else 0
def number (x : UInt64) (i : Nat) : Nat := if i % 4 == 0 then x.toNat else x.toNat <<< (i % 81)
def digest (f : Nat → UInt64 → UInt64 → UInt64) : UInt64 := Id.run do
  let mut h := 17
  let mut x := (19 : UInt64)
  for i in [:128] do
    x := step x
    let y := step x
    h := mix h (f i x (if i % 13 == 0 then 0 else y))
    x := y
  return h

def natOps (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let a := number x i
  let b := number y (i+7)
  let n := (y % 33).toNat
  return #[(a+b).toUInt64,(a-b).toUInt64,(a*b).toUInt64,(a/b).toUInt64,(a%b).toUInt64,
    (a &&& b).toUInt64,(a ||| b).toUInt64,(a ^^^ b).toUInt64,(a.gcd b).toUInt64,(a >>> n).toUInt64,
    flag (a==b),flag (a<b),flag (a≤b),(a <<< n).toUInt64,(a^(n%4)).toUInt64,0,
    a.pred.toUInt64,a.succ.toUInt64,a.log2.toUInt64,(Int.ofNat a).toUInt64]

def intOps (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let a := (if i%2==0 then 1 else -1 : Int) * Int.ofNat (number x i)
  let b := (if i%3==0 then 1 else -1 : Int) * Int.ofNat (number y (i+7))
  return #[(a+b).toUInt64,(a-b).toUInt64,(a*b).toUInt64,(a.tdiv b).toUInt64,(a.tmod b).toUInt64,
    (a.ediv b).toUInt64,(a.emod b).toUInt64,flag (a==b),flag (a<b),flag (a≤b),(-a).toUInt64,
    flag (a≥0),a.natAbs.toUInt64,(Int.negSucc a.natAbs).toUInt64]

def wordOps (width : Nat) (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let m : UInt64 := ((2^width)-1 : Nat).toUInt64
  let a := x &&& m
  let b := y &&& m
  let n := (number x i).toUInt64
  return #[a+b,a-b,a*b,a/b,a%b,a &&& b,a ||| b,a ^^^ b,a <<< (b % width.toUInt64),
    a >>> (b % width.toUInt64),flag (a==b),flag (a<b),flag (a≤b),mixHash a b,~~~a,-a,
    a.log2,a,n,n,a &&& 255,a &&& 65535,a &&& 4294967295,a,a].map (· &&& m)

def printGroup (f : Nat → UInt64 → UInt64 → Array UInt64) (arity : Nat) : IO Unit := do
  IO.println <| String.intercalate " " <| (List.range arity).map fun op => toString (digest fun i x y => (f i x y)[op]!)

def strings (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let pool := #["", "abc", "가나🙂", "a\x00b", "éxλ"]
  let s := pool[x.toNat % pool.size]!
  let t := pool[y.toNat % pool.size]!
  let b : String.Pos.Raw := ⟨i%17⟩
  let e : String.Pos.Raw := ⟨y.toNat%19⟩
  return #[s.utf8ByteSize.toUInt64,s.length.toUInt64,(s++t).hash,flag (s==t),flag (s<t),
    (match compare s t with | .lt => 0 | .eq => 1 | .gt => 2),flag (String.Pos.Raw.isValid s b),
    (String.Pos.Raw.get s b).toNat.toUInt64,(String.Pos.Raw.next s b).byteIdx.toUInt64,
    (String.Pos.Raw.prev s b).byteIdx.toUInt64,(String.Pos.Raw.extract s b e).hash]

def floatOps (single : Bool) (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let edges : Array UInt64 := if single then #[0,2147483648,2139095040,4286578688,2143289344,1] else
    #[0,9223372036854775808,9218868437227405312,18442240474082181120,9221120237041090560,1]
  let bits := if i%7==0 then edges[(i/7)%edges.size]! else x
  if single then
    let a := Float32.ofBits bits.toUInt32
    let b := Float32.ofBits y.toUInt32
    let key := fun (z : Float32) => if z.isNaN then 2143289344 else z.toBits.toUInt64
    return #[key (a+b),key (a-b),key (a*b),key (a/b),flag (a==b),flag (a<b),flag (a≤b),key (-a),a.toBits.toUInt64,
      a.toBits.toUInt64,a.toString.hash,flag a.isNaN,flag a.isInf,flag a.isFinite]
  else
    let a := Float.ofBits bits
    let b := Float.ofBits y
    let key := fun (z : Float) => if z.isNaN then 9221120237041090560 else z.toBits
    return #[key (a+b),key (a-b),key (a*b),key (a/b),flag (a==b),flag (a<b),flag (a≤b),key (-a),a.toBits,
      a.toBits,a.toString.hash,flag a.isNaN,flag a.isInf,flag a.isFinite]

def metadata (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let d : UInt64 := Lean.Expr.mkData x (y.toNat%1048576) (x%512).toUInt32 (i%2==0) (i%3==0) (i%5==0) (i%7==0)
  let app : UInt64 := Lean.Expr.mkAppData x y
  let lvl : UInt64 := Lean.Level.mkData x (y.toNat%16777216) (i%2==0) (i%3==0)
  return #[d,app,lvl]

def containers (i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let n := i%23
  let j := y.toNat % (n+1)
  let mut arr := Array.replicate n x
  let original := arr
  arr := arr.push y
  let v := arr[j]!
  arr := arr.set! j (v+1)
  let mut sum := arr.foldl mix 17
  sum := original.foldl mix sum
  let b := ByteArray.mk ((Array.replicate n x.toUInt8).push y.toUInt8)
  let b2 := b.set! j (x+y).toUInt8
  let fs := FloatArray.mk ((Array.replicate n (Float.ofBits x)).push (Float.ofBits y))
  let fs2 := fs.set! j (Float.ofBits (x+y))
  let ref := Id.run do
    return runST fun σ => do
      let r : ST.Ref σ UInt64 ← ST.mkRef x
      let old ← r.swap y
      let val ← r.get
      return mix old val
  return #[sum,b2.data.foldl (fun h a => mix h a.toUInt64) 17,
    fs2.data.foldl (fun h a => mix h a.toBits) 17,ref]

def signedOps (width i : Nat) (x y : UInt64) : Array UInt64 := Id.run do
  let mod : Nat := 2^width
  let signed := fun (v : UInt64) => let n := v.toNat % mod; if n ≥ mod/2 then (n : Int)-mod else (n : Int)
  let a := signed x
  let b := signed y
  let mask := (mod-1).toUInt64
  let w := x &&& mask
  let v := y &&& mask
  let mag := number x i
  let z := (if i%2==0 then 1 else -1 : Int) * Int.ofNat mag
  let ar := #[w+v,w-v,w*v,(a.tdiv b).toUInt64,(a.tmod b).toUInt64,w &&& v,w ||| v,w ^^^ v,
    w <<< (v%width.toUInt64),(a >>> (v.toNat%width)).toUInt64,
    flag (a==b),flag (a<b),flag (a≤b),0,~~~w,(-a).toUInt64,a.natAbs.toUInt64,a.toUInt64,z.toUInt64,mag.toUInt64]
  return (ar.mapIdx fun j q => if j == 17 then q else q &&& mask) ++
    #[a.toUInt64 &&& 255,a.toUInt64 &&& 65535,a.toUInt64 &&& 4294967295,a.toUInt64,a.toUInt64]

def memcmpSample (i : Nat) (x y : UInt64) : UInt64 := Id.run do
  let a := "éλ\x00abcd🙂"
  let b := if i%2==0 then a else "àλ\x00abXd🙂"
  let l := x.toNat%(a.utf8ByteSize+1)
  let r := if i%3==0 then l else y.toNat%(b.utf8ByteSize+1)
  let n := (x.toNat / 23)%(min (a.utf8ByteSize-l) (b.utf8ByteSize-r)+1)
  let lp : String.Pos.Raw := ⟨l⟩
  let rp : String.Pos.Raw := ⟨r⟩
  let len : String.Pos.Raw := ⟨n⟩
  if hl : len.offsetBy lp ≤ a.rawEndPos then
    if hr : len.offsetBy rp ≤ b.rawEndPos then
      return flag (String.Slice.Pattern.Internal.memcmpStr a b lp rp len hl hr)
  panic! "invalid reference range"

def containsSample (_ : Nat) (x y : UInt64) : UInt64 := Id.run do
  let s := #["", "abc", "가나🙂", "a\x00b", "éxλ"][x.toNat%5]!
  let c := Char.ofNat (#[0,97,98,44032,128578,233,955,769][y.toNat%8]!)
  return flag (String.Internal.contains s c)

def setSample (i : Nat) (x y : UInt64) : UInt64 := Id.run do
  let s := #["", "abc", "가나🙂", "a\x00b", "éxλ", "🙂aé"][x.toNat%6]!
  let offset := if i%13==0 then 2^80 else y.toNat%(s.utf8ByteSize+2)
  let c := Char.ofNat (#[0,65,97,233,44032,128578][i%6]!)
  return (String.Pos.Raw.set s ⟨offset⟩ c).hash

def posOfSample (_ : Nat) (x y : UInt64) : UInt64 := Id.run do
  let s := #["", "aba", "한글🙂한", "a\x00b", "éxλ", "🙂é🙂"][x.toNat%6]!
  let c := Char.ofNat (#[0,97,98,0xd55c,128578,233,955,769][y.toNat%8]!)
  return (String.Internal.posOf s c).byteIdx.toUInt64

def pushnSample (i : Nat) (x y : UInt64) : UInt64 := Id.run do
  let s := #["", "가나", "a\x00b"][x.toNat%3]!
  let c := Char.ofNat (#[0,65,233,44032,128578][i%5]!)
  return (String.Internal.pushn s c (y.toNat%21)).hash

def main : IO Unit := do
  printGroup natOps 20
  printGroup intOps 14
  for w in [8,16,32,64,64] do printGroup (wordOps w) 25
  printGroup strings 11
  printGroup (floatOps false) 14
  printGroup (floatOps true) 14
  printGroup metadata 3
  printGroup containers 4
  for w in [8,16,32,64,64] do printGroup (signedOps w) 25
  IO.println (digest memcmpSample)
  IO.println (digest containsSample)
  IO.println (digest fun _ x _ => x.toFloat.toBits)
  IO.println (digest setSample)
  IO.println (digest posOfSample)
  IO.println (digest pushnSample)
