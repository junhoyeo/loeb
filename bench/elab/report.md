# Source elaboration benchmark · 2026-12-31

Across 5,020 kernel constants, four matched Lean exactly: `id`, `outParam`,
`semiOutParam` and `Function.comp` in Init.Prelude. One other body,
`Function.const`, typechecked independently at Lean's type. No target completed.
All four Mathlib attempts stopped while importing Init with “overlapping imported
declarations”; their times measure that failure, not Mathlib elaboration.

Snapshot: commands `6f0c0496fd511e1abf12d550d57c4b606caa965c`, Blood 0.0.28
release build, Lean 4.35.0, Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`;
10 logical CPUs, Darwin arm64. That driver predates the separate import header
and the all-constants `names` list. Only named failures can be attributed; no
generated declaration was assumed to succeed or fail with its parent. Recovery
was disabled. Blood warned that the local Clang 23.1.0 release optimizer has a
known loop-vectorization issue; no cause is inferred from that warning.

## Source coverage


| Module | Lean constants | Same term | Same type, checked value | Different type | Unsupported | Error | Not reached |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 2340 | 4 (0.2%) | 1 (0.0%) | 0 | 558 (23.8%) | 1 (0.0%) | 1776 (75.9%) |
| Init.Core | 1141 | 0 | 0 | 0 | 1 (0.1%) | 0 | 1140 (99.9%) |
| Mathlib.Basic.Logic.Basic | 365 | 0 | 0 | 0 | 0 | 0 | 365 (100.0%) |
| Mathlib.Logic.Function.Basic | 376 | 0 | 0 | 0 | 0 | 0 | 376 (100.0%) |
| Mathlib.Data.List.Basic | 505 | 0 | 0 | 0 | 0 | 0 | 505 (100.0%) |
| Mathlib.Logic.Relation | 293 | 0 | 0 | 0 | 0 | 0 | 293 (100.0%) |

Each denominator includes generated and private constants, and excludes imports. A different body that Lean's kernel accepts is not an exact match. Import and parser failures before a named declaration leave it not reached.

| Module | First differences in oracle name order | First unmatched failure |
| --- | --- | --- |
| Init.Prelude | `Add` (unsupported); `And` (unsupported); `AndOp` (unsupported) | error: 4384: unknown namespace: Bool |
| Init.Core | `DoResultBC` (not reached); `DoResultPR` (not reached); `DoResultPRBC` (not reached) | unsupported: Lean.Parser.Command.deriving |
| Mathlib.Basic.Logic.Basic | `Fact` (not reached); `Xor` (not reached); `Xor'` (not reached) | unsupported: overlapping imported declarations |
| Mathlib.Logic.Function.Basic | `cast_bijective` (not reached); `cast_inj` (not reached); `eq_mp_bijective` (not reached) | unsupported: overlapping imported declarations |
| Mathlib.Data.List.Basic | `List.append_cons_inj_of_notMem` (not reached); `List.append_eq_has_append` (not reached); `List.append_left_injective` (not reached) | unsupported: overlapping imported declarations |
| Mathlib.Logic.Relation | `flip_eq_iff` (not reached); `irrefl_iff_le_ne` (not reached); `irrefl_iff_subrelation_ne` (not reached) | unsupported: overlapping imported declarations |

The following are the 20 most frequent unsupported reasons per file (or all if fewer). Counts are command occurrences, including unnamed commands; they need not equal the number of unsupported constants.

**Init.Prelude**: 108 × `generated instance name`; 102 × `elab_structure`; 53 × `unresolved identifier or field: Nat`; 28 × `attribute always_inline`; 24 × `unresolved identifier or field: Syntax`; 20 × `elab_inductive`; 18 × `unsafe, partial or nonrec declaration`; 18 × `expand_macro`; 17 × `unresolved identifier or field: Eq`; 16 × `unresolved identifier or field: List`; 15 × `set_option bootstrap.genMatcherCode`; 15 × `unresolved identifier or field: Array`; 15 × `attribute expose`; 14 × `unresolved identifier or field: SyntaxNodeKind`; 13 × `unresolved identifier or field: Name`; 12 × `unresolved identifier or field: SourceInfo`; 10 × `attribute macro_inline`; 10 × `unresolved identifier or field: Bool`; 9 × `attribute default_instance`; 9 × `attribute instance_reducible`.

**Init.Core**: 1 × `Lean.Parser.Command.deriving`; 1 × `simp theorem registration`; 1 × `command at byte 849`.

**Mathlib.Basic.Logic.Basic**: 1 × `overlapping imported declarations`.

**Mathlib.Logic.Function.Basic**: 1 × `overlapping imported declarations`.

**Mathlib.Data.List.Basic**: 1 × `overlapping imported declarations`.

**Mathlib.Logic.Relation**: 1 × `overlapping imported declarations`.

## End-to-end time


Five fresh process runs of each executable per real file, alternating order; CPU is child user + system time. Timings are milliseconds. A partial attempt includes the process startup, imports and work until the driver exits; it is not the time to elaborate the file. A speed comparison requires exact coverage and matching term evidence on every timed run.

