# Source elaboration benchmark · 2026-12-31

**1,073 of 5,020 kernel constants matched Lean (21.4%).** Of those,
902 matched exactly, 170 differed only in binder names, and
1 differed in both binder names and let nondep flags. None differed only
in the flag. In 4 additional cases, a different body typechecked independently
at Lean's reference type. No target completed, so no end-to-end speed comparison qualifies.

The per-file rankings below count **named declarations**, not command occurrences.
For example, the leading Prelude blocker was a field receiver with no type
namespace (48 declarations); in Core it was an unavailable resolved constant
(166 declarations). Declarations never reached are shown separately.

Snapshot: integrated elaborator `9196dfd5457ae39c540aab3fa0172e4022171202`;
Blood 0.0.28 release build (Apple Clang 21), Lean 4.35.0, Mathlib
`56a005855ea17e0b0958f73ec801ae140b0a1679`, Darwin arm64 with 10 logical CPUs.
The driver parsed the original sources, without oracle command boundaries or
compiled-declaration recovery. Every timed run produced the same command and
term evidence as the corresponding correctness run.

## Source coverage


| Module | Lean constants | Same term | Binder names only | Let nondep flags only | Binder names and let nondep flags | Same type, checked value | Different type | Unsupported | Error | Not reached |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 2340 | 608 (26.0%) | 66 (2.8%) | 0 | 1 (0.0%) | 2 (0.1%) | 2 (0.1%) | 340 (14.5%) | 63 (2.7%) | 1258 (53.8%) |
| Init.Core | 1141 | 276 (24.2%) | 102 (8.9%) | 0 | 0 | 2 (0.2%) | 0 | 238 (20.9%) | 12 (1.1%) | 511 (44.8%) |
| Mathlib.Basic.Logic.Basic | 365 | 8 (2.2%) | 1 (0.3%) | 0 | 0 | 0 | 0 | 193 (52.9%) | 4 (1.1%) | 159 (43.6%) |
| Mathlib.Logic.Function.Basic | 376 | 10 (2.7%) | 1 (0.3%) | 0 | 0 | 0 | 0 | 178 (47.3%) | 10 (2.7%) | 177 (47.1%) |
| Mathlib.Data.List.Basic | 505 | 0 | 0 | 0 | 0 | 0 | 3 (0.6%) | 198 (39.2%) | 4 (0.8%) | 300 (59.4%) |
| Mathlib.Logic.Relation | 293 | 0 | 0 | 0 | 0 | 0 | 1 (0.3%) | 119 (40.6%) | 3 (1.0%) | 170 (58.0%) |

Each denominator includes generated and private constants, and excludes imports. A different body that Lean's kernel accepts is not an exact match. Import and parser failures before a named declaration leave it not reached.

| Module | First differences in oracle name order | First unmatched failure |
| --- | --- | --- |
| Init.Prelude | `And` (unsupported); `Applicative` (unsupported); `BitVec` (unsupported) | unsupported: attribute unbox |
| Init.Core | `ForIn'` (unsupported); `LawfulBEq` (unsupported); `LawfulSingleton` (unsupported) | unsupported: attribute grind |
| Mathlib.Basic.Logic.Basic | `Xor` (unsupported); `Xor'` (not reached); `and_forall_ne` (unsupported) | unsupported: imported macro Lean.Parser._aux_Init_Simproc___macroRules_Lean_Parser_command_Simproc_decl_(_):=__1 |
| Mathlib.Logic.Function.Basic | `cast_bijective` (unsupported); `cast_inj` (unsupported); `eq_mp_bijective` (unsupported) | unsupported: Lean.Elab.Term.termSort* |
| Mathlib.Data.List.Basic | `List.append_cons_inj_of_notMem` (not reached); `List.append_eq_has_append` (unsupported); `List.append_left_injective` (unsupported) | unsupported: Lean.Elab.Term.termType* |
| Mathlib.Logic.Relation | `flip_eq_iff` (unsupported); `irrefl_iff_le_ne` (unsupported); `irrefl_iff_subrelation_ne` (not reached) | unsupported: Lean.Elab.Term.termType* |

## Leading causes by number of declarations

