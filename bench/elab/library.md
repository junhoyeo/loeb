# Strict library survey

**4,830 / 6,979 declarations matched (69.2%); 17 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

**Median strict share per file: 66.2%** across 77 nonempty files. **Without the largest file: 2,943 / 5,081 (57.9%)** across the other 79 files. Largest by Lean declaration count: `Lean.Data.Lsp.LanguageFeatures` (1,898). Empty files have no per-file share; nonempty files with no verified matches count as zero.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 467 | 70.4% | 5 | 4 | 4 |
| Std | 12 | 593 | 380 | 64.1% | 2 | 8 | 0 |
| Lean | 10 | 2387 | 2294 | 96.1% | 3 | 1 | 0 |
| Mathlib | 45 | 3336 | 1689 | 50.6% | 7 | 19 | 3 |
| Init + Std | 25 | 1256 | 847 | 67.4% | 7 | 12 | 4 |
| All | 80 | 6979 | 4830 | 69.2% | 17 | 32 | 7 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 2,551; same term, other binder names: 2,279; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 0; same type and the kernel accepts the value: 51; different type: 32; unsupported: 523; error: 126; not reached: 1,417.

Previous frozen run (3df90fc): 4,689 matches, 28 structural type differences and 1,512 not reached. Change on 70e3a88: +141 matches, +4 structural type differences, -95 not reached. The runs up to 90d6d05 elaborated the Mathlib references with Lean's default options and a limit of 120 s per file; later runs use the options of Mathlib's lakefile.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 7 |
| b: definitionally equal type | 25 |
| c: depends on failed declaration | 0 |
| unchecked type comparison | 0 |

Alarm outcomes: different signature: 1; unequal: 6. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

**a: kernel type alarm**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.ContinuousHom.id_comp | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSigmaSubtype._proof_4 | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.ofOrd._proof_1 | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.ofOrd._proof_2 | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.ofOrd._proof_3 | unequal | — |
| Init.Data.Nat.Control | _private.Init.Data.Nat.Control.0.Nat.forM._proof_1 | unequal | — |
| Mathlib.Lean.Expr.ExtraRecognizers | _private.Mathlib.Lean.Expr.ExtraRecognizers.0.Lean.Expr.coeTypeSet?._sparseCasesOn_1 | different signature | universe arity: candidate 2, reference 1 |

**b: definitionally equal type**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.injEq | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.injEq | equal | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | Matrix.diagonal_comp_single | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_3 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_4 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_5 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedPoints.minpoly.eval₂' | equal | — |
| Mathlib.FieldTheory.Fixed | FixedPoints.minpoly.of_eval₂ | equal | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | MvPolynomial.renameSymmetricSubalgebra._proof_1 | equal | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | MvPolynomial.renameSymmetricSubalgebra._proof_2 | equal | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | MvPolynomial.renameSymmetricSubalgebra._proof_3 | equal | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | MvPolynomial.renameSymmetricSubalgebra._proof_4 | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.containsThenInsertIfNew_eq_containsₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.containsThenInsertIfNew_eq_insertIfNewₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.containsThenInsert_eq_containsₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.containsThenInsert_eq_insertₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.getThenInsertIfNew?_eq_get?ₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.getThenInsertIfNew?_eq_insertIfNewₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.Const.getThenInsertIfNew?_eq_get?ₘ | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.Const.getThenInsertIfNew?_eq_insertIfNewₘ | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.instFromJsonParameterInformationLabel.match_1 | equal | — |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | PositiveLinearMap.instAdd._proof_1 | equal | — |
| Mathlib.Lean.Expr.ExtraRecognizers | _private.Mathlib.Lean.Expr.ExtraRecognizers.0.Lean.Expr.coeTypeSet?.match_1 | equal | — |

