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

## Runtime comparison of simp goal states

Lean and Löb elaborated the four modules against the installed 4.35.0 library. The reference counts actual invocations of Lean's `evalSimp`, including internal invocations, so the counts differ from the source census above. Löb recorded every call reaching its `simp` handler, even if the enclosing proof later failed. The native parse with verified recovery boundaries and the Lean syntax-dump run gave identical observations. Trusted command recovery was enabled in both runs; recovered proofs count toward none of the results below.

| Module | Lean calls | Löb reached | Same input and output | Same output, different input | Different full context | No result |
|---|---:|---:|---:|---:|---:|---:|
| Mathlib.Basic.Logic.Basic | 47 | 8 | 2 | 0 | 0 | 6 |
| Mathlib.Logic.Function.Basic | 32 | 6 | 1 | 0 | 0 | 5 |
| Mathlib.Data.List.Basic | 104 | 20 | 8 | 1 | 1 | 10 |
| Mathlib.Logic.Relation | 9 | 1 | 0 | 0 | 0 | 1 |
| **Total** | **192** | **35** | **11** | **1** | **1** | **22** |

The comparator pairs source byte spans and compares the ordered goals, local hypothesis types and values, and targets. It ignores binder display names and consistently renames universe parameters across the before/after pair. It does not reduce expressions or use proof irrelevance. A temporary universe parameter in the diagnostic represents a still-unassigned universe; it is never assigned in the production elaboration.

At byte 30,902 in Data.List.Basic both sides closed the goal from different input states. At byte 18,620, `simp only [length_tail] at h` entered with four locals on Löb and ten on Lean; the states still differed afterward. Comparing the target and the changed hypothesis using only their referenced locals gave equal expressions before and after. Neither row is counted as a full-state match. In the other 22 calls Löb returned `Unsupported`. The event JSON attributes eleven to a simproc (nine `reduceCtorEq`, one `Nat.reduceLT`, one `Fin.reduceFinMk`), eight to simp-rule syntax, two to an open metavariable, and one to local pattern indexing.

[tactic_normal_forms.json](tactic_normal_forms.json) lists every observation and reason. To reproduce, put Mathlib and its dependency build directories on `LEAN_PATH`, select Blood 0.0.28, then run:

```sh
bench/elab/tactic_normal_forms.sh /path/to/mathlib /tmp/loeb-simp-report
```

The output directory contains the complete pre/post expression DAGs and per-command records, not just the totals.

## Independent tactic replay

`bench/elab/tactic_replay.sh MATHLIB_ROOT OUTPUT_DIR` captures Lean's tactic entries and runs
one Blood tactic per packet in a fresh elaborator state. The executable reads the module snapshot
at that position, the active simp theorem and simproc trees, registered congruence lemmas, scoped
and local instances, options, resolved syntax, and local telescope. It never reads the expected
output. These snapshots use the source-position environment, not the final Mathlib module. The separate comparator requires the restored **before** state to agree before it
compares any output. It compares every ordered goal, its tag, local types, values, binder
annotations, and target, modulo binder display names and consistent metavariable and universe
renaming. These are tactic-state observations, not independent certifications of each proof.

The four modules produced 590 selected entries. The `rw` row counts the macro invocation rather
than counting its child `rewrite` a second time. `split` had no invocation. “Different” includes
normal tactic rejection where Lean succeeded; the event JSON distinguishes rejection from
returning a different goal. An unsupported callback in a successfully captured call is an
unsupported tactic, not a missing observation.

| Tactic | Calls | Equal | Unsupported | Different | Unavailable |
|---|---:|---:|---:|---:|---:|
| simp | 192 | 174 | 12 | 6 | 0 |
| rcases | 14 | 12 | 2 | 0 | 0 |
| refine | 89 | 73 | 9 | 7 | 0 |
| cases | 28 | 20 | 8 | 0 | 0 |
| rw | 76 | 71 | 5 | 0 | 0 |
| exact | 130 | 117 | 13 | 0 | 0 |
| constructor | 8 | 8 | 0 | 0 | 0 |
| induction | 53 | 27 | 20 | 6 | 0 |
| split | 0 | 0 | 0 | 0 | 0 |
| **Total** | **590** | **502** | **69** | **19** | **0** |

The four-module panel is a regression test; the [80-file library draw](tactic_library.md)
is the primary measure. At `c197c19`, 502 calls matched Lean, up from 478. No successful
`rw` or `rcases` replay returned a different goal. The 19 remaining differences are six
`simp`, seven `refine`, and six `induction` calls. Of the six `simp` differences, two return
a different goal (Function event 49 and List event 56); the other four reject where Lean succeeds.
List event 215 now closes through smart unfolding of the registered definition.

[Per-event results](tactic_replay_results.json) give the event id, module, byte span and reason.
The [runtime handoff](tactic_runtime.json) lists the actual external handler names and per-module
counts. There were eight calls to Mathlib’s registered `simp_rw` elaborator, four calls to
`Aesop.evalAesop`, and three to Batteries’ `map_tacs`. The handoff distinguishes executed macro
handlers from tactic elaborators. `ExistsAndEq.existsAndEq` is a Mathlib simproc, not a Lean core
builtin. `grind` is in core but is assigned to the runtime.

| Core procedure(s), by registered name | Lean 4.35.0 source | Native coverage |
|---|---|---|
| `reduceCtorEq` | BuiltinSimprocs/Core.lean | Distinct recognized constructors reduce to False; equal constructors and neutral operands continue. Unresolved natural offsets remain unsupported. |
| `reduceIte`, `reduceDIte` | BuiltinSimprocs/Core.lean | Simplify the condition, justify the selected branch, then visit it. |
| `dreduceIte`, `dreduceDIte` | BuiltinSimprocs/Core.lean | In definitional mode, check the decision projection before reducing a branch. |
| `Nat.reduceLT/GT/LE/GE`, `Int.reduceLT/GT/LE/GE` | BuiltinSimprocs/Nat.lean, Int.lean | Literal comparisons, respecting the matched operator; symbolic operands continue. |
| `Nat.reduceAdd/Sub/Mul/Div/Mod` | BuiltinSimprocs/Nat.lean | Literal operations, with unbounded arithmetic. |
| `Fin.reduceFinMk` | BuiltinSimprocs/Fin.lean | Literal positive bounds produce Lean's `OfNat` representation; unsupported computed bounds are reported. |
| `USize.reduceToNat` | BuiltinSimprocs/UInt.lean | Recognized USize literals below 2³² reduce with Lean’s bound proof. |
| `Array.reduceGetElem` | BuiltinSimprocs/Array.lean | In-bounds literal indexing on `List.toArray` of a constructor list. |
| `List.reduceReplicate` | BuiltinSimprocs/List.lean | Literal lengths build list constructors; nonliteral lengths continue. |
| `BitVec.reduceCast` | BuiltinSimprocs/BitVec.lean | Rejects the matching literal case as unsupported; mismatched heads and nonliteral shapes continue. |

A missing table entry does not imply a no-op. The builtin registration index includes procedures
without a native implementation; an applicable unknown procedure reports its name. The `simp only`
reflexivity rules are Lean's `eq_self` and `iff_self` theorems.
