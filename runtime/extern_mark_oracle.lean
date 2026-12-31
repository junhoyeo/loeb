import Lean

-- Source-level markLinear and propagateMark are logical identities; this
-- native header primitive observes the mark for differential testing.
@[extern c inline "lean_array_is_marked_linear(#1)"] opaque marked (xs : @& Array Nat) : Bool

@[noinline] def history (i : Nat) : Nat := Id.run do
  let src := #[i, i+1]
  let src := if i % 2 == 0 then src.markLinear else src
  let dst := #[i+2]
  let dst := if i % 3 == 0 then dst.markLinear else dst
  let out := src.propagateMark dst
  let pushed := out.push (i+3)
  let encode := fun (a : Array Nat) => a.size * 2 + (if marked a then 1 else 0)
  return (((encode src * 11 + encode dst) * 11 + encode out) * 11 + encode pushed)

def main : IO Unit := do
  let mut h := (17 : UInt64)
  let mut x := (19 : UInt64)
  for _ in [:128] do
    x := x * 6364136223846793005 + 1442695040888963407
    let v := history (x % 65536).toNat
    h := (h ^^^ v.toUInt64) * 1099511628211
  IO.println h