| Module | Exact / total | Lean CPU / wall | Löb CPU / wall | 1m load before → after | Comparable |
| --- | --- | --- | --- | --- | --- |
| Init.Prelude | 4 / 2340 | 2537 / 1624 | 18 / 28 | 123.7 → 126.0 | no |
| Init.Core | 0 / 1141 | 1723 / 1196 | 4.98 / 8.72 | 123.5 → 120.6 | no |
| Mathlib.Basic.Logic.Basic | 0 / 365 | 2423 / 1369 | 10 / 12 | 116.7 → 113.5 | no |
| Mathlib.Logic.Function.Basic | 0 / 376 | 2652 / 1374 | 9.66 / 14 | 111.5 → 103.5 | no |
| Mathlib.Data.List.Basic | 0 / 505 | 5177 / 2544 | 10 / 13 | 99.0 → 95.8 | no |
| Mathlib.Logic.Relation | 0 / 293 | 2632 / 2181 | 11 / 19 | 97.9 → 108.3 | no |

Lean phase values are from a separate instrumented run; Löb phases are medians of sums reported during the timed runs. Events may overlap or be nested; they do not sum to CPU or wall time. A dash means the phase was not reported. Earlier drivers charged failed imports to elaboration.

| Module | Lean import / parse / elaborate / kernel | Löb import / parse / elaborate / kernel |
| --- | --- | --- |
| Init.Prelude | 1.02 / 106 / 970 / 219 | — / 11 / 1.39 / 0.06 |
| Init.Core | 9.46 / 60 / 624 / 108 | — / 0.20 / 0.04 / 0.00 |
| Mathlib.Basic.Logic.Basic | 1100 / 50 / 473 / 60 | — / 0.00 / 7.67 / 0.00 |
| Mathlib.Logic.Function.Basic | 765 / 54 / 512 / 92 | — / 0.00 / 7.34 / 0.00 |
| Mathlib.Data.List.Basic | 1120 / 49 / 602 / 463 | — / 0.00 / 7.76 / 0.00 |
| Mathlib.Logic.Relation | 1640 / 90 / 868 / 146 | — / 0.00 / 8.76 / 0.00 |

## What Lean executes in Mathlib


Here a declaration is counted once per column, using named InfoTree parent contexts and the *executed* term/tactic handler. “Known code” counts registered tactic elaborators or macros whose declaration was not generated by Lean's auxiliary definition machinery. “Any expansion or tactic” also includes notation, declarative rules and rewrites recorded by term elaborators. The columns overlap.

| Module | Named contexts / constants | Tactic handler | External tactic handler | Known code / all constants | Any expansion or tactic / named contexts |
| --- | --- | --- | --- | --- | --- |
| Mathlib.Basic.Logic.Basic | 242 / 365 | 71 | 0 | 193 (52.9%) | 231 (95.5%) |
| Mathlib.Logic.Function.Basic | 265 / 376 | 69 | 1 | 204 (54.3%) | 240 (90.6%) |
| Mathlib.Data.List.Basic | 231 / 505 | 142 | 14 | 202 (40.0%) | 227 (98.3%) |
| Mathlib.Logic.Relation | 196 / 293 | 80 | 2 | 138 (47.1%) | 167 (85.2%) |

Known code is a lower bound on observed Lean implementation use, not the fraction impossible without an interpreter. A generated macro rule may itself run Lean code, an unnamed command may introduce several constants, and Löb may implement a common handler directly. External means handlers defined in Mathlib, Batteries or Aesop; macros from those packages are not included in that column.

| Module | Interpretation / linting (ms) | Top tactic execution kinds (ms) | Top linter/extension-related interpreted routine (ms) |
| --- | --- | --- | --- |
| Mathlib.Basic.Logic.Basic | 1480 / 132 | simp 12, refine 8.45, cases 7.71 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 304 |
| Mathlib.Logic.Function.Basic | 1210 / 150 | simp 24, refine 23, exact 18 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 192 |
| Mathlib.Data.List.Basic | 2180 / 181 | grind 94, simp 71, exact 37 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 273 |
| Mathlib.Logic.Relation | 1500 / 173 | grind 95, simpa 48, exact 43 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 156 |

Routine times sum profiler events with the same name. The extension column selects interpreted names containing Ext, Linter, lint or tacticAnalysis; it is not an exhaustive measure of extension costs.

## Reproduce

From the checkout, with the built Mathlib package and its dependencies on
`LEAN_PATH`. Use the same snapshot for the frontend to reproduce the counts;
the current frontend may make different progress. All outputs below go to a
temporary directory. The source trees remain read only.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
mathlib=/Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib
results="$(mktemp -d)"
BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o "$results/loeb-elab"
nice python3 bench/elab/measure.py --loeb-elab "$results/loeb-elab" --mathlib "$mathlib" --out "$results"
python3 bench/elab/render_report.py "$results"
```

`measure.py` writes individual run CPU/wall times, loads, incomplete coverage,
and detailed profile histograms to one JSON file per module. For one module only:

```sh
mod=Mathlib.Data.List.Basic
file="$mathlib/Mathlib/Data/List/Basic.lean"
nice elan run leanprover/lean4:v4.35.0 lean -R "$mathlib" --profile -Dprofiler=true -Dprofiler.threshold=0 "$file"
nice elan run leanprover/lean4:v4.35.0 lean --run bench/elab/ProfileUses.lean "$file" "$mod"
nice python3 bench/elab/compare.py "$file" --mathlib "$mathlib" --loeb-elab "$results/loeb-elab" --details
```

The feature oracle accepted 72 of the 100 one-feature files and rejected 28.
All outcomes matched the fixture headers. After Lean's checks, `features.py
--replay` ran the installed Löb second checker on all 12 accepted named
theorems: eight passed and four exports were unsupported (the class projection,
the conjunction projection, and the OfNat and HAdd dependencies). None of
those four was checked; these are separate from the source-driver measurements.
