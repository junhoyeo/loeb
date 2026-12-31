# Source elaboration benchmark · 2026-12-31

Of 5,020 kernel constants, 411 matched Lean exactly: 410 in Init.Prelude and
one in Init.Core. No emitted declaration differed only in binder names. The
comparator counts that case separately. The pinned driver emitted no let nodes;
its flag-only and combined name/flag counts are therefore both zero.
These counts were checked against the original command evidence IDs; the
timings below are from the original five runs.
All four Mathlib imports completed; the parser then stopped before producing
a matching declaration. No target qualified for a speed comparison.

Snapshot: commands `e188da4` and the .olean reader `49576d3`, combined at
`50c6174`; Blood 0.0.28 release build (Apple Clang 21), Lean 4.35.0,
Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`, Darwin arm64 with
10 logical CPUs. Recovery was disabled. Every timed Löb run produced the
same command and term evidence as its independent comparison. A driver
failure without a term cannot receive credit, including when the evidence
writer declines an inaccessible binder name.

## Source coverage


| Module | Lean constants | Same term | Binder names only | Let nondep flags only | Binder names and let nondep flags | Same type, checked value | Different type | Unsupported | Error | Not reached |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 2340 | 410 (17.5%) | 0 | 0 | 0 | 0 | 118 (5.0%) | 438 (18.7%) | 39 (1.7%) | 1335 (57.1%) |
| Init.Core | 1141 | 1 (0.1%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1140 (99.9%) |
| Mathlib.Basic.Logic.Basic | 365 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 365 (100.0%) |
| Mathlib.Logic.Function.Basic | 376 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 376 (100.0%) |
| Mathlib.Data.List.Basic | 505 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 505 (100.0%) |
| Mathlib.Logic.Relation | 293 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 293 (100.0%) |

Each denominator includes generated and private constants, and excludes imports. A different body that Lean's kernel accepts is not an exact match. Import and parser failures before a named declaration leave it not reached.

| Module | First differences in oracle name order | First unmatched failure |
| --- | --- | --- |
| Init.Prelude | `And` (unsupported); `Applicative` (unsupported); `Bind` (different type) | unsupported: Lean.Parser.Command.init_quot |
| Init.Core | `DoResultBC` (not reached); `DoResultPR` (not reached); `DoResultPRBC` (not reached) | unsupported: Lean.Parser.Command.deriving |
| Mathlib.Basic.Logic.Basic | `Fact` (not reached); `Xor` (not reached); `Xor'` (not reached) | unsupported: command at byte 680 |
| Mathlib.Logic.Function.Basic | `cast_bijective` (not reached); `cast_inj` (not reached); `eq_mp_bijective` (not reached) | unsupported: command at byte 611 |
| Mathlib.Data.List.Basic | `List.append_cons_inj_of_notMem` (not reached); `List.append_eq_has_append` (not reached); `List.append_left_injective` (not reached) | unsupported: command at byte 548 |
| Mathlib.Logic.Relation | `flip_eq_iff` (not reached); `irrefl_iff_le_ne` (not reached); `irrefl_iff_subrelation_ne` (not reached) | unsupported: command at byte 2681 |

The following are the 20 most frequent unsupported reasons per file (or all if fewer). Counts are command occurrences, including unnamed commands; they need not equal the number of unsupported constants.

**Init.Prelude**: 108 × `generated instance name`; 76 × `postponed elaboration`; 35 × `expand_macro`; 33 × `auto-bound implicit local`; 28 × `attribute always_inline`; 27 × `declaration body without :=`; 26 × `field through a type alias or coercion`; 25 × `missing builtin: OfNat`; 18 × `unsafe, partial or nonrec declaration`; 16 × `higher-order auto implicit binder`; 15 × `elab_match`; 15 × `set_option bootstrap.genMatcherCode`; 15 × `attribute expose`; 12 × `class_of`; 10 × `attribute macro_inline`; 9 × `attribute default_instance`; 9 × `attribute instance_reducible`; 7 × `attribute match_pattern`; 6 × `missing builtin: optParam`; 5 × `inductive attribute or modifier`.

**Init.Core**: 1 × `Lean.Parser.Command.deriving`; 1 × `command at byte 849`.

**Mathlib.Basic.Logic.Basic**: 1 × `command at byte 680`.

**Mathlib.Logic.Function.Basic**: 1 × `command at byte 611`.

**Mathlib.Data.List.Basic**: 1 × `command at byte 548`.

**Mathlib.Logic.Relation**: 1 × `command at byte 2681`.

## End-to-end time


Five fresh process runs of each executable per real file, alternating order; CPU is child user + system time. Timings are milliseconds. A partial attempt includes the process startup, imports and work until the driver exits; it is not the time to elaborate the file. A speed comparison requires all terms to match up to binder names and let nondep flags and matching term evidence on every timed run.

| Module | Same incl. names and flags / total | Lean CPU / wall | Löb CPU / wall | 1m load before → after | Comparable |
| --- | --- | --- | --- | --- | --- |
| Init.Prelude | 410 / 2340 | 2511 / 1789 | 44 / 67 | 145.0 → 145.1 | no |
| Init.Core | 1 / 1141 | 1681 / 1341 | 8.64 / 24 | 147.2 → 143.4 | no |
| Mathlib.Basic.Logic.Basic | 0 / 365 | 2169 / 1380 | 234 / 256 | 137.7 → 133.2 | no |
| Mathlib.Logic.Function.Basic | 0 / 376 | 2564 / 2803 | 247 / 305 | 133.7 → 136.9 | no |
| Mathlib.Data.List.Basic | 0 / 505 | 5491 / 7180 | 419 / 636 | 139.4 → 159.2 | no |
| Mathlib.Logic.Relation | 0 / 293 | 2564 / 2308 | 265 / 300 | 149.3 → 146.4 | no |

Lean phase values are from a separate instrumented run; Löb phases are medians of sums reported during the timed runs. Events may overlap or be nested; they do not sum to CPU or wall time. A dash means the phase was not reported. Earlier drivers charged failed imports to elaboration.

| Module | Lean import / parse / elaborate / kernel | Löb import / parse / elaborate / kernel |
| --- | --- | --- |
| Init.Prelude | 1.97 / 129 / 1320 / 296 | 0.00 / 14 / 14 / 8.71 |
| Init.Core | 9.99 / 71 / 828 / 127 | 5.41 / 0.17 / 0.04 / 0.01 |
| Mathlib.Basic.Logic.Basic | 768 / 48 / 398 / 58 | 234 / 0.20 / 0.01 / 0.00 |
| Mathlib.Logic.Function.Basic | 899 / 150 / 1480 / 131 | 278 / 0.20 / 0.01 / 0.00 |
| Mathlib.Data.List.Basic | 3210 / 124 / 1570 / 689 | 612 / 0.28 / 0.01 / 0.00 |
| Mathlib.Logic.Relation | 741 / 48 / 427 / 107 | 280 / 0.20 / 0.01 / 0.00 |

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
| Mathlib.Basic.Logic.Basic | 1060 / 133 | simp 13, rewriteSeq 9.68, refine 8.43 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 178 |
| Mathlib.Logic.Function.Basic | 1360 / 208 | exact 28, refine 28, grind 24 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 208 |
| Mathlib.Data.List.Basic | 2460 / 326 | grind 240, simp 171, rewriteSeq 86 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 327 |
| Mathlib.Logic.Relation | 1120 / 156 | grind 74, exact 46, induction 14 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 168 |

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
BLOOD_JOBS=1 BLOOD_CC=/usr/bin/clang nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o "$results/loeb-elab"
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
