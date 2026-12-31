/-
The oracle of `name_cmp` in interchange/export_names.blood.

`nameCmp` below is `name::cmp_core` of Lean's src/util/name.cpp: the order in which the
kernel compares universe parameters (`is_norm_lt` in level.cpp). The components are compared
from the root; at the first difference a numeral comes before a string, strings bytewise as
`string_ref::operator<`, numerals by value; and a name comes before its extensions. It is the
function of reference/Export.lean. Lean's `Name.cmp` is a different order: it compares the
parents first, so that `b` comes before `a.b`.

Running this file generates distinct names, closes them under parents as the exporter does,
sorts them with `nameCmp`, and writes a Blood table that reads them as the name lines of the
export format, parents first, and checks `name_cmp` on every pair:

    elan run leanprover/lean4:v4.35.0 lean --run bench/export/names/Names.lean \
        > interchange/export_names_table_tests.blood
    blood test interchange/export_names.blood

With `LOEB_NAMES_TXT` set to a path it also writes the sorted names to that file, one per line,
components `|`-separated as `s:TEXT` or `n:NUMERAL`, for cmp_core.cpp, which runs the C++
`cmp_core` itself on them.
-/
import Lean

namespace Names

open Lean

/- The limbs of a name, root first. -/
private def limbs : Name → List (Nat ⊕ String)
  | .anonymous => []
  | .num p n => limbs p ++ [.inl n]
  | .str p s => limbs p ++ [.inr s]

/-- `name::cmp_core`: see the module comment. -/
private def nameCmp (a b : Name) : Ordering := go (limbs a) (limbs b)
where
  go : List (Nat ⊕ String) → List (Nat ⊕ String) → Ordering
    | [], [] => .eq
    | [], _ :: _ => .lt
    | _ :: _, [] => .gt
    | .inl m :: as, .inl n :: bs => (compare m n).then (go as bs)
    | .inr s :: as, .inr t :: bs => (compare s t).then (go as bs)
    | .inl _ :: _, .inr _ :: _ => .lt
    | .inr _ :: _, .inl _ :: _ => .gt

/-- The dotted form, as `name_to_string` prints it in Blood. -/
private partial def dotted : Name → String
  | .anonymous => ""
  | .str p s => if p.isAnonymous then s else dotted p ++ "." ++ s
  | .num p n => if p.isAnonymous then toString n else dotted p ++ "." ++ toString n

/-- The words of the generated names: letters, digits, underscores and spaces, in ASCII and
    beyond, but never a dot, a quote or a backslash; and never digits only, so that the dotted
    form of a name reads back as the same name. -/
private def words : List String :=
  ["a", "b", "c", "A", "B", "Z", "u", "v", "w", "x", "u_1", "u_2", "u_10", "v_1", "w_2", "u_1_1",
   "foo", "bar", "baz", "Nat", "List", "add", "mul", "eq", "_", "_private", "α", "β", "é", "ü",
   "ß", "Å", "λ", "ℕ", "a1", "1a", "x'", "a b", "가", "中", "🙂"]

/-- A linear congruential generator, so that the table never changes between runs. -/
private def next (s : Nat) : Nat := (s * 6364136223846793005 + 1442695040888963407) % 18446744073709551616

/-- `k` components from the seeds after `s`: a numeral in two of seven cases. -/
private def build : Nat → Nat → Name → Name
  | 0, _, n => n
  | k + 1, s, n =>
    if s % 7 < 2 then build k (next s) (.num n (s / 7 % 61)) else build k (next s) (.str n (words[s / 7 % words.length]!))

/-- One name from the generator: 1 to 4 components. -/
private def genName (seed : Nat) : Name :=
  build (seed % 4 + 1) (next seed) .anonymous

/-- The first `n` distinct names after `skip` seeds. -/
private partial def distinct : Nat → Nat → Nat → NameHashSet → List Name → List Name
  | 0, _, _, _, acc => acc.reverse
  | n + 1, 0, s, seen, acc =>
    let x := genName s
    if seen.contains x then distinct (n + 1) 0 (next s) seen acc
    else distinct n 0 (next s) (seen.insert x) (x :: acc)
  | n, skip + 1, s, seen, acc => distinct n skip (next s) seen acc

/-- A name and each of its parents, down to the one under the anonymous name. -/
private def chain : Name → List Name
  | .anonymous => []
  | n@(.str p _) => n :: chain p
  | n@(.num p _) => n :: chain p

/-- The universe names that Lean's declarations use. -/
private def usual : List Name :=
  [`u, `v, `w, `u_1, `u_2, `u_10, `v_1, `u_1_1, .num `x 0, .num `x 1, .num `x 2, .num `x 9, .num `x 10, .num `x 100]

/-- The number of generated names; the table also holds their parents. -/
def N : Nat := 200

/-- JSON text of a string: the words need no escaping beyond the quotes. -/
private def jsonStr (s : String) : String :=
  if s.any (fun c => c == '\"' || c == '\\' || c.toNat < 32) then panic! "a word needs escaping"
  else "\"" ++ s ++ "\""

private def metaLine : String :=
  "{\"meta\":{\"exporter\":{\"name\":\"lean4export\",\"version\":\"3.1.0\"},\"format\":{\"version\":\"3.1.0\"},\"lean\":{\"githash\":\"eb6cafb7290e8bd5f2937522d8d804f58f02bafc\",\"version\":\"4.35.0\"}}}\n"