Each named Lean constant contributes its first reported blocker or comparison failure once. The ranking shows the top 20 per file. Unreached constants have no individual diagnosis; their count and the first unmatched command failure are shown separately.

**Init.Prelude**: 405 attributed; 1258 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: field receiver has no type namespace | 48 |
| unsupported: postponed elaboration | 46 |
| unsupported: auto-bound implicit local | 42 |
| unsupported: missing builtin: OfNat | 37 |
| unsupported: discriminant type reduction | 21 |
| unsupported: unsafe, partial or nonrec declaration | 18 |
| error: unknown identifier: rfl | 15 |
| unsupported: stuck instance: LE | 15 |
| unsupported: missing builtin: Lean.Name.mkStr1 | 14 |
| unsupported: dotted identifier expected type | 9 |
| unsupported: stuck instance: LT | 9 |
| unsupported: inherited or unresolved field | 7 |
| unsupported: attribute match_pattern | 6 |
| unsupported: inductive attribute or modifier | 6 |
| error: Pattern variable was already used | 5 |
| error: unknown identifier: decide | 5 |
| unsupported: non-Nat literal pattern | 5 |
| unsupported: unavailable kernel dependency: Unit.unit | 5 |
| error: unknown identifier: Syntax | 3 |
| error: unknown identifier: dite | 3 |

**Init.Core**: 250 attributed; 511 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: unavailable resolved constant | 166 |
| unsupported: postponed elaboration | 21 |
| unsupported: inherited or unresolved field | 10 |
| unsupported: attribute deprecated | 6 |
| error: declaration metadata differs | 5 |
| unsupported: attribute symm | 5 |
| unsupported: attribute suggest_for | 4 |
| error: inductive elimination target expected | 3 |
| unsupported: attribute noinline | 3 |
| unsupported: auto-bound implicit local | 3 |
| unsupported: inductive attribute or modifier | 3 |
| error: unknown identifier: iff_false_intro | 2 |
| error: unknown identifier: imp_congr_ctx | 1 |
| error: unknown identifier: propext | 1 |
| unsupported: attribute csimp | 1 |
| unsupported: attribute refl | 1 |
| unsupported: inductive declaration modifier | 1 |
| unsupported: monad lift or missing coercion | 1 |
| unsupported: simp attribute parameters | 1 |
| unsupported: stuck coercion: nonconstant | 1 |

**Mathlib.Basic.Logic.Basic**: 197 attributed; 159 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: unavailable resolved constant | 128 |
| unsupported: Lean.Elab.Term.termSort* | 35 |
| unsupported: postponed elaboration | 13 |
| unsupported: unresolved macro-scoped identifier: Exists._@._internal._hyg.0 | 6 |
| unsupported: Lean.Elab.Term.termType* | 4 |
| error: declaration metadata differs | 2 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.Exists.fst.match_1 | 2 |
| unsupported: active scoped type class instances | 1 |
| unsupported: attribute deprecated | 1 |
| unsupported: attribute ext | 1 |
| unsupported: attribute grind | 1 |
| unsupported: attribute mfld_simps | 1 |
| unsupported: set_option linter.overlappingInstances | 1 |
| unsupported: set_option linter.unusedDecidableInType | 1 |

**Mathlib.Logic.Function.Basic**: 188 attributed; 177 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: unavailable resolved constant | 95 |
| unsupported: Lean.Elab.Term.termSort* | 24 |
| unsupported: postponed elaboration | 20 |
| unsupported: Lean.Elab.Term.termType* | 15 |
| unsupported: unresolved macro-scoped identifier: Exists._@._internal._hyg.0 | 5 |
| unsupported: attribute nontriviality | 4 |
| error: unknown identifier: h | 3 |
| error: unknown identifier: rightInverse_surjInv | 3 |
| unsupported: let pattern or equations | 3 |
| error: unknown identifier: h.injective | 1 |
| error: unknown identifier: h.leftInverse.injective | 1 |
| error: unknown identifier: invFun | 1 |
| error: unknown identifier: surjInv_eq | 1 |
| unsupported: active scoped type class instances | 1 |
| unsupported: attribute grind | 1 |
| unsupported: imported macro Mathlib.Notation._aux_Mathlib_Basic_ExistsUnique___macroRules_Mathlib_Notation_term∃!_,__1 | 1 |
| unsupported: inherited or unresolved field | 1 |
| unsupported: stuck coercion: Iff | 1 |
| unsupported: stuck term Lean.Parser.Term.fun at 38999: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 22701: nonconstant | 1 |