For category (c) the strict driver must have reported an earlier failed declaration, and its reference constant must be absent from the candidate type and replaced by a same-named implicit binder. Generated siblings inherit that witness only across explicit type or inductive-family links in the same source command. A generated name or an earlier error by itself does not suppress an alarm. A `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.

## Cross-library root priorities

**1,830 unique declarations attributed to 408 observed roots.** 1,825 come from failed commands, 5 from dependent kernel terms, and 0 from source left unvisited after a terminal stop. 268 other nonmatching declarations lack a traced root; 0 were not verified.

An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | terms | unavailable field | 114 | 114 | 0 | 0 | 37 | Mathlib.Combinatorics.Matroid.Closure:180 · IsFlat.closure · error: 8971: unavailable field: Matroid.subset_closure<br>Mathlib.Order.OmegaCompletePartialOrder:408 · ωScottContinuous.apply₂ · error: 15121: unavailable field: Function.of_monotone_map_ωSup<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:357 · lt_sum_of_lt · error: 15937: unavailable field: Function.lt_add_of_lt |
| 2 | olean | runtime: Lean.Parser.Tactic.grind | 111 | 111 | 0 | 0 | 6 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.GroupTheory.Congruence.Defs:523 · comap_comp · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.Logic.Equiv.Basic:802 · piCongrLeft' · unsupported: Lean.Parser.Tactic.grind |
| 3 | olean | runtime: Lean.Parser.Tactic.omega | 79 | 79 | 0 | 0 | 12 | Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Div.Lemmas:59 · div_le_iff_le_mul · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Control:83 · allM · unsupported: Lean.Parser.Tactic.omega |
| 4 | olean | runtime: registered term elaborator | 76 | 76 | 0 | 0 | 14 | Mathlib.GroupTheory.Congruence.Defs:613 · monoid · unsupported: registered term elaborator: Mathlib.Elab.FastInstance.elabFastInstance<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:193 · PositiveLinearMap.instAddCommMonoid · unsupported: registered term elaborator: Mathlib.Elab.FastInstance.elabFastInstance<br>Mathlib.Data.List.Forall2:136 · Forall₂.length_eq · unsupported: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| 5 | olean | Mathlib.Tactic.convert | 67 | 67 | 0 | 0 | 9 | Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: Mathlib.Tactic.convert<br>Mathlib.Combinatorics.Matroid.Closure:499 · closure_iInter_eq_iInter_closure_of_iUnion_indep · unsupported: Mathlib.Tactic.convert<br>Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · unsupported: Mathlib.Tactic.convert |
| 6 | terms | field receiver has no type namespace | 56 | 56 | 0 | 0 | 30 | Mathlib.Combinatorics.Matroid.Closure:877 · spanning_iff_exists_isBase_subset' · error: 45133: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:387 · Indep.notMem_closure_iff · error: 19369: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:961 · isBase_iff_minimal_spanning · error: 49280: field receiver has no type namespace |
| 7 | tactics | unsolved goals | 52 | 52 | 0 | 0 | 13 | Init.Data.Array.MinMax:116 · min?_toList · error: 3257: unsolved goals<br>Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: unsolved goals<br>Init.Omega.LinearCombo:165 · sub_eval · error: 6128: unsolved goals |
| 8 | tactics | compiled tactic extern | 49 | 49 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: compiled tactic extern: pow |
| 9 | tactics | could not assign tactic goal | 40 | 40 | 0 | 0 | 2 | Mathlib.Logic.Equiv.Basic:320 · subtypeSubtypeEquivSubtypeExists · error: 12778: could not assign tactic goal<br>Mathlib.Analysis.Analytic.Composition:1022 · sigma_composition_eq_iff · error: 52388: could not assign tactic goal |
| 10 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 39 | 39 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.SetTheory.Cardinal.SchroederBernstein:112 · min_injective · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.FieldTheory.Fixed:133 · linearIndependent_smul_of_linearIndependent · unsupported: simproc: ExistsAndEq.existsAndEq |
| 11 | olean | Aesop.Frontend.Parser.aesopTactic | 37 | 37 | 0 | 0 | 11 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: Aesop.Frontend.Parser.aesopTactic<br>Mathlib.Geometry.Convex.Cone.Pointed:364 · gc_ofSubmodule_lineal · unsupported: Aesop.Frontend.Parser.aesopTactic<br>Mathlib.Combinatorics.Matroid.Closure:841 · spanning_iff_ground_subset_closure · unsupported: Aesop.Frontend.Parser.aesopTactic |
| 12 | terms | unknown constant | 36 | 36 | 0 | 0 | 1 | Lean.ResolveName:164 · resolveOpenDecls · error: 0: unknown constant |
| 13 | meta | universe metavariable generalization | 34 | 34 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:28 · ExtractTarget · unsupported: universe metavariable generalization |
| 14 | commands | attribute to_fun | 33 | 33 | 0 | 0 | 7 | Mathlib.Order.OmegaCompletePartialOrder:314 · ωScottContinuous.const · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun |
| 15 | tactics | simp made no progress | 33 | 33 | 0 | 0 | 7 | Mathlib.GroupTheory.Congruence.Defs:626 · map_of_mul_left_rel_one · error: 30102: simp made no progress<br>Init.Data.Array.MinMax:95 · _root_.List.min_eq_min_toArray · error: 2574: simp made no progress<br>Mathlib.LinearAlgebra.Matrix.Diagonal:63 · range_diagonal · error: 2056: simp made no progress |
| 16 | terms | equation proof requires cases | 33 | 33 | 0 | 0 | 5 | Std.Data.DHashMap.Internal.Model:657 · insertMany_eq_insertListₘ · unsupported: equation proof requires cases<br>Std.Do.SPred.SPred:156 · conjunction_apply · unsupported: equation proof requires cases<br>Std.Data.DHashMap.Internal.Model:736 · Const.insertMany_eq_insertListₘ · unsupported: equation proof requires cases |
| 17 | terms | obtain without a single inferred value | 33 | 33 | 0 | 0 | 5 | Mathlib.Analysis.Analytic.Composition:548 · compChangeOfVariables · unsupported: obtain without a single inferred value<br>Mathlib.Dynamics.Ergodic.MeasurePreserving:210 · exists_mem_iterate_mem_of_measure_univ_lt_mul_measure · unsupported: obtain without a single inferred value<br>Mathlib.Topology.Algebra.Order.Field:97 · IsStrictOrderedRing.toContinuousInv₀ · unsupported: obtain without a single inferred value |
| 18 | match | predicate matcher discriminant order | 30 | 30 | 0 | 0 | 5 | Mathlib.Data.List.Forall2:215 · rel_append · unsupported: predicate matcher discriminant order<br>Mathlib.Data.List.Forall2:116 · left_unique_forall₂' · unsupported: predicate matcher discriminant order<br>Mathlib.Data.List.Forall2:124 · right_unique_forall₂' · unsupported: predicate matcher discriminant order |
| 19 | olean | runtime: simproc: UInt64.reduceToNat | 30 | 30 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:97 · bucket_updateBucket · unsupported: simproc: UInt64.reduceToNat |
| 20 | terms | unknown identifier | 27 | 27 | 0 | 0 | 6 | Mathlib.GroupTheory.Congruence.Defs:120 · toSetoid_inj · error: 4984: unknown identifier: toSetoid_injective.eq_iff<br>Mathlib.Control.Traversable.Basic:161 · comp · error: 6047: unknown identifier: functor_norm<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:435 · pow · error: 19052: unknown identifier: push_cast |
| 21 | terms | no coercion to function or sort | 26 | 26 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:399 · conGen_eq · error: 18466: no coercion to function or sort<br>Mathlib.FieldTheory.Fixed:261 · minpoly_eq_minpoly · error: 10436: no coercion to function or sort<br>Mathlib.Order.OmegaCompletePartialOrder:711 · ωSup_apply_ωSup · error: 26784: no coercion to function or sort |
| 22 | olean | Mathlib.Tactic.Abel.abelNF | 26 | 26 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:394 · toSubmodule · unsupported: Mathlib.Tactic.Abel.abelNF |
| 23 | commands | depends on failed declaration (upstream not resolved) | 24 | 24 | 0 | 0 | 3 | Mathlib.Tactic.DefEqAbuse:169 · findLeafFailures · unsupported: depends on failed Lean.MessageData.visitTraceNodesM<br>Mathlib.Tactic.DefEqAbuse:179 · collectIsDefEqChecks · unsupported: depends on failed Lean.MessageData.visitTraceNodesM<br>Mathlib.Tactic.DefEqAbuse:248 · findSynthSuccessApps · unsupported: depends on failed Lean.MessageData.visitTraceNodesM |
| 24 | olean | Mathlib.Tactic.Tauto.tauto | 24 | 24 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:357 · Con.instCompleteLattice · unsupported: Mathlib.Tactic.Tauto.tauto |
| 25 | match | recursion that is not structural | 22 | 22 | 0 | 0 | 2 | Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: recursion that is not structural<br>Mathlib.Tactic.DefEqAbuse:75 · visitTraceNodesM · unsupported: recursion that is not structural |
| 26 | olean | Batteries.Tactic.tacticTrans___ | 22 | 22 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:215 · ωSup_le_iff · unsupported: Batteries.Tactic.tacticTrans___<br>Mathlib.Analysis.Calculus.TangentCone.Basic:232 · UniqueDiffWithinAt.mono_field · unsupported: Batteries.Tactic.tacticTrans___ |
| 27 | inductive | ordered simp recursor or projection | 21 | 21 | 0 | 0 | 10 | Mathlib.Data.List.Forall2:95 · forall₂_and_left · unsupported: ordered simp recursor or projection<br>Init.Omega.LinearCombo:186 · mul_eval_of_const_left · unsupported: ordered simp recursor or projection<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:95 · esymm_pair_one · unsupported: ordered simp recursor or projection |
| 28 | terms | Lean.modCast | 21 | 21 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:607 · padicValNat_factorial · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:651 · padicValNat_choose · unsupported: Lean.modCast |
| 29 | inductive | constructor form of a value pattern | 20 | 20 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.Subfield:33 · Operands · unsupported: constructor form of a value pattern |
| 30 | terms | failed to synthesize instance: BoundedOrder | 20 | 20 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · error: 0: failed to synthesize instance: BoundedOrder |
| 31 | terms | contradiction search for empty types and disequalities | 19 | 19 | 0 | 0 | 2 | Std.Time.Date.Unit.Weekday:101 · toOrdinal.inj · unsupported: contradiction search for empty types and disequalities<br>Init.Data.Nat.Div.Lemmas:96 · div_pos · unsupported: contradiction search for empty types and disequalities |
| 32 | commands | attribute norm_cast | 18 | 18 | 0 | 0 | 12 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.Geometry.Convex.Cone.Pointed:252 · toConvexCone_map · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast |
| 33 | terms | failed to synthesize instance: Monoid | 18 | 18 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:711 · liftOnUnits · error: 0: failed to synthesize instance: Monoid<br>Mathlib.GroupTheory.Congruence.Defs:746 · induction_on_units · error: 0: failed to synthesize instance: Monoid |
| 34 | terms | invalid target | 16 | 16 | 0 | 0 | 4 | Mathlib.LinearAlgebra.Orientation:147 · map_orientation_eq_det_inv_smul · error: 5203: invalid target<br>Mathlib.LinearAlgebra.Orientation:213 · eq_or_eq_neg_of_isEmpty · error: 7999: invalid target<br>Mathlib.LinearAlgebra.Orientation:247 · orientation_eq_or_eq_neg · error: 9393: invalid target |
| 35 | terms | dependent cases or local let generalization | 16 | 16 | 0 | 0 | 2 | Init.Data.Array.MinMax:81 · _root_.List.min_toArray · unsupported: dependent cases or local let generalization<br>Init.Data.Array.MinMax:121 · _root_.List.max_toArray · unsupported: dependent cases or local let generalization |
| 36 | olean | unhandled syntax or residual goals: Mathlib.Tactic.clear! | 16 | 16 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.clear! |
| 37 | tactics | postponed simp argument | 15 | 15 | 0 | 0 | 3 | Mathlib.Combinatorics.Matroid.Closure:168 · mem_closure_iff_forall_mem_isFlat · unsupported: postponed simp argument<br>Mathlib.Combinatorics.Matroid.Closure:172 · subset_closure_iff_forall_subset_isFlat · unsupported: postponed simp argument<br>Mathlib.Combinatorics.Matroid.Closure:176 · subset_closure · unsupported: postponed simp argument |
| 38 | terms | the expected type of a dotted identifier is not of the form C ... | 14 | 14 | 0 | 0 | 2 | Lean.ResolveName:340 · resolveNamespace · error: 14806: the expected type of a dotted identifier is not of the form C ...<br>Lean.ResolveName:382 · preprocessSyntaxAndResolve · error: 16673: the expected type of a dotted identifier is not of the form C ... |
| 39 | terms | nested trailing rcases alternatives | 13 | 13 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:504 · padicValNat_le_nat_log · unsupported: nested trailing rcases alternatives<br>Mathlib.Topology.Algebra.Order.Field:275 · tendsto_const_mul_pow_nhds_iff' · unsupported: nested trailing rcases alternatives |
| 40 | tactics | simp configuration | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith |
| 41 | instances | stuck instance | 11 | 11 | 0 | 0 | 6 | Mathlib.Topology.Algebra.Group.GroupTopology:151 · GroupTopology.instCompleteSemilatticeInf · unsupported: stuck instance: Group<br>Std.WP.Assertion:94 · NondetFun.evalsTo_apply_1 · unsupported: stuck instance: Std.WP.Assertion.NondetFun<br>Std.WP.Assertion:99 · NondetFun.evalsTo_apply_2 · unsupported: stuck instance: Std.WP.Assertion.NondetFun |
| 42 | terms | indexed rcases | 11 | 11 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:278 · sublistForall₂_iff · unsupported: indexed rcases<br>Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 43 | terms | typed rcases pattern | 11 | 11 | 0 | 0 | 2 | Mathlib.MeasureTheory.Measure.OpenPos:113 · eqOn_open_of_ae_eq · unsupported: typed rcases pattern<br>Mathlib.Logic.Equiv.Basic:725 · Equiv.instNontrivialPerm · unsupported: typed rcases pattern |
| 44 | match | non-unary well-founded measure | 11 | 11 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:55 · go_get_aux · unsupported: non-unary well-founded measure |
| 45 | meta | abstracting a proof with metavariables | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · unsupported: abstracting a proof with metavariables |
| 46 | terms | delta or unfold at | 10 | 10 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:136 · _root_.ConvexCone.toPointedCone · unsupported: delta or unfold at |
| 47 | match | error | 9 | 8 | 1 | 0 | 8 | Mathlib.GroupTheory.Congruence.Defs:351 · AddCon.instPartialOrder · unsupported: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:351 · AddCon.instPartialOrder._proof_4 · unsupported: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:351 · AddCon.instPartialOrder._proof_1 · unsupported: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch |
| 48 | olean | Mathlib.Tactic.Contrapose.contrapose | 9 | 9 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:377 · num_or_den_zero_padicVal · unsupported: Mathlib.Tactic.Contrapose.contrapose<br>Mathlib.Basic.Finite.Prod:233 · finite_image2 · unsupported: Mathlib.Tactic.Contrapose.contrapose<br>Mathlib.MeasureTheory.Measure.OpenPos:219 · measure_closedBall_pos_iff · unsupported: Mathlib.Tactic.Contrapose.contrapose |
| 49 | commands | attribute mono | 9 | 9 | 0 | 0 | 3 | Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:543 · apply_mono · unsupported: attribute mono |
| 50 | commands | attribute builtin_command_elab | 9 | 9 | 0 | 0 | 2 | Lean.Elab.Recall:44 · elabRecall · unsupported: attribute builtin_command_elab<br>Lean.Elab.Recall:33 · elabRecall? · unsupported: attribute builtin_command_elab |
| 51 | commands | attribute | 9 | 9 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:343 · finrank_eq_card · unsupported: attribute  |
| 52 | olean | unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 9 | 9 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic |
| 53 | meta | postponed elaboration | 8 | 8 | 0 | 0 | 3 | Init.Data.Array.MinMax:214 · min?_eq_some_iff · unsupported: postponed elaboration<br>Mathlib.Probability.UniformOn:81 · uniformOn_univ · unsupported: postponed elaboration<br>Init.Data.Array.MinMax:286 · max?_eq_some_iff · unsupported: postponed elaboration |
| 54 | terms | failed to synthesize instance: TopologicalSpace | 8 | 8 | 0 | 0 | 3 | Mathlib.Geometry.Convex.ConvexSpace.Topology:41 · continuous_iff · error: 0: failed to synthesize instance: TopologicalSpace<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:46 · continuous_weights_apply · error: 0: failed to synthesize instance: TopologicalSpace<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:51 · continuous_map_weights_apply · error: 0: failed to synthesize instance: TopologicalSpace |
| 55 | commands | expected unhygienic identifier | 8 | 8 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:113 · UniqueDiffWithinAt.closure · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Calculus.TangentCone.Basic:106 · UniqueDiffWithinAt.mono · unsupported: expected unhygienic identifier |
| 56 | inductive | nested inductive predicate recursive call | 8 | 8 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:249 · rel_filter · unsupported: nested inductive predicate recursive call<br>Mathlib.Data.List.Forall2:262 · rel_filterMap · unsupported: nested inductive predicate recursive call |
| 57 | instances | stuck coercion | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:277 · ωScottContinuous.map_ωSup · unsupported: stuck coercion: Monotone<br>Mathlib.Order.OmegaCompletePartialOrder:269 · ωScottContinuous.isLUB · unsupported: stuck coercion: Monotone |
| 58 | match | type mismatch | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:525 · ofFun · error: 19719: type mismatch<br>Mathlib.Order.OmegaCompletePartialOrder:280 · ωScottContinuous_iff_monotone_map_ωSup · error: 10661: type mismatch |
| 59 | olean | Batteries.Tactic.exacts | 8 | 8 | 0 | 0 | 2 | Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · unsupported: Batteries.Tactic.exacts<br>Mathlib.Probability.UniformOn:176 · uniformOn_union · unsupported: Batteries.Tactic.exacts |
| 60 | terms | Mathlib.Meta.FunProp.funPropTacStx | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: Mathlib.Meta.FunProp.funPropTacStx |
| 61 | terms | fields missing: bot | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · error: 3867: fields missing: bot |
| 62 | terms | ext generator | 7 | 7 | 0 | 0 | 7 | Mathlib.Algebra.Order.Module.PositiveLinearMap:89 · PositiveLinearMap.ext_iff · unsupported: ext generator<br>Mathlib.Control.Traversable.Basic:120 · ApplicativeTransformation.ext_iff · unsupported: ext generator<br>Mathlib.Geometry.Convex.Cone.Pointed:123 · PointedCone.ext_iff · unsupported: ext generator |
| 63 | commands | mutual declaration modifiers | 7 | 7 | 0 | 0 | 1 | Lean.Compiler.LCNF.Renaming:35 · FunDecl.applyRenaming · unsupported: mutual declaration modifiers |
| 64 | match | file runtime | 7 | 7 | 0 | 0 | 1 | Init.Data.Nat.Control:40 · forRevM · unsupported: file runtime: declaration mismatch: _private.Init.Data.Nat.Control.0.Nat.forM.loop._proof_3 |
| 65 | terms | failed to synthesize instance: OmegaCompletePartialOrder | 7 | 7 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:663 · ωSup · error: 0: failed to synthesize instance: OmegaCompletePartialOrder |
| 66 | terms | unknown free variable | 7 | 7 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:467 · sigmaSigmaSubtypeEq · error: 0: unknown free variable |
| 67 | commands | scoped or local attribute | 6 | 6 | 0 | 0 | 9 | Mathlib.Logic.Equiv.Basic:444 · Equiv.sigmaAssoc.eq_1 · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute |
| 68 | tactics | simp expression metavariable scope | 6 | 6 | 0 | 0 | 4 | Mathlib.Control.Basic:78 · fish_pure · unsupported: simp expression metavariable scope<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:370 · rename_psum · unsupported: simp expression metavariable scope<br>Mathlib.Control.Basic:82 · fish_pipe · unsupported: simp expression metavariable scope |
| 69 | terms | failed to synthesize instance: SupSet | 6 | 6 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:483 · sSup_def · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:462 · conGen_sSup · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:465 · conGen_iSup · error: 0: failed to synthesize instance: SupSet |
| 70 | match | Lean.Parser.Tactic.match | 6 | 6 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:159 · forall₂_zip · unsupported: Lean.Parser.Tactic.match<br>Mathlib.Analysis.Analytic.Composition:362 · id_apply_of_one_lt · unsupported: Lean.Parser.Tactic.match |
| 71 | tactics | Lean.Parser.Tactic.lia | 6 | 6 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:555 · range_pow_padicValNat_subset_divisors · unsupported: Lean.Parser.Tactic.lia<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:527 · nat_log_eq_padicValNat_iff · unsupported: Lean.Parser.Tactic.lia |
| 72 | terms | failed to synthesize instance: Min | 6 | 6 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:374 · coe_inf · error: 0: failed to synthesize instance: Min<br>Mathlib.GroupTheory.Congruence.Defs:391 · inf_iff_and · error: 0: failed to synthesize instance: Min |
| 73 | terms | Lean.Parser.Term.quot | 6 | 6 | 0 | 0 | 1 | Mathlib.Util.DelabNonCanonical:30 · delabCheckingCanonical · unsupported: Lean.Parser.Term.quot |
| 74 | terms | with_reducible rfl through implicit lambdas | 6 | 6 | 0 | 0 | 1 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:258 · support_esymm'' · unsupported: with_reducible rfl through implicit lambdas |
| 75 | conv | Lean.Parser.Tactic.Conv.conv | 5 | 5 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:168 · add_div · unsupported: Lean.Parser.Tactic.Conv.conv<br>Mathlib.Probability.UniformOn:187 · uniformOn_disjoint_union · unsupported: Lean.Parser.Tactic.Conv.conv |
| 76 | terms | failed to synthesize instance: Max | 5 | 5 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:468 · sup_def · error: 0: failed to synthesize instance: Max<br>Mathlib.GroupTheory.Congruence.Defs:459 · conGen_sup · error: 0: failed to synthesize instance: Max |
| 77 | commands | local Lean.Parser.Command.attribute | 5 | 5 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:80 · topologicalSpace · unsupported: local Lean.Parser.Command.attribute |
| 78 | olean | Mathlib.Tactic.useSyntax | 5 | 5 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:605 · indep_iff_forall_notMem_closure_sdiff · unsupported: Mathlib.Tactic.useSyntax |
| 79 | tactics | Lean.Parser.Tactic.quot | 5 | 5 | 0 | 0 | 1 | Mathlib.Lean.Meta:28 · existsi · unsupported: Lean.Parser.Tactic.quot |
| 80 | tactics | open native tactic target | 5 | 5 | 0 | 0 | 1 | Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · unsupported: open native tactic target |
| 81 | terms | mixed mutual declarations | 5 | 5 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas:29 · go_Inv_of_Inv · unsupported: mixed mutual declarations |
| 82 | terms | instance key function telescope | 4 | 4 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:350 · id_apply_one · unsupported: instance key function telescope<br>Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: instance key function telescope<br>Mathlib.Analysis.Analytic.Composition:347 · id_apply_zero · unsupported: instance key function telescope |
| 83 | tactics | Lean.Parser.Tactic.simpaUsingBang | 4 | 4 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:84 · tendsto_pow_neg_atTop · unsupported: Lean.Parser.Tactic.simpaUsingBang<br>Mathlib.Order.OmegaCompletePartialOrder:579 · ωScottContinuous.map · unsupported: Lean.Parser.Tactic.simpaUsingBang |
| 84 | tactics | simp theorem on a projection | 4 | 4 | 0 | 0 | 2 | Mathlib.Combinatorics.Matroid.Closure:402 · Indep.insert_indep_iff · unsupported: simp theorem on a projection<br>Mathlib.Combinatorics.Matroid.Closure:413 · Indep.insert_sdiff_indep_iff · unsupported: simp theorem on a projection |
| 85 | terms | failed to synthesize instance: Bot | 4 | 4 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:383 · toSetoid_bot · error: 0: failed to synthesize instance: Bot<br>Mathlib.Topology.Algebra.Group.GroupTopology:111 · toTopologicalSpace_bot · error: 0: failed to synthesize instance: Bot |
| 86 | terms | failed to synthesize instance: ContinuousMul | 4 | 4 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:213 · Filter.Tendsto.div_atTop · error: 0: failed to synthesize instance: ContinuousMul<br>Mathlib.Topology.Algebra.Order.Field:218 · Filter.Tendsto.div_atBot · error: 0: failed to synthesize instance: ContinuousMul |
| 87 | to_additive | to_additive nested declaration | 4 | 2 | 2 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:214 · AddCon.instDecidableEqQuotientOfDecidableCoeForallProp · unsupported: to_additive nested declaration<br>Mathlib.GroupTheory.Congruence.Defs:584 · AddCon.nsmul · unsupported: to_additive nested declaration |
| 88 | to_additive | to_additive shared proof | 4 | 2 | 2 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap · unsupported: to_additive shared proof<br>Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap._proof_2 · unsupported: to_additive shared proof |
| 89 | commands | file runtime | 4 | 4 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:117 · toSetoid_injective · unsupported: file runtime: compiled command added a different declaration set |
| 90 | match | local recursive binder result type | 4 | 4 | 0 | 0 | 1 | Mathlib.Lean.Meta:39 · intros! · unsupported: local recursive binder result type |
| 91 | meta | unassigned declaration metavariable | 4 | 4 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:110 · IsTopologicalRing.of_norm · unsupported: unassigned declaration metavariable |
| 92 | olean | Mathlib.Tactic.lift | 4 | 4 | 0 | 0 | 1 | Mathlib.Probability.UniformOn:220 · uniformOn_pi · unsupported: Mathlib.Tactic.lift |
| 93 | tactics | Lean.Parser.Tactic.normCast0 | 4 | 4 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Orientation:175 · orientation_unitsSMul · unsupported: Lean.Parser.Tactic.normCast0 |
| 94 | terms | application conclusion does not unify with target | 4 | 4 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:48 · Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 · error: 1669: application conclusion does not unify with target |
| 95 | terms | partial non-definition | 4 | 4 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:361 · Lean.Lsp.instToJsonDocumentSymbol · unsupported: partial non-definition |
| 96 | olean | Mathlib.Tactic.GRewrite.grewriteSeq | 3 | 3 | 0 | 0 | 3 | Mathlib.Analysis.Calculus.TangentCone.Basic:91 · tangentConeAt_closure · unsupported: Mathlib.Tactic.GRewrite.grewriteSeq<br>Mathlib.Dynamics.Ergodic.MeasurePreserving:197 · measure_symmDiff_preimage_iterate_le · unsupported: Mathlib.Tactic.GRewrite.grewriteSeq<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:82 · mul_padicValNat_le · unsupported: Mathlib.Tactic.GRewrite.grewriteSeq |
| 97 | terms | no applicable extensionality theorem | 3 | 3 | 0 | 0 | 3 | Mathlib.Algebra.Order.Module.PositiveLinearMap:139 · toLinearMap_injective · error: 5385: no applicable extensionality theorem<br>Mathlib.Order.OmegaCompletePartialOrder:131 · map_id · error: 4002: no applicable extensionality theorem<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:159 · comp_zero · error: 6124: no applicable extensionality theorem |
| 98 | olean | runtime: simproc: Nat.reduceDvd | 3 | 3 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceDvd<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:534 · Nat.log_ne_padicValNat_succ · unsupported: simproc: Nat.reduceDvd |
| 99 | tactics | Lean.Parser.Tactic.symm | 3 | 3 | 0 | 0 | 2 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:393 · msymm_one · unsupported: Lean.Parser.Tactic.symm<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:321 · hsymm_one · unsupported: Lean.Parser.Tactic.symm |
| 100 | terms | did not find an equation for the variable | 3 | 3 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:220 · mod_mod_eq_mod_mod_of_dvd · error: 7924: did not find an equation for the variable<br>Init.Data.Nat.Div.Lemmas:228 · mod_mod_eq_mod_mod_mod_of_dvd · error: 8437: did not find an equation for the variable |
| 101 | olean | runtime: 0.MacroMethods.expandMacro? | 3 | 3 | 0 | 0 | 1 | Lean.Attributes:121 · getAttrParamOptPrio · unsupported: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? |
| 102 | olean | runtime: lean_string_isempty | 3 | 3 | 0 | 0 | 1 | Init.Omega.LinearCombo:52 · Lean.Omega.LinearCombo.instToString · unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| 103 | olean | unhandled syntax or residual goals: _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ | 3 | 3 | 0 | 0 | 1 | Mathlib.Basic.Finite.Prod:167 · infinite_prod · unsupported: unhandled syntax or residual goals: _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ |
| 104 | tactics | Lean.Parser.Tactic.as_aux_lemma | 3 | 3 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:281 · subtypeEquiv_symm · unsupported: Lean.Parser.Tactic.as_aux_lemma |
| 105 | terms | failed to synthesize instance: SeparatelyContinuousMul | 3 | 3 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:309 · comap_mulLeft_nhdsGT_zero · error: 0: failed to synthesize instance: SeparatelyContinuousMul |
| 106 | terms | rcases target type | 3 | 3 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:82 · mem_closure_of_nonempty_tangentConeAt · unsupported: rcases target type |
| 107 | commands | attribute app_unexpander | 2 | 2 | 0 | 0 | 2 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: attribute app_unexpander<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: attribute app_unexpander |
| 108 | commands | Lean.Parser.Command.elab | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:150 · Mathlib.Tactic.CategoryTheory.ToApp.«termTo_app_of%_» · unsupported: Lean.Parser.Command.elab |
| 109 | commands | local Lean.Parser.Command.universe | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:95 · toNatTrans_congr · unsupported: local Lean.Parser.Command.universe |
| 110 | olean | Mathlib.Tactic.GCongr.gcongr | 2 | 2 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:179 · UniqueDiffWithinAt.accPt · unsupported: Mathlib.Tactic.GCongr.gcongr |
| 111 | olean | Mathlib.Tactic.filterUpwards | 2 | 2 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:142 · measure_iInter_of_ae_monotone · unsupported: Mathlib.Tactic.filterUpwards |
| 112 | olean | Mathlib.Tactic.setTactic | 2 | 2 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:320 · Indep.closure_eq_setOfPred_isBasis_insert · unsupported: Mathlib.Tactic.setTactic |
| 113 | tactics | unhandled syntax or residual goals | 2 | 2 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:51 · lt_div_iff_mul_lt · unsupported: unhandled syntax or residual goals: Lean.Parser.Tactic.Conv.conv |
| 114 | terms | failed to synthesize instance: Top | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:382 · toSetoid_top · error: 0: failed to synthesize instance: Top |
| 115 | terms | rwa rewritten local identity | 2 | 2 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:229 · irreducible_aux · unsupported: rwa rewritten local identity |
| 116 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · error: 11504: unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom |
| 117 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · error: 11013: unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup |
| 118 | commands | attribute app_delab | 1 | 1 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:103 · delabCondApplied · unsupported: attribute app_delab |
| 119 | commands | attribute unification_hint._@.Init.Hints._hyg.2 | 1 | 1 | 0 | 0 | 1 | Init.Hints:14 · hint._@.Init.Hints.1215944719._hygCtx._hyg.3 · unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| 120 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 121 | olean | Mathlib.Tactic.casesM | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:176 · Sum.instLawfulFunctor_mathlib · unsupported: Mathlib.Tactic.casesM |
| 122 | olean | _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ | 1 | 1 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:223 · exists_of_closure_ssubset · unsupported: _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ |
| 123 | olean | runtime: simproc: Int.reduceAbs | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: simproc: Int.reduceAbs |
| 124 | olean | unhandled syntax or residual goals: Mathlib.Tactic.convert | 1 | 1 | 0 | 0 | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving:121 · comp_left_iff · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.convert |
| 125 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 126 | terms | change at | 1 | 1 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:280 · comap_cond · unsupported: change at |
| 127 | terms | failed to synthesize instance: IsTopologicalRing | 1 | 1 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:305 · IsStrictOrderedRing.toIsTopologicalDivisionRing · error: 0: failed to synthesize instance: IsTopologicalRing |
| 128 | terms | failed to synthesize instance: Lean.ToJson | 1 | 1 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:372 · Lean.Lsp.instToJsonDocumentSymbolResult · error: 0: failed to synthesize instance: Lean.ToJson |
| 129 | terms | fields missing: map_const, id_map | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:179 · Sum.instLawfulMonad_mathlib · error: 5670: fields missing: map_const, id_map |
| 130 | terms | function expected | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:214 · CommApplicative.commutative_map · error: 0: function expected |
| 131 | terms | generalize at hypotheses | 1 | 1 | 0 | 0 | 1 | Init.Data.Iterators.Consumers.Monadic.Access:49 · IterM.not_isPlausibleNthOutputStep_yield · unsupported: generalize at hypotheses |
| 132 | terms | obtain named hypothesis | 1 | 1 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:792 · ωSup_iterate_le_fixedPoint · unsupported: obtain named hypothesis |
| 133 | terms | unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq | 1 | 1 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · error: 44324: unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq |
| 134 | to_additive | to_additive nested reorder or unfolding | 1 | 1 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:591 · AddCon.instNSMulQuotientNat · unsupported: to_additive nested reorder or unfolding |
| 135 | terms | Lean.guardMsgsCmd | 0 | 0 | 0 | 0 | 3 | Mathlib.Probability.ConditionalProbability:99 · (unnamed command) · unsupported: Lean.guardMsgsCmd<br>Mathlib.Probability.ConditionalProbability:116 · (unnamed command) · unsupported: Lean.guardMsgsCmd<br>Mathlib.Probability.ConditionalProbability:119 · (unnamed command) · unsupported: Lean.guardMsgsCmd |
| 136 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 137 | tactics | Lean.Parser.Tactic.nativeDecide | 0 | 0 | 0 | 0 | 2 | Lean.Data.Lsp.LanguageFeatures:470 · (unnamed command) · unsupported: Lean.Parser.Tactic.nativeDecide<br>Lean.Data.Lsp.LanguageFeatures:501 · (unnamed command) · unsupported: Lean.Parser.Tactic.nativeDecide |
| 138 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:733 · (unnamed command) · error: 34343: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 33 | elabRecall? | unsupported: attribute builtin_command_elab | 2 |
| Mathlib.Tactic.DefEqAbuse | 75 | visitTraceNodesM | unsupported: recursion that is not structural | 7 |
| Mathlib.Order.OmegaCompletePartialOrder | 84 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 45 | schroeder_bernstein_of_rel | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 9 |
| Lean.Compiler.LCNF.Renaming | 35 | FunDecl.applyRenaming | unsupported: mutual declaration modifiers | 7 |
| Mathlib.SetTheory.Cardinal.Subfield | 33 | Operands | unsupported: constructor form of a value pattern | 20 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 137 | neg | unsupported: simproc: Int.reduceAbs | 1 |
| Std.Data.HashSet.RawDecidableEquiv | — | — | complete match | — |
| Init.Data.Queue | — | — | complete match | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 63 | range_diagonal | error: 2056: simp made no progress | 2 |
| Mathlib.Geometry.Convex.Cone.Pointed | 123 | PointedCone.ext_iff | unsupported: ext generator | 1 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | — | — | complete match | — |
| Mathlib.Dynamics.FixedPoints.Defs | — | — | complete match | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 48 | toCatExpr | unsupported: recursion that is not structural | 15 |
| Mathlib.Analysis.Analytic.Composition | 107 | applyComposition_ones | unsupported: obtain without a single inferred value | 2 |
| Mathlib.Util.DelabNonCanonical | 30 | delabCheckingCanonical | unsupported: Lean.Parser.Term.quot | 6 |
| Mathlib.Util.Tactic | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Arith.Linear | — | — | complete match | — |
| Mathlib.Logic.Equiv.Basic | 96 | Perm.subtypeCongr.trans | unsupported: Lean.Parser.Tactic.grind | 15 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | — | — | complete match | — |
| Mathlib.GroupTheory.Congruence.Defs | 117 | toSetoid_injective | unsupported: file runtime: compiled command added a different declaration set | 4 |
| Init.Data.Iterators.Consumers.Monadic.Access | 49 | IterM.not_isPlausibleNthOutputStep_yield | unsupported: generalize at hypotheses | 1 |
| Lean.Meta.Tactic.Grind.VarRename | — | — | complete match | — |
| Lean.ResolveName | 164 | resolveOpenDecls | error: 0: unknown constant | 36 |
| Std.Time.Date.Unit.Weekday | 101 | toOrdinal.inj | unsupported: contradiction search for empty types and disequalities | 17 |
| Mathlib.Probability.ConditionalProbability | 93 | condUnexpander | unsupported: attribute app_unexpander | 1 |
| Mathlib.Lean.Meta | 28 | existsi | unsupported: Lean.Parser.Tactic.quot | 5 |
| Mathlib.Basic.Nonempty | — | — | complete match | — |
| Mathlib.FieldTheory.Fixed | 133 | linearIndependent_smul_of_linearIndependent | unsupported: simproc: ExistsAndEq.existsAndEq | 5 |
| Init.Data.Order.PackageFactories | 512 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Topology.Algebra.Order.Field | 47 | Filter.Tendsto.pos_mul_atTop | unsupported: ordered simp recursor or projection | 1 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 121 | comp_left_iff | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.convert | 1 |
| Mathlib.Data.Rat.BigOperators | 24 | cast_list_sum | unsupported: attribute norm_cast | 1 |
| Mathlib.MeasureTheory.Measure.OpenPos | 113 | eqOn_open_of_ae_eq | unsupported: typed rcases pattern | 10 |
| Mathlib.Algebra.Group.WithOne.Map | — | — | no failing command observed | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 95 | esymm_pair_one | unsupported: ordered simp recursor or projection | 1 |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 82 | mem_closure_of_nonempty_tangentConeAt | unsupported: rcases target type | 3 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 97 | bucket_updateBucket | unsupported: simproc: UInt64.reduceToNat | 30 |
| Mathlib.Control.Basic | 78 | fish_pure | unsupported: simp expression metavariable scope | 2 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 58 | eq_zero_iff | unsupported: simproc: Nat.reduceDvd | 2 |
| Std.Data.TreeSet.Raw | — | — | no failing command observed | — |
| Init.Data.Nat.Div.Lemmas | 51 | lt_div_iff_mul_lt | unsupported: unhandled syntax or residual goals: Lean.Parser.Tactic.Conv.conv | 2 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 29 | go_Inv_of_Inv | unsupported: mixed mutual declarations | 5 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 39 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Init.Data.Range.Polymorphic.Stream | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Order | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 48 | Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 | error: 1669: application conclusion does not unify with target | 4 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 21 | map_isUnit_iff | unsupported: open native tactic target | 5 |
| Init.Hints | 14 | hint._@.Init.Hints.1215944719._hygCtx._hyg.3 | unsupported: attribute unification_hint._@.Init.Hints._hyg.2 | 1 |
| Init.Data.String.Hashable | — | — | complete match | — |
| Init.Grind.Homo.UInt8 | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 28 | ExtractTarget | unsupported: universe metavariable generalization | 34 |
| Init.Data.Nat.Control | 40 | forRevM | unsupported: file runtime: declaration mismatch: _private.Init.Data.Nat.Control.0.Nat.forM.loop._proof_3 | 7 |
| Lean.Data.Lsp.LanguageFeatures | 361 | Lean.Lsp.instToJsonDocumentSymbol | unsupported: partial non-definition | 4 |
| Lean.Attributes | 121 | getAttrParamOptPrio | unsupported: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? | 3 |
| Mathlib.RingTheory.Ideal.Lattice | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 55 | go_get_aux | unsupported: non-unary well-founded measure | 11 |
| Init.Omega.LinearCombo | 52 | Lean.Omega.LinearCombo.instToString | unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty | 3 |
| Mathlib.LinearAlgebra.Orientation | 115 | Orientation.map_of_isEmpty | error: 3984: invalid target | 2 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | — | — | complete match | — |
| Mathlib.Control.Traversable.Basic | 120 | ApplicativeTransformation.ext_iff | unsupported: ext generator | 1 |
| Std.Sat.AIG.CachedGates | — | — | complete match | — |
| Mathlib.Combinatorics.Matroid.Closure | 103 | IsFlat.iInter | unsupported: compiled tactic extern: pow | 49 |
| Std.Time.Time.HourMarker | — | — | no failing command observed | — |
| Init.Data.Array.MinMax | 81 | _root_.List.min_toArray | unsupported: dependent cases or local let generalization | 9 |
| Std.Do.SPred.SPred | 41 | Std.Do.SPred.ext_nil_iff | unsupported: ext generator | 1 |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.clear! | 16 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 103 | GroupTopology.instBot | unsupported: Mathlib.Meta.FunProp.funPropTacStx | 8 |
| Mathlib.Basic.Finite.Prod | 167 | infinite_prod | unsupported: unhandled syntax or residual goals: _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ | 3 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 87 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.Probability.UniformOn | 81 | uniformOn_univ | unsupported: postponed elaboration | 2 |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | — | — | no failing command observed | — |
| Mathlib.Data.List.Forall2 | 33 | List.forall₂_iff | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 |
| Lean.Data.Iterators.Producers | — | — | no failing command observed | — |
| Mathlib.Logic.Function.CompTypeclasses | — | — | no failing command observed | — |
| Mathlib.Lean.Expr.ExtraRecognizers | — | — | no failing command observed | — |

## Crashes, timeouts and measurement failures

0 crashes; 0 timeouts (900 s per file, including the reference check); 0 protocol errors; 0 oracle/harness errors. Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison contribute no matches; their built private-module constant counts stay in the denominator.

## Files stopped by the time limit

The limit is the same for all files: 900 s. The first compiled tactic of a file also starts the runtime inside this limit. These files were not verified; they are not failures of the elaborator.

None.

## Files above 2 GB

Peak resident memory of the strict driver, without the Lean reference. Seconds cover the whole measurement of the file on a loaded machine and are not a benchmark.

| Module | Peak MB | Seconds |
| --- | --- | --- |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 5904 | 54 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 5564 | 33 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 5085 | 28 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 5029 | 25 |
| Mathlib.MeasureTheory.Measure.Continuity | 4954 | 21 |
| Mathlib.Combinatorics.Matroid.Closure | 4580 | 33 |
| Mathlib.Topology.Algebra.Order.Field | 4268 | 24 |
| Mathlib.Basic.Finite.Prod | 4053 | 18 |
| Mathlib.Order.OmegaCompletePartialOrder | 3816 | 28 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 3557 | 14 |
| Mathlib.GroupTheory.Congruence.Defs | 3006 | 17 |
| Mathlib.Analysis.Analytic.Composition | 2500 | 18 |
| Mathlib.Control.Traversable.Basic | 2410 | 12 |

## Complete files

Std.Data.HashSet.RawDecidableEquiv, Init.Data.Queue, Mathlib.CategoryTheory.ObjectProperty.ContainsZero, Mathlib.Dynamics.FixedPoints.Defs, Mathlib.Util.Tactic, Lean.Meta.Tactic.Grind.Arith.Linear, Mathlib.CategoryTheory.ConcreteCategory.Bundled, Lean.Meta.Tactic.Grind.VarRename, Mathlib.Basic.Nonempty, Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Lean.Meta.Tactic.Grind.Order, Init.Data.String.Hashable, Init.Grind.Homo.UInt8, Mathlib.RingTheory.Ideal.Lattice, Mathlib.FieldTheory.IntermediateField.Algebraic, Std.Sat.AIG.CachedGates

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 7 | Mathlib.Order.OmegaCompletePartialOrder: OmegaCompletePartialOrder.ContinuousHom.id_comp |
| commands | depends on failed declaration (upstream not resolved) | 295 | Mathlib.Tactic.DefEqAbuse: depends on failed Lean.MessageData.visitTraceNodesM |
| meta | alternate body: dependency outside reference set (oracle guard) | 40 | Mathlib.LinearAlgebra.Matrix.Diagonal: unavailable local dependency or sorry: _private.Mathlib.LinearAlgebra.Matrix.Diagonal.0.Matrix.ker_diagonal_toLin'._simp_1_1 |
| tactics | unsolved goals | 17 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unsolved goals |
| instances | stuck coercion | 15 | Mathlib.Logic.Equiv.Basic: stuck coercion: nonconstant |
| olean | runtime: Lean.Parser.Tactic.omega | 13 | Mathlib.Analysis.Analytic.Composition: Lean.Parser.Tactic.omega |
| olean | runtime: registered term elaborator | 13 | Mathlib.Order.OmegaCompletePartialOrder: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| commands | attribute norm_cast | 11 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| commands | declaration metadata differs | 11 | Lean.Data.Lsp.LanguageFeatures: declaration metadata differs |
| olean | Mathlib.Tactic.convert | 10 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| inductive | ordered simp recursor or projection | 9 | Mathlib.Topology.Algebra.Order.Field: ordered simp recursor or projection |
| match | error | 8 | Mathlib.GroupTheory.Congruence.Defs: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch |
| terms | ext generator | 7 | Mathlib.Order.OmegaCompletePartialOrder: ext generator |
| terms | unavailable field | 7 | Mathlib.Order.OmegaCompletePartialOrder: unavailable field: OmegaCompletePartialOrder.ContinuousHom.ωScottContinuous |
| instances | stuck instance | 6 | Std.WP.Assertion: stuck instance: Std.WP.Assertion.NondetFun |
| olean | runtime: Lean.Parser.Tactic.grind | 6 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| tactics | simp made no progress | 6 | Mathlib.LinearAlgebra.Matrix.Diagonal: simp made no progress |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| match | predicate matcher discriminant order | 5 | Mathlib.Data.List.Forall2: predicate matcher discriminant order |
| terms | Lean.modCast | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| terms | equation proof requires cases | 5 | Std.Data.DHashMap.Internal.Model: equation proof requires cases |
| terms | obtain without a single inferred value | 5 | Mathlib.Analysis.Analytic.Composition: obtain without a single inferred value |
| tactics | simp expression metavariable scope | 4 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: simp expression metavariable scope |
| terms | failed to synthesize instance: SupSet | 4 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: SupSet |
| terms | invalid target | 4 | Mathlib.LinearAlgebra.Orientation: invalid target |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| conv | Lean.Parser.Tactic.Conv.conv | 3 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.Conv.conv |
| meta | postponed elaboration | 3 | Init.Data.Array.MinMax: postponed elaboration |
| olean | runtime: simproc: ExistsAndEq.existsAndEq | 3 | Mathlib.SetTheory.Cardinal.SchroederBernstein: simproc: ExistsAndEq.existsAndEq |
| terms | did not find an equation for the variable | 3 | Init.Data.Nat.Div.Lemmas: did not find an equation for the variable |
| terms | failed to synthesize instance: Max | 3 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Max |
| terms | instance key function telescope | 3 | Mathlib.Analysis.Analytic.Composition: instance key function telescope |
| terms | no coercion to function or sort | 3 | Mathlib.Order.OmegaCompletePartialOrder: no coercion to function or sort |
| commands | attribute app_unexpander | 2 | Mathlib.Geometry.Convex.Cone.Pointed: attribute app_unexpander |
| commands | attribute builtin_command_elab | 2 | Lean.Elab.Recall: attribute builtin_command_elab |
| commands | expected unhygienic identifier | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: expected unhygienic identifier |
| inductive | nested inductive predicate recursive call | 2 | Mathlib.Data.List.Forall2: nested inductive predicate recursive call |
| match | Lean.Parser.Tactic.match | 2 | Mathlib.Analysis.Analytic.Composition: Lean.Parser.Tactic.match |
| match | non-unary well-founded measure | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: non-unary well-founded measure |
| match | recursion that is not structural | 2 | Mathlib.Tactic.DefEqAbuse: recursion that is not structural |
| olean | Aesop.Frontend.Parser.aesopTactic | 2 | Mathlib.Order.OmegaCompletePartialOrder: Aesop.Frontend.Parser.aesopTactic |
| olean | Batteries.Tactic.exacts | 2 | Mathlib.MeasureTheory.Measure.Continuity: Batteries.Tactic.exacts |
| olean | Batteries.Tactic.tacticTrans___ | 2 | Mathlib.Order.OmegaCompletePartialOrder: Batteries.Tactic.tacticTrans___ |
| olean | Mathlib.Tactic.Contrapose.contrapose | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.Contrapose.contrapose |
| olean | Mathlib.Tactic.GRewrite.grewriteSeq | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GRewrite.grewriteSeq |
| tactics | Lean.Parser.Tactic.as_aux_lemma | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.as_aux_lemma |
| tactics | Lean.Parser.Tactic.symm | 2 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: Lean.Parser.Tactic.symm |
| tactics | could not assign tactic goal | 2 | Mathlib.Analysis.Analytic.Composition: could not assign tactic goal |
| terms | contradiction search for empty types and disequalities | 2 | Std.Time.Date.Unit.Weekday: contradiction search for empty types and disequalities |
| terms | dependent cases or local let generalization | 2 | Init.Data.Array.MinMax: dependent cases or local let generalization |
| terms | failed to synthesize instance: ContinuousMul | 2 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: ContinuousMul |
| terms | failed to synthesize instance: Min | 2 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Min |
| terms | failed to synthesize instance: Monoid | 2 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Monoid |
| terms | failed to synthesize instance: OmegaCompletePartialOrder | 2 | Mathlib.Order.OmegaCompletePartialOrder: failed to synthesize instance: OmegaCompletePartialOrder |
| terms | indexed rcases | 2 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | the expected type of a dotted identifier is not of the form C ... | 2 | Lean.ResolveName: the expected type of a dotted identifier is not of the form C ... |
| terms | unknown identifier | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unknown identifier: push_cast |
| to_additive | to_additive nested declaration | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested declaration |
| to_additive | to_additive shared proof | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive shared proof |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute app_delab | 1 | Mathlib.Probability.ConditionalProbability: attribute app_delab |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| commands | set_option backward.defeqAttrib.useBackward | 1 | Mathlib.Analysis.Analytic.Composition: set_option backward.defeqAttrib.useBackward |
| inductive | constructor form of a value pattern | 1 | Mathlib.SetTheory.Cardinal.Subfield: constructor form of a value pattern |
| match | ext matching open target | 1 | Mathlib.Order.OmegaCompletePartialOrder: ext matching open target |
| match | file runtime | 1 | Init.Data.Nat.Control: file runtime: declaration mismatch: _private.Init.Data.Nat.Control.0.Nat.forM.loop._proof_3 |
| match | local recursion captures a let declaration | 1 | Lean.ResolveName: local recursion captures a let declaration |
| match | local recursion termination hint | 1 | Init.Data.Nat.Power2.Basic: local recursion termination hint |
| match | local recursive binder result type | 1 | Mathlib.Lean.Meta: local recursive binder result type |
| match | type mismatch | 1 | Mathlib.Order.OmegaCompletePartialOrder: type mismatch |
| meta | abstracting a proof with metavariables | 1 | Mathlib.Logic.Equiv.Basic: abstracting a proof with metavariables |
| meta | unassigned declaration metavariable | 1 | Mathlib.Topology.Algebra.Order.Field: unassigned declaration metavariable |
| meta | universe metavariable generalization | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract: universe metavariable generalization |
| olean | Mathlib.Tactic.Abel.abelNF | 1 | Mathlib.Geometry.Convex.Cone.Pointed: Mathlib.Tactic.Abel.abelNF |
| olean | Mathlib.Tactic.GCongr.gcongr | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GCongr.gcongr |
| olean | Mathlib.Tactic.Ring.ring1 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.Ring.ring1 |
| olean | Mathlib.Tactic.filterUpwards | 1 | Mathlib.MeasureTheory.Measure.Continuity: Mathlib.Tactic.filterUpwards |
| olean | Mathlib.Tactic.introv | 1 | Mathlib.Order.OmegaCompletePartialOrder: Mathlib.Tactic.introv |
| olean | Mathlib.Tactic.lift | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.lift |
| olean | Mathlib.Tactic.setTactic | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.setTactic |
| olean | runtime: 0.MacroMethods.expandMacro? | 1 | Lean.Attributes: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? |
| olean | runtime: simproc: Int.reduceAbs | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceAbs |
| olean | runtime: simproc: Nat.reduceDvd | 1 | Mathlib.NumberTheory.Padics.PadicVal.Defs: simproc: Nat.reduceDvd |
| olean | runtime: simproc: UInt64.reduceToNat | 1 | Std.Data.DHashMap.Internal.Model: simproc: UInt64.reduceToNat |
| olean | unavailable local dependency or sorry: _private.Mathlib.Tactic.DefEqAbuse.0.Mathlib.Tactic.DefEqAbuse.reportDefEqAbuse.match_1 | 1 | Mathlib.Tactic.DefEqAbuse: unavailable local dependency or sorry: _private.Mathlib.Tactic.DefEqAbuse.0.Mathlib.Tactic.DefEqAbuse.reportDefEqAbuse.match_1 |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.clear! | 1 | Mathlib.MeasureTheory.Measure.Continuity: unhandled syntax or residual goals: Mathlib.Tactic.clear! |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.convert | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving: unhandled syntax or residual goals: Mathlib.Tactic.convert |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein: unhandled syntax or residual goals: Mathlib.Tactic.setTactic |
| olean | unhandled syntax or residual goals: _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ | 1 | Mathlib.Basic.Finite.Prod: unhandled syntax or residual goals: _private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__ |
| tactics | Lean.Parser.Tactic.lia | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.lia |
| tactics | Lean.Parser.Tactic.normCast0 | 1 | Mathlib.LinearAlgebra.Orientation: Lean.Parser.Tactic.normCast0 |
| tactics | Lean.Parser.Tactic.quot | 1 | Mathlib.Lean.Meta: Lean.Parser.Tactic.quot |
| tactics | Lean.Parser.Tactic.simpaUsingBang | 1 | Mathlib.Topology.Algebra.Order.Field: Lean.Parser.Tactic.simpaUsingBang |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | open native tactic target | 1 | Mathlib.GroupTheory.MonoidLocalization.Divisibility: open native tactic target |
| tactics | simp configuration | 1 | Init.Data.Nat.Power2.Basic: simp configuration: arith |
| tactics | unhandled syntax or residual goals | 1 | Init.Data.Nat.Div.Lemmas: unhandled syntax or residual goals: Lean.Parser.Tactic.Conv.conv |
| terms | Lean.Parser.Term.quot | 1 | Mathlib.Util.DelabNonCanonical: Lean.Parser.Term.quot |
| terms | Mathlib.Meta.FunProp.funPropTacStx | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Meta.FunProp.funPropTacStx |
| terms | ambiguous or unresolved quoted declaration | 1 | Mathlib.Tactic.CategoryTheory.ToApp: ambiguous or unresolved quoted declaration |
| terms | delta or unfold at | 1 | Mathlib.Geometry.Convex.Cone.Pointed: delta or unfold at |
| terms | failed to synthesize instance: Bot | 1 | Mathlib.Topology.Algebra.Group.GroupTopology: failed to synthesize instance: Bot |
| terms | failed to synthesize instance: Fintype | 1 | Mathlib.FieldTheory.Fixed: failed to synthesize instance: Fintype |
| terms | failed to synthesize instance: IsTopologicalRing | 1 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: IsTopologicalRing |
| terms | failed to synthesize instance: SeparatelyContinuousMul | 1 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: SeparatelyContinuousMul |
| terms | field receiver has no type namespace | 1 | Mathlib.Combinatorics.Matroid.Closure: field receiver has no type namespace |
| terms | function expected | 1 | Mathlib.Control.Basic: function expected |
| terms | generalize at hypotheses | 1 | Init.Data.Iterators.Consumers.Monadic.Access: generalize at hypotheses |
| terms | generalized field receiver type | 1 | Mathlib.Order.OmegaCompletePartialOrder: generalized field receiver type |
| terms | instance synthesis failed | 1 | Mathlib.FieldTheory.Fixed: instance synthesis failed |
| terms | invalid projection | 1 | Mathlib.GroupTheory.Congruence.Defs: invalid projection |
| terms | nested trailing rcases alternatives | 1 | Mathlib.Topology.Algebra.Order.Field: nested trailing rcases alternatives |
| terms | obtain named hypothesis | 1 | Mathlib.Order.OmegaCompletePartialOrder: obtain named hypothesis |
| terms | rcases target type | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: rcases target type |
| terms | rwa rewritten local identity | 1 | Mathlib.FieldTheory.Fixed: rwa rewritten local identity |
| terms | typed rcases pattern | 1 | Mathlib.MeasureTheory.Measure.OpenPos: typed rcases pattern |
| terms | unknown constant | 1 | Lean.ResolveName: unknown constant |
| terms | unknown free variable | 1 | Mathlib.Logic.Equiv.Basic: unknown free variable |
| terms | wildcard alternative with variables | 1 | Mathlib.FieldTheory.Fixed: wildcard alternative with variables |
| terms | with_reducible rfl through implicit lambdas | 1 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: with_reducible rfl through implicit lambdas |
| to_additive | to_additive nested reorder or unfolding | 1 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested reorder or unfolding |

1,417 reference declarations were not reached; 0 were unverified because a comparison did not finish. 51 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 2 / 11 | no | ok | — |
| Mathlib.Tactic.DefEqAbuse | 35 / 72 | no | ok | unexpected declaration |
| Mathlib.Order.OmegaCompletePartialOrder | 128 / 263 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 1 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 5 / 12 | no | ok | unsupported: mutual declaration modifiers |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: depends on failed Subfield.rangeOfWType |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 43 / 114 | no | ok | unsupported: depends on failed padicValRat.min_le_padicValRat_add |
| Std.Data.HashSet.RawDecidableEquiv | 2 / 2 | yes | ok | — |
| Init.Data.Queue | 30 / 30 | yes | ok | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 4 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 81 / 142 | no | ok | unsupported: depends on failed ConvexCone.toPointedCone |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 22 / 22 | yes | ok | — |
| Mathlib.Dynamics.FixedPoints.Defs | 9 / 9 | yes | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 2 / 22 | no | ok | unsupported: local Lean.Parser.Command.universe |
| Mathlib.Analysis.Analytic.Composition | 29 / 150 | no | ok | unsupported: depends on failed AnalyticWithinAt.comp |
| Mathlib.Util.DelabNonCanonical | 3 / 9 | no | ok | — |
| Mathlib.Util.Tactic | 5 / 5 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Arith.Linear | 15 / 15 | yes | ok | — |
| Mathlib.Logic.Equiv.Basic | 169 / 357 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Nat.Power2.Basic | 6 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 22 / 22 | yes | ok | — |
| Mathlib.GroupTheory.Congruence.Defs | 182 / 434 | no | ok | unsupported: file runtime: compiled command added a different declaration set |
| Init.Data.Iterators.Consumers.Monadic.Access | 30 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 26 / 26 | yes | ok | — |
| Lean.ResolveName | 68 / 122 | no | ok | unexpected declaration |
| Std.Time.Date.Unit.Weekday | 78 / 96 | no | ok | unsupported: depends on failed Std.Time.Weekday.toOrdinal.inj |
| Mathlib.Probability.ConditionalProbability | 32 / 52 | no | ok | unsupported: Lean.guardMsgsCmd |
| Mathlib.Lean.Meta | 6 / 15 | no | ok | — |
| Mathlib.Basic.Nonempty | 69 / 69 | yes | ok | — |
| Mathlib.FieldTheory.Fixed | 53 / 80 | no | ok | error: 0: failed to synthesize instance: Semiring |
| Init.Data.Order.PackageFactories | 269 / 280 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Topology.Algebra.Order.Field | 15 / 50 | no | ok | unsupported: depends on failed Filter.Tendsto.div_atTop |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 41 / 50 | no | ok | unsupported: Mathlib.Tactic.GRewrite.grewriteSeq |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 41 / 53 | no | ok | unsupported: Mathlib.Tactic.Contrapose.contrapose |
| Mathlib.Algebra.Group.WithOne.Map | 17 / 26 | no | ok | unexpected declaration |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 72 / 98 | no | ok | unsupported: ordered simp recursor or projection |
| Std.WP.Assertion | 30 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 27 / 56 | no | ok | unsupported: depends on failed uniqueDiffWithinAt_closure |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 130 / 251 | no | ok | unexpected declaration |
| Mathlib.Control.Basic | 54 / 62 | no | ok | unsupported: Mathlib.Tactic.casesM |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 7 / 10 | no | ok | — |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 26 / 68 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0 / 5 | no | ok | unsupported: mixed mutual declarations |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 1 / 14 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Range.Polymorphic.Stream | 9 / 9 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Order | 10 / 10 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 4 / 8 | no | ok | error: 1669: application conclusion does not unify with target |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 0 / 10 | no | ok | — |
| Init.Hints | 0 / 1 | no | ok | unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| Init.Data.String.Hashable | 9 / 9 | yes | ok | — |
| Init.Grind.Homo.UInt8 | 3 / 3 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 0 / 34 | no | ok | unsupported: depends on failed Std.Tactic.BVDecide.BVExpr.bitblast.ExtractTarget |
| Init.Data.Nat.Control | 3 / 41 | no | ok | unexpected declaration |
| Lean.Data.Lsp.LanguageFeatures | 1887 / 1898 | no | ok | unsupported: partial non-definition |
| Lean.Attributes | 281 / 293 | no | ok | — |
| Mathlib.RingTheory.Ideal.Lattice | 19 / 19 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 5 / 16 | no | ok | — |
| Init.Omega.LinearCombo | 63 / 81 | no | ok | unexpected declaration |
| Mathlib.LinearAlgebra.Orientation | 48 / 72 | no | ok | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 35 / 35 | yes | ok | — |
| Mathlib.Control.Traversable.Basic | 66 / 74 | no | ok | — |
| Std.Sat.AIG.CachedGates | 10 / 10 | yes | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 41 / 293 | no | ok | unsupported: compiled tactic extern: pow |
| Std.Time.Time.HourMarker | 41 / 43 | no | ok | — |
| Init.Data.Array.MinMax | 18 / 89 | no | ok | unexpected declaration |
| Std.Do.SPred.SPred | 80 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | unsupported: depends on failed MeasureTheory.measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 76 / 140 | no | ok | unexpected declaration |
| Mathlib.Basic.Finite.Prod | 35 / 42 | no | ok | unsupported: Mathlib.Tactic.Contrapose.contrapose |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 55 / 77 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.Probability.UniformOn | 25 / 36 | no | ok | unsupported: Mathlib.Tactic.lift |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 33 / 36 | no | ok | — |
| Mathlib.Data.List.Forall2 | 68 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 18 / 20 | no | ok | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | unexpected declaration |

## Reproduce

Frontend base: `70e3a886ec667d838015a42430afd10246b1032b`. Lean: Lean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `5fa71f4865f86ab6f9730ef4a6e5b5c9b14b17ddac3f52e5bfe982896e3544d6`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 70e3a886ec667d838015a42430afd10246b1032b --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
