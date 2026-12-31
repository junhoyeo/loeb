# Tactics in the four target Mathlib modules

Counts are source occurrences, before macro expansion. Run Lean 4.35.0 with the built Mathlib v4.35.0 on the search path:

```sh
lean --run bench/elab/DumpSyntax.lean PATH_TO_MODULE.lean
```

Count each `node` whose kind occurs in the imported parser extension’s `tactic` category, plus `Lean.cdot` for bullet blocks. This includes nested tactics and excludes term-level syntax such as the proof term `rfl`. The direct `only` token distinguishes `simp only` and `simpa only`. Each occurrence is counted once, regardless of how many goals it runs on.

| Tactic | Basic.Logic.Basic | Logic.Function.Basic | Data.List.Basic | Logic.Relation | Total |
|---|---:|---:|---:|---:|---:|
| `exact` | 5 | 16 | 21 | 64 | 106 |
| `grind` | 12 | 13 | 40 | 25 | 90 |
| `simp` | 23 | 16 | 46 | 4 | 89 |
| `rw` | 16 | 20 | 27 | 4 | 67 |
| `induction` | 0 | 0 | 25 | 28 | 53 |
| `·` | 0 | 12 | 24 | 16 | 52 |
| `<;>` | 17 | 4 | 19 | 2 | 42 |
| `simp only` | 8 | 11 | 20 | 2 | 41 |
| `rfl` | 6 | 1 | 16 | 8 | 31 |
| `cases` | 7 | 4 | 10 | 4 | 25 |
| `refine` | 2 | 8 | 9 | 5 | 24 |
| `have` | 2 | 13 | 7 | 1 | 23 |
| `intro` | 0 | 4 | 6 | 11 | 21 |
| `obtain` | 0 | 10 | 6 | 5 | 21 |
| `by_cases` | 15 | 3 | 1 | 0 | 19 |
| `simpa` | 0 | 4 | 7 | 6 | 17 |
| `ext` | 1 | 5 | 2 | 7 | 15 |
| `apply` | 0 | 2 | 8 | 4 | 14 |
| `rcases` | 2 | 2 | 3 | 6 | 13 |
| `rintro` | 2 | 1 | 8 | 2 | 13 |
| `subst` | 2 | 7 | 1 | 0 | 10 |
| `unfold` | 0 | 1 | 1 | 7 | 9 |
| `simp_rw` | 0 | 0 | 7 | 1 | 8 |
| `classical` | 1 | 5 | 1 | 0 | 7 |
| `contradiction` | 0 | 1 | 5 | 0 | 6 |
| `congr` | 1 | 2 | 2 | 0 | 5 |
| `constructor` | 0 | 0 | 4 | 1 | 5 |
| `rwa` | 0 | 1 | 4 | 0 | 5 |
| `simpa only` | 3 | 0 | 1 | 1 | 5 |
| `let` | 1 | 3 | 1 | 0 | 5 |
| `simp_all` | 0 | 0 | 3 | 1 | 4 |
| `infer_instance` | 4 | 0 | 0 | 0 | 4 |
| `suffices` | 0 | 1 | 3 | 0 | 4 |
| `<;> […]` | 0 | 0 | 3 | 0 | 3 |
| `assumption` | 0 | 1 | 0 | 2 | 3 |
| `injection` | 0 | 1 | 2 | 0 | 3 |
| `intros` | 0 | 1 | 2 | 0 | 3 |
| `rwa … at` | 0 | 2 | 1 | 0 | 3 |
| `funext` | 1 | 1 | 0 | 1 | 3 |
| `lia` | 0 | 0 | 2 | 0 | 2 |
| `revert` | 0 | 0 | 2 | 0 | 2 |
| `aesop` | 0 | 0 | 1 | 0 | 1 |
| `exacts` | 0 | 1 | 0 | 0 | 1 |
| `clear` | 0 | 0 | 0 | 1 | 1 |
| `(…)` | 0 | 0 | 1 | 0 | 1 |
| `replace` | 0 | 1 | 0 | 0 | 1 |
| `next` | 0 | 0 | 1 | 0 | 1 |
| `by_cases!` | 0 | 0 | 1 | 0 | 1 |
| `contrapose` | 0 | 0 | 1 | 0 | 1 |
| `convert` | 0 | 0 | 1 | 0 | 1 |
| `subsingleton` | 0 | 0 | 1 | 0 | 1 |
| `use` | 0 | 0 | 0 | 1 | 1 |

The external tactic nodes are Mathlib’s `simp_rw` (8), `by_cases!`, `contrapose`, `convert`, `subsingleton` and `use` (1 each); Batteries’ `<;> […]` (3) and `exacts` (1); and Aesop’s `aesop` (1). Lean’s `grind` occurs 90 times. There are no source occurrences of `tauto`, `decide` or `omega`.