/-- The table as a Blood test file. -/
private def table (sorted : List Name) (ranks : List Nat) : String :=
  let n := sorted.length
  let index : NameMap Nat := sorted.zipIdx.foldl (fun m (x, i) => m.insert x (i + 1)) {}
  let lines := sorted.zipIdx.map (fun (x, i) =>
    match x with
    | .str p s => "{\"in\":" ++ toString (i + 1) ++ ",\"str\":{\"pre\":" ++ toString (index.find? p |>.getD 0) ++ ",\"str\":" ++ jsonStr s ++ "}}\n"
    | .num p k => "{\"in\":" ++ toString (i + 1) ++ ",\"num\":{\"pre\":" ++ toString (index.find? p |>.getD 0) ++ ",\"i\":" ++ toString k ++ "}}\n"
    | .anonymous => panic! "the anonymous name is names[0]")
  let file := metaLine ++ lines.foldl (· ++ ·) ""
  let ordered := sorted.map dotted
  let nums (xs : List Nat) : String := "[" ++ ", ".intercalate (xs.map toString) ++ "]"
  "namespace loeb\n\n"
  ++ "// Generated by bench/export/names/Names.lean: do not edit. Regenerate with\n"
  ++ "//   elan run leanprover/lean4:v4.35.0 lean --run bench/export/names/Names.lean > interchange/export_names_table_tests.blood\n\n"
  ++ "/// The names of `FILE` as dotted forms, one per line, in the order of the kernel of Lean\n"
  ++ "/// (`name::cmp_core`), which puts a parent first: "
  ++ toString N ++ " generated names and their parents.\n"
  ++ "const ORDERED: str = r#\"" ++ "\n".intercalate ordered ++ "\"#\n\n"
  ++ "/// The same names as the name lines of the export format, after the `meta` line.\n"
  ++ "const FILE: str = r#\"" ++ file ++ "\"#\n\n"
  ++ "/// Cases for `param_ranks`, one after the other: the count, then that many 0-based positions\n"
  ++ "/// in `ORDERED`, then the rank of each.\n"
  ++ "const RANK_CASES: [u64; " ++ toString ranks.length ++ "] = " ++ nums ranks ++ "\n\n"
  ++ "test \"name_cmp is the order of the kernel of Lean on " ++ toString n ++ " names\" {\n"
  ++ "    let e = read_export(FILE)?\n"
  ++ "    assert e.names.len() == " ++ toString (n + 1) ++ "\n"
  ++ "    let i = 0\n"
  ++ "    for line in ORDERED.lines() {\n"
  ++ "        assert name_to_string(e, i + 1) == line\n"
  ++ "        i += 1\n"
  ++ "    }\n"
  ++ "    assert i == " ++ toString n ++ "\n"
  ++ "    for i in 1..e.names.len() {\n"
  ++ "        for j in i + 1..e.names.len() {\n"
  ++ "            assert name_cmp(e, i, j) is .Less\n"
  ++ "            assert name_cmp(e, j, i) is .Greater\n"
  ++ "        }\n"
  ++ "    }\n"
  ++ "}\n\n"
  ++ "test \"param_ranks agrees with the positions in the order of the kernel\" {\n"
  ++ "    let e = read_export(FILE)?\n"
  ++ "    let at = 0\n"
  ++ "    while at < RANK_CASES.len() {\n"
  ++ "        let count = RANK_CASES[at]\n"
  ++ "        let picks = RANK_CASES[at + 1..at + 1 + count]\n"
  ++ "        let want = RANK_CASES[at + 1 + count..at + 1 + 2 * count]\n"
  ++ "        let params: Vec<u64> = []\n"
  ++ "        for p in picks { params.push(p + 1) }\n"
  ++ "        assert param_ranks(e, params)? == want.to_vec()\n"
  ++ "        at += 1 + 2 * count\n"
  ++ "    }\n"
  ++ "}\n"

/-- 16 cases of 2 to 4 distinct generated names in the generator's order, with their ranks. -/
private def rankCases : List Nat :=
  let rec go : Nat → Nat → List (List Nat) → List (List Nat)
    | 0, _, acc => acc.reverse
    | k + 1, s, acc =>
      let count := s % 3 + 2
      let rec picks : Nat → Nat → List Nat → Nat × List Nat
            | 0, t, ps => (t, ps)
            | c + 1, t, ps =>
              let p := t % N
              if ps.contains p then picks c (next t) ps else picks c (next t) (p :: ps)
      let (t, ps) := picks (count + N) (next s) []
      let ps := ps.reverse.take count
      let ranks := ps.map (fun p => (ps.filter (fun q => q < p)).length)
      go k t (if ps.length < 2 then acc else (ps.length :: (ps ++ ranks)) :: acc)
  (go 16 4242 []).flatMap id

/-- One name per line for cmp_core.cpp: `s:TEXT` or `n:NUMERAL`, `|`-separated, root first. -/
private def forCpp (x : Name) : String :=
  "|".intercalate ((limbs x).map (fun l => match l with | .inl n => "n:" ++ toString n | .inr s => "s:" ++ s))

def run : IO Unit := do
  let generated := distinct N 300 20261231 {} []
  let all := (generated ++ usual).flatMap chain |>.foldl (fun (s : NameHashSet) n => s.insert n) {}
  let sorted := all.toList.mergeSort (nameCmp · · |>.isLE)
  for i in [0:sorted.length] do
    for j in [i + 1:sorted.length] do
      unless nameCmp sorted[i]! sorted[j]! == .lt do
        throw (IO.userError s!"not sorted: {sorted[i]!} {sorted[j]!}")
  IO.println <| table sorted rankCases
  if let some path ← IO.getEnv "LOEB_NAMES_TXT" then
    IO.FS.writeFile path ("\n".intercalate (sorted.map forCpp) ++ "\n")

end Names

def main : IO Unit := Names.run
