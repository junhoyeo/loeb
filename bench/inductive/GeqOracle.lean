import Lean

/-!
Asks the real Lean kernel which universe levels it proves to be at least as large as others.
`geq_oracle.py` runs this file and writes the answers to `kernel/level_order_tests.blood`.

Each input line is a question `L1 L2`. The answer is the same line after `+` (accepted) or `-`.
It is the verdict of the kernel on

    inductive T : Sort L1 | mk (x : PUnit.{L2}) : T

which `check_constructors` accepts when `is_geq(L1, L2)`, or when `L1` normalizes to `0`. The
script does not ask questions of the second kind. After that `check_recursors` can still fail with
an application type mismatch, because the type of `T.mk.{u}` is `L2` with its parameters
instantiated, and the kernel does not always prove the two levels equal. The notation is that of
`bench/differential/LevelOracle.lean`.
-/

namespace Loeb.GeqOracle

open Lean

/-- The kernel orders these names by `i`. -/
def paramName (i : Nat) : Name := .num (.mkSimple "u") i

/-- Reads one level. The constructors do not simplify. -/
partial def read : List Char → Except String (Level × List Char)
  | '0' :: cs => return (.zero, cs)
  | 'S' :: cs => do
    let (l, cs) ← read cs
    return (.succ l, cs)
  | 'M' :: cs => do
    let (a, cs) ← read cs
    let (b, cs) ← read cs
    return (.max a b, cs)
  | 'I' :: cs => do
    let (a, cs) ← read cs
    let (b, cs) ← read cs
    return (.imax a b, cs)
  | c :: cs =>
    if 'a' ≤ c && c ≤ 'd' then return (.param (paramName (c.toNat - 'a'.toNat)), cs)
    else throw s!"unknown level `{c}`"
  | [] => throw "a level ends early"

def level (s : String) : Except String Level := do
  match ← read s.toList with
  | (l, []) => return l
  | _ => throw s!"text after the level in `{s}`"

def tooBig := "universe level of type_of(arg #1) of 'T.mk' is too big for the corresponding inductive datatype"

def ask (env : Kernel.Environment) (line : String) : Except String Bool := do
  let [l1, l2] := line.splitOn " " | throw s!"unknown question `{line}`"
  let params := (List.range 4).map paramName
  let self := .const `T (params.map .param)
  let mk := .forallE `x (.const ``PUnit [← level l2]) self .default
  let type := { name := `T, type := .sort (← level l1), ctors := [{ name := `T.mk, type := mk }] }
  match env.addDeclCore 0 0 (.inductDecl params 0 [type] false) none with
  | .ok _ | .error (.appTypeMismatch ..) => return true
  | .error (.other msg) => if msg == tooBig then return false else throw s!"`{line}`: {msg}"
  | .error _ => throw s!"`{line}`: the kernel failed for another reason"

end Loeb.GeqOracle

open Loeb.GeqOracle

def main : IO UInt32 := do
  let env := (← Lean.importModules #[{ module := `Init }] {}).toKernelEnv
  let input ← (← IO.getStdin).readToEnd
  for line in input.splitOn "\n" |>.filter (!·.isEmpty) do
    match ask env line with
    | .ok geq => IO.println s!"{if geq then "+" else "-"} {line}"
    | .error e =>
      IO.eprintln e
      return 1
  return 0