**Mathlib.Data.List.Basic**: 205 attributed; 300 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: unavailable resolved constant | 164 |
| unsupported: imported macro Lean._aux_Init_BinderPredicates___macroRules_Lean_term∀__,__1 | 8 |
| different type | 3 |
| unsupported: Mathlib.Meta.SetNotationForOrder.subsetStx' | 3 |
| unsupported: imported macro Lean._aux_Init_BinderPredicates___macroRules_Lean_term∃__,__1 | 3 |
| unsupported: unresolved macro-scoped identifier: Exists._@._internal._hyg.0 | 3 |
| unsupported: simp proposition preprocessing | 2 |
| unsupported: unsafe, partial or nonrec declaration | 2 |
| error: unknown identifier: reverse_involutive.bijective | 1 |
| error: unknown identifier: reverse_involutive.injective | 1 |
| error: unknown identifier: reverse_involutive.surjective | 1 |
| error: unsolved metavariable | 1 |
| unsupported: attribute congr | 1 |
| unsupported: distinct structure source type | 1 |
| unsupported: postponed elaboration | 1 |
| unsupported: simp attribute parameters | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 27795: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 28747: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 29176: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 29554: nonconstant | 1 |

**Mathlib.Logic.Relation**: 123 attributed; 170 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: unavailable resolved constant | 64 |
| unsupported: postponed elaboration | 26 |
| unsupported: auto-bound implicit local | 6 |
| unsupported: attribute grind | 4 |
| unsupported: inductive attribute or modifier | 3 |
| unsupported: unresolved macro-scoped identifier: Exists._@._internal._hyg.0 | 3 |
| unsupported: Lean.Elab.Term.termType* | 2 |
| different type | 1 |
| error: could not assign tactic goal | 1 |
| error: unknown identifier: EqvGen.is_equivalence | 1 |
| error: unknown identifier: rβ | 1 |
| unsupported: attribute refl | 1 |
| unsupported: attribute symm | 1 |
| unsupported: attribute trans | 1 |
| unsupported: context change with unassigned metavariables | 1 |
| unsupported: inherited or unresolved field | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 15743: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 16723: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 17675: nonconstant | 1 |
| unsupported: stuck term Lean.Parser.Term.paren at 28594: nonconstant | 1 |

The following are the 20 most frequent unsupported reasons per file (or all if fewer). Counts are command occurrences, including unnamed commands; they need not equal the number of unsupported constants.

**Init.Prelude**: 72 × `field receiver has no type namespace`; 66 × `postponed elaboration`; 45 × `auto-bound implicit local`; 37 × `missing builtin: OfNat`; 21 × `discriminant type reduction`; 18 × `unsafe, partial or nonrec declaration`; 15 × `stuck instance: LE`; 14 × `missing builtin: Lean.Name.mkStr1`; 10 × `inherited or unresolved field`; 10 × `missing builtin: CoeT`; 9 × `stuck instance: LT`; 9 × `dotted identifier expected type`; 7 × `attribute match_pattern`; 6 × `inductive attribute or modifier`; 5 × `Lean.Parser.Command.grindPattern`; 5 × `unavailable kernel dependency: Unit.unit`; 5 × `non-Nat literal pattern`; 3 × `attribute unbox`; 3 × `attribute csimp`; 3 × `inductive universe constraint`.

