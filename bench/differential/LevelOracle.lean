import Lean

/-!
Asks the real Lean kernel which universe levels it treats as equal. `level_oracle.py` runs
this file and writes the answers to `kernel/levels_oracle_tests.blood`.

Each input line is one question. The answer is the same line after `+` (accepted) or `-`.

    eq L1 L2          def D : Sort L1 → True := fun (x : Sort L2) => True.intro
    inst L A0 A1 ..   def P : Sort (succ L) := Sort L
                      def Q : Sort (succ M) := P.{A0, A1, ..}

`M` is `L` with `Ai` for parameter `i`, as written. The first is `is_equivalent(L2, L1)`,
the second is `is_equivalent(succ (instantiate L A), succ M)`.

Levels are in prefix notation: `0`, `S` succ, `M` max, `I` imax, `a` `b` `c` `d` the
parameters 0 to 3.
-/

namespace Loeb.LevelOracle

open Lean

/-- The kernel orders these names by `i`. -/
def paramName (i : Nat) : Name := .num (.mkSimple "u") i

def params : List Name := (List.range 4).map paramName

/-- Parameter `i` as a new object each time: `update_max` in level.cpp keeps a node when an
argument is the very object that it replaces, and Löb does not model that. -/
def own (i : Nat) : Level := .param (paramName i)

/-- Reads one level, with `arg i` for parameter `i`. The constructors do not simplify. -/
partial def read (arg : Nat → Level) : List Char → Except String (Level × List Char)
  | '0' :: cs => return (.zero, cs)
  | 'S' :: cs => do
    let (l, cs) ← read arg cs
    return (.succ l, cs)
  | 'M' :: cs => do
    let (a, cs) ← read arg cs
    let (b, cs) ← read arg cs
    return (.max a b, cs)
  | 'I' :: cs => do
    let (a, cs) ← read arg cs
    let (b, cs) ← read arg cs
    return (.imax a b, cs)
  | c :: cs =>
    if 'a' ≤ c && c ≤ 'd' then return (arg (c.toNat - 'a'.toNat), cs) else throw s!"unknown level `{c}`"
  | [] => throw "a level ends early"

def level (arg : Nat → Level) (s : String) : Except String Level := do
  match ← read arg s.toList with
  | (l, []) => return l
  | _ => throw s!"text after the level in `{s}`"

def add (env : Kernel.Environment) (name : Name) (type value : Expr) :
    Except Kernel.Exception Kernel.Environment :=
  env.addDeclCore 0 0
    (.defnDecl { name, levelParams := params, type, value, hints := .abbrev, safety := .safe }) none

/-- `false` only for the type mismatch that the question is about; any other error is a bug here. -/
def verdict : Except Kernel.Exception Kernel.Environment → Except String Bool
  | .ok _ => return true
  | .error (.declTypeMismatch ..) => return false
  | .error _ => throw "the kernel failed for another reason than a type mismatch"

def ask (env : Kernel.Environment) (line : String) : Except String Bool := do
  match line.splitOn " " with
  | ["eq", l1, l2] =>
    let type := .forallE `x (.sort (← level own l1)) (.const ``True []) .default
    let value := .lam `x (.sort (← level own l2)) (.const ``True.intro []) .default
    verdict (add env `D type value)
  | "inst" :: l :: args =>
    let args ← args.mapM (level own)
    if args.length != params.length then throw s!"`{line}` needs {params.length} arguments"
    let general ← level own l
    match add env `P (.sort (.succ general)) (.sort general) with
    | .error _ => throw s!"the kernel rejected P in `{line}`"
    | .ok env => verdict (add env `Q (.sort (.succ (← level (args[·]!) l))) (.const `P args))
  | _ => throw s!"unknown question `{line}`"

end Loeb.LevelOracle

open Loeb.LevelOracle

def main : IO UInt32 := do
  let env := (← Lean.importModules #[{ module := `Init }] {}).toKernelEnv
  let input ← (← IO.getStdin).readToEnd
  for line in input.splitOn "\n" |>.filter (!·.isEmpty) do
    match ask env line with
    | .ok same => IO.println s!"{if same then "+" else "-"} {line}"
    | .error e =>
      IO.eprintln e
      return 1
  return 0
