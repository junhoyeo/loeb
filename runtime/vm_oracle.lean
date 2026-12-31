import Lean
open Lean
namespace VmOracle

@[noinline] def listCase (n : Nat) : Nat :=
  ([n, 1, 2, 3].reverse.drop 1).length
@[noinline] def arrayCase (n : Nat) : Nat :=
  (#[n, 2, 4].push (n + 3))[3]!
@[noinline] def stringCase (n : Nat) : Nat :=
  ("한글." ++ toString n).utf8ByteSize
@[noinline] def natCase (n : Nat) : Nat :=
  (n * n + 17) / 3
@[noinline] def mapCase (n : Nat) : Nat :=
  let m := (({} : Std.HashMap Nat Nat).insert n (n + 2)).insert 107 3
  m.getD n 0
@[noinline] def nameCase (n : Nat) : Nat :=
  match Name.num (Name.str .anonymous "Lean") n with
  | .num _ i => i + 1
  | _ => 0
@[noinline] def exprCase (n : Nat) : Nat :=
  (mkApp2 (mkConst `Nat.add) (mkRawNatLit n) (mkRawNatLit 2)).getAppNumArgs
@[noinline] def jsonCase (n : Nat) : Nat :=
  ((Json.arr #[toJson n, toJson (n+1)]).getArrVal? 1 >>= Json.getNat?).toOption.getD 0
@[noinline] def parseCase (n : Nat) : Nat :=
  ((Json.parse ("[" ++ toString n ++ "]")) >>= (·.getArrVal? 0) >>= Json.getNat?).toOption.getD 0
@[noinline] def chooseCase (n : Nat) : Nat :=
  match n % 3 with | 0 => 10 | 1 => 11 | _ => 12

@[noinline] def idBench (n : Nat) : Nat := n
@[noinline] def listBench (n : Nat) : Nat := ([n,2,3].reverse.head?).getD 0
@[noinline] def optionBench (n : Nat) : Nat := (some n : Option Nat).orElse (fun _ => none) |>.getD 1
@[noinline] def prodBench (n : Nat) : Nat := (n, n).swap.1
@[noinline] def sumBench (n : Nat) : Nat := (Sum.inr n : Sum Nat Nat).elim id id

def cases : List (String × (Nat → Nat)) :=
  [("listCase",listCase), ("arrayCase",arrayCase), ("stringCase",stringCase), ("natCase",natCase),
   ("mapCase",mapCase), ("nameCase",nameCase), ("exprCase",exprCase), ("jsonCase",jsonCase),
   ("parseCase",parseCase), ("chooseCase",chooseCase)]

def bench : List (String × (Nat → Nat)) := [("idBench",idBench),("listBench",listBench),("optionBench",optionBench),("prodBench",prodBench),("sumBench",sumBench)]
end VmOracle

def main (args : List String) : IO Unit := do
  if let [which, count] := args then
    let some (_,f) := (VmOracle.cases ++ VmOracle.bench).find? (·.1 == which) | throw (IO.userError "unknown case")
    let start ← IO.monoNanosNow
    let mut sum := 0
    for i in [:count.toNat!] do sum := sum + f (i % 20)
    IO.println s!"{which}: {sum} sum; {(← IO.monoNanosNow)-start} ns"
  else
    for (name,f) in (if args == ["bench"] then VmOracle.bench else VmOracle.cases) do
      for i in [:20] do IO.println s!"VmOracle.{name} {i} {f i}"