**Init.Core**: 176 × `unavailable resolved constant`; 38 × `postponed elaboration`; 12 × `inherited or unresolved field`; 6 × `attribute deprecated`; 5 × `attribute symm`; 4 × `attribute suggest_for`; 3 × `inductive attribute or modifier`; 3 × `attribute noinline`; 3 × `auto-bound implicit local`; 2 × `monad lift or missing coercion`; 1 × `attribute grind`; 1 × `under-applied eliminator`; 1 × `attribute csimp`; 1 × `attribute unbox`; 1 × `inductive declaration modifier`; 1 × `unresolved macro-scoped identifier: Ne._@.Init.Core._hyg.31`; 1 × `unresolved macro-scoped identifier: Ne._@.Init.Core._hyg.33`; 1 × `unresolved macro-scoped identifier: Ne._@.Init.Core._hyg.34`; 1 × `unresolved macro-scoped identifier: Ne._@.Init.Core._hyg.35`; 1 × `unresolved macro-scoped identifier: Ne._@.Init.Core._hyg.38`.

**Mathlib.Basic.Logic.Basic**: 144 × `unavailable resolved constant`; 47 × `Lean.Elab.Term.termSort*`; 23 × `Batteries.Tactic.Alias.alias`; 13 × `postponed elaboration`; 10 × `unresolved macro-scoped identifier: Exists._@._internal._hyg.0`; 6 × `Lean.Elab.Term.termType*`; 3 × `Batteries.Util.LibraryNote.commandLibrary_note___`; 2 × `imported macro Lean.Parser._aux_Init_Simproc___macroRules_Lean_Parser_command_Simproc_decl_(_):=__1`; 2 × `Batteries.Tactic.Alias.aliasLR`; 1 × `attribute deprecated`; 1 × `generalizing elimination target`; 1 × `set_option linter.unusedDecidableInType`; 1 × `attribute grind`; 1 × `stuck term Lean.Parser.Term.paren at 12496: nonconstant`; 1 × `dotted identifier expected type`; 1 × `field receiver has no type namespace`; 1 × `active scoped type class instances`; 1 × `attribute mfld_simps`; 1 × `attribute ext`; 1 × `set_option linter.overlappingInstances`.

**Mathlib.Logic.Function.Basic**: 123 × `unavailable resolved constant`; 33 × `Lean.Elab.Term.termSort*`; 22 × `postponed elaboration`; 21 × `Lean.Elab.Term.termType*`; 15 × `lambda in generated instance name`; 5 × `unresolved macro-scoped identifier: Exists._@._internal._hyg.0`; 4 × `attribute nontriviality`; 3 × `let pattern or equations`; 3 × `inherited or unresolved field`; 3 × `Batteries.Tactic.Alias.alias`; 1 × `stuck coercion: Iff`; 1 × `imported macro Mathlib.Notation._aux_Mathlib_Basic_ExistsUnique___macroRules_Mathlib_Notation_term∃!_,__1`; 1 × `stuck term Lean.Parser.Term.paren at 22701: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 22808: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 22924: nonconstant`; 1 × `attribute grind`; 1 × `attribute congr`; 1 × `stuck term Lean.Parser.Term.typeAscription at 28101: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 28330: nonconstant`; 1 × `attribute nolint`.

**Mathlib.Data.List.Basic**: 179 × `unavailable resolved constant`; 8 × `imported macro Lean._aux_Init_BinderPredicates___macroRules_Lean_term∀__,__1`; 5 × `Mathlib.Meta.SetNotationForOrder.subsetStx'`; 4 × `unresolved macro-scoped identifier: Exists._@._internal._hyg.0`; 3 × `Batteries.Tactic.Alias.alias`; 3 × `imported macro Lean._aux_Init_BinderPredicates___macroRules_Lean_term∃__,__1`; 2 × `simp proposition preprocessing`; 2 × `simp attribute parameters`; 2 × `attribute refl`; 2 × `unsafe, partial or nonrec declaration`; 1 × `Lean.Elab.Term.termType*`; 1 × `distinct structure source type`; 1 × `unresolved macro-scoped identifier: List.nil._@.Mathlib.Data.List.Basic._hyg.2`; 1 × `instance name with parent projection`; 1 × `unresolved macro-scoped identifier: List.cons._@.Mathlib.Data.List.Basic._hyg.3`; 1 × `Batteries.Tactic.Alias.aliasLR`; 1 × `unresolved macro-scoped identifier: List.cons._@.Mathlib.Data.List.Basic._hyg.17`; 1 × `stuck instance: Singleton`; 1 × `unresolved macro-scoped identifier: List.cons._@.Mathlib.Data.List.Basic._hyg.66`; 1 × `unresolved macro-scoped identifier: List.nil._@.Mathlib.Data.List.Basic._hyg.67`.

**Mathlib.Logic.Relation**: 86 × `unavailable resolved constant`; 27 × `postponed elaboration`; 19 × `attribute grind`; 18 × `Batteries.Tactic.Alias.alias`; 7 × `auto-bound implicit local`; 4 × `unresolved macro-scoped identifier: Exists._@._internal._hyg.0`; 3 × `Lean.Elab.Term.termType*`; 3 × `inductive attribute or modifier`; 3 × `attribute refl`; 2 × `attribute trans`; 2 × `inherited or unresolved field`; 1 × `attribute mk_iff`; 1 × `stuck term Lean.Parser.Term.paren at 15667: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 15743: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 15933: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 16497: nonconstant`; 1 × `attribute symm`; 1 × `stuck term Lean.Parser.Term.paren at 16623: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 16723: nonconstant`; 1 × `stuck term Lean.Parser.Term.paren at 17675: nonconstant`.

## End-to-end time


Five fresh process runs of each executable per real file, alternating order; CPU is child user + system time. Timings are milliseconds. A partial attempt includes the process startup, imports and work until the driver exits; it is not the time to elaborate the file. A speed comparison requires all terms to match up to binder names and let nondep flags and matching term evidence on every timed run.

| Module | Same incl. names and flags / total | Lean CPU / wall | Löb CPU / wall | 1m load before → after | Comparable |
| --- | --- | --- | --- | --- | --- |
| Init.Prelude | 675 / 2340 | 2626 / 1849 | 87 / 203 | 143.0 → 139.0 | no |
| Init.Core | 378 / 1141 | 1970 / 2324 | 88 / 297 | 143.7 → 158.3 | no |
| Mathlib.Basic.Logic.Basic | 9 / 365 | 2158 / 1569 | 364 / 396 | 169.8 → 164.4 | no |
| Mathlib.Logic.Function.Basic | 11 / 376 | 2737 / 3868 | 423 / 1601 | 186.1 → 194.3 | no |
| Mathlib.Data.List.Basic | 0 / 505 | 5073 / 3489 | 612 / 736 | 201.9 → 205.9 | no |
| Mathlib.Logic.Relation | 0 / 293 | 2661 / 4388 | 398 / 702 | 186.9 → 192.5 | no |

Lean phase values are from a separate instrumented run; Löb phases are medians of sums reported during the timed runs. Events may overlap or be nested; they do not sum to CPU or wall time. A dash means the phase was not reported. Earlier drivers charged failed imports to elaboration.

| Module | Lean import / parse / elaborate / kernel | Löb import / parse / elaborate / kernel |
| --- | --- | --- |
| Init.Prelude | 3.08 / 162 / 1440 / 309 | 0.19 / 27 / 42 / 14 |
| Init.Core | 42 / 90 / 1640 / 214 | 13 / 25 / 43 / 15 |
| Mathlib.Basic.Logic.Basic | 826 / 112 / 1310 / 115 | 357 / 11 / 5.28 / 0.91 |
| Mathlib.Logic.Function.Basic | 2100 / 168 / 1500 / 135 | 908 / 106 / 79 / 1.64 |
| Mathlib.Data.List.Basic | 964 / 58 / 890 / 483 | 578 / 22 / 49 / 2.21 |
| Mathlib.Logic.Relation | 4200 / 200 / 1250 / 395 | 501 / 24 / 33 / 0.30 |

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
| Mathlib.Basic.Logic.Basic | 1720 / 230 | simp 51, refine 40, exact 30 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 292 |
| Mathlib.Logic.Function.Basic | 1260 / 226 | exact 25, refine 22, grind 19 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 192 |
| Mathlib.Data.List.Basic | 2800 / 203 | grind 104, exact 94, simp 60 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 297 |
| Mathlib.Logic.Relation | 1890 / 297 | grind 195, exact 40, Lean.Elab.Tactic.Ext.ext 38 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 203 |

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
