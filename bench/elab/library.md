# Strict library survey

**4,509 / 6,979 declarations matched (64.6%); 13 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

**Median strict share per file: 53.5%** across 77 nonempty files. **Without the largest file: 2,691 / 5,081 (53.0%)** across the other 79 files. Largest by Lean declaration count: `Lean.Data.Lsp.LanguageFeatures` (1,898). Empty files have no per-file share; nonempty files with no verified matches count as zero.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 408 | 61.5% | 4 | 0 | 0 |
| Std | 12 | 593 | 320 | 54.0% | 2 | 8 | 0 |
| Lean | 10 | 2387 | 2224 | 93.2% | 3 | 1 | 0 |
| Mathlib | 45 | 3336 | 1557 | 46.7% | 4 | 25 | 8 |
| Init + Std | 25 | 1256 | 728 | 58.0% | 6 | 8 | 0 |
| All | 80 | 6979 | 4509 | 64.6% | 13 | 34 | 8 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 2,405; same term, other binder names: 2,104; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 0; same type and the kernel accepts the value: 45; different type: 34; unsupported: 682; error: 112; not reached: 1,597.

Previous frozen run (926c454): 2,487 matches, 84 structural type differences and 3,188 not reached. Change on 12cbd7b: +2,022 matches, -50 structural type differences, -1,591 not reached. The runs up to 90d6d05 elaborated the Mathlib references with Lean's default options and a limit of 120 s per file; later runs use the options of Mathlib's lakefile.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 8 |
| b: definitionally equal type | 26 |
| c: depends on failed declaration | 0 |
| unchecked type comparison | 0 |

Alarm outcomes: different signature: 1; ill-typed: 2; unequal: 5. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

**a: kernel type alarm**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.ContinuousHom.id_comp | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.piCongrSet._proof_1 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.piCongrSet._proof_2 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.piCongrSet._proof_3 | ill-typed | (kernel) function expected |
| Mathlib.Logic.Equiv.Basic | Equiv.piCongrSet._proof_4 | ill-typed | (kernel) function expected |
| Mathlib.Logic.Equiv.Basic | Equiv.piCongrSet._proof_5 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSigmaSubtype._proof_4 | unequal | — |
| Mathlib.Lean.Expr.ExtraRecognizers | _private.Mathlib.Lean.Expr.ExtraRecognizers.0.Lean.Expr.coeTypeSet?._sparseCasesOn_1 | different signature | universe arity: candidate 2, reference 1 |

**b: definitionally equal type**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.injEq | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.injEq | equal | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | Matrix.diagonal_comp_single | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.natEquivNatSumPUnit | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.natSumPUnitEquivNat | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.ofFiberEquiv | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.ofFiberEquiv_map | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeCongr | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_3 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_4 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_5 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedPoints.minpoly.eval₂' | equal | — |
| Mathlib.FieldTheory.Fixed | FixedPoints.minpoly.of_eval₂ | equal | — |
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

**2,172 unique declarations attributed to 423 observed roots.** 2,167 come from failed commands, 5 from dependent kernel terms, and 0 from source left unvisited after a terminal stop. 253 other nonmatching declarations lack a traced root; 0 were not verified.

An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | olean | Mathlib.Tactic.tacticSimp_rw___ | 115 | 115 | 0 | 0 | 17 | Mathlib.Combinatorics.Matroid.Closure:161 · closure_inter_ground · unsupported: Mathlib.Tactic.tacticSimp_rw___<br>Mathlib.GroupTheory.Congruence.Defs:626 · map_of_mul_left_rel_one · unsupported: Mathlib.Tactic.tacticSimp_rw___<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:157 · rename · unsupported: Mathlib.Tactic.tacticSimp_rw___ |
| 2 | terms | unavailable field | 99 | 99 | 0 | 0 | 30 | Mathlib.Combinatorics.Matroid.Closure:180 · IsFlat.closure · error: 8971: unavailable field: Matroid.subset_closure<br>Mathlib.Order.OmegaCompletePartialOrder:408 · ωScottContinuous.apply₂ · error: 15121: unavailable field: Function.of_monotone_map_ωSup<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:357 · lt_sum_of_lt · error: 15937: unavailable field: Function.lt_add_of_lt |
| 3 | olean | Mathlib.Tactic.splitIfs | 85 | 85 | 0 | 0 | 7 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Order.OmegaCompletePartialOrder:347 · mem_chain_of_mem_ωSup · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.LinearAlgebra.Orientation:312 · det_adjustToOrientation · unsupported: Mathlib.Tactic.splitIfs |
| 4 | deriving | deriving clause | 81 | 81 | 0 | 0 | 2 | Std.Time.Date.Unit.Weekday:47 · Ordinal · unsupported: deriving clause<br>Mathlib.Probability.UniformOn:52 · uniformOn · unsupported: deriving clause |
| 5 | olean | runtime: Lean.Parser.Tactic.omega | 79 | 79 | 0 | 0 | 12 | Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Div.Lemmas:59 · div_le_iff_le_mul · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Control:83 · allM · unsupported: Lean.Parser.Tactic.omega |
| 6 | olean | Aesop.Frontend.Parser.aesopTactic | 78 | 78 | 0 | 0 | 7 | Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: Aesop.Frontend.Parser.aesopTactic<br>Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: Aesop.Frontend.Parser.aesopTactic<br>Mathlib.Geometry.Convex.Cone.Pointed:364 · gc_ofSubmodule_lineal · unsupported: Aesop.Frontend.Parser.aesopTactic |
| 7 | olean | runtime: registered term elaborator | 76 | 76 | 0 | 0 | 14 | Mathlib.GroupTheory.Congruence.Defs:613 · monoid · unsupported: registered term elaborator: Mathlib.Elab.FastInstance.elabFastInstance<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:193 · PositiveLinearMap.instAddCommMonoid · unsupported: registered term elaborator: Mathlib.Elab.FastInstance.elabFastInstance<br>Mathlib.Data.List.Forall2:136 · Forall₂.length_eq · unsupported: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| 8 | deriving | deriving Lean.FromJson: error: 0: failed to synthesize instance: Lean.FromJson | 68 | 68 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:173 · ResolvableCompletionItem · unsupported: deriving Lean.FromJson: error: 0: failed to synthesize instance: Lean.FromJson |
| 9 | olean | Mathlib.Tactic.convert | 67 | 67 | 0 | 0 | 9 | Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: Mathlib.Tactic.convert<br>Mathlib.Combinatorics.Matroid.Closure:499 · closure_iInter_eq_iInter_closure_of_iUnion_indep · unsupported: Mathlib.Tactic.convert<br>Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · unsupported: Mathlib.Tactic.convert |
| 10 | olean | runtime: Lean.Parser.Tactic.grind | 61 | 61 | 0 | 0 | 3 | Mathlib.Logic.Equiv.Basic:802 · piCongrLeft' · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.GroupTheory.Congruence.Defs:523 · comap_comp · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.Logic.Equiv.Basic:96 · Perm.subtypeCongr.trans · unsupported: Lean.Parser.Tactic.grind |
| 11 | tactics | unsolved goals | 56 | 56 | 0 | 0 | 13 | Init.Data.Array.MinMax:116 · min?_toList · error: 3257: unsolved goals<br>Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: unsolved goals<br>Std.Data.DHashMap.Internal.Model:574 · modify_eq_alter · error: 26483: unsolved goals |
| 12 | terms | intro rfl | 54 | 54 | 0 | 0 | 7 | Mathlib.Data.List.Forall2:67 · forall₂_nil_left_iff · unsupported: intro rfl<br>Mathlib.Analysis.Analytic.Composition:1022 · sigma_composition_eq_iff · unsupported: intro rfl<br>Mathlib.RingTheory.Ideal.Lattice:57 · eq_top_iff_one · unsupported: intro rfl |
| 13 | terms | field receiver has no type namespace | 49 | 49 | 0 | 0 | 27 | Mathlib.Combinatorics.Matroid.Closure:877 · spanning_iff_exists_isBase_subset' · error: 45133: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:387 · Indep.notMem_closure_iff · error: 19369: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:961 · isBase_iff_minimal_spanning · error: 49280: field receiver has no type namespace |
| 14 | meta | universe metavariable generalization | 43 | 43 | 0 | 0 | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:28 · ExtractTarget · unsupported: universe metavariable generalization<br>Init.Data.Nat.Control:19 · forM · unsupported: universe metavariable generalization |
| 15 | deriving | deriving Repr: error: 0: failed to synthesize instance: Repr | 39 | 39 | 0 | 0 | 1 | Init.Omega.LinearCombo:39 · LinearCombo · unsupported: deriving Repr: error: 0: failed to synthesize instance: Repr |
| 16 | commands | attribute to_fun | 37 | 37 | 0 | 0 | 7 | Mathlib.Order.OmegaCompletePartialOrder:314 · ωScottContinuous.const · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun |
| 17 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 37 | 37 | 0 | 0 | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.SetTheory.Cardinal.SchroederBernstein:112 · min_injective · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.FieldTheory.Fixed:133 · linearIndependent_smul_of_linearIndependent · unsupported: simproc: ExistsAndEq.existsAndEq |
| 18 | terms | unknown constant | 36 | 36 | 0 | 0 | 1 | Lean.ResolveName:164 · resolveOpenDecls · error: 0: unknown constant |
| 19 | terms | unknown identifier | 35 | 35 | 0 | 0 | 6 | Mathlib.GroupTheory.Congruence.Defs:120 · toSetoid_inj · error: 4984: unknown identifier: toSetoid_injective.eq_iff<br>Mathlib.Combinatorics.Matroid.Closure:833 · spanning_iff_closure_eq · error: 42973: unknown identifier: spanning_iff<br>Mathlib.Control.Traversable.Basic:161 · comp · error: 6047: unknown identifier: functor_norm |
| 20 | terms | equation proof requires cases | 33 | 33 | 0 | 0 | 5 | Std.Data.DHashMap.Internal.Model:657 · insertMany_eq_insertListₘ · unsupported: equation proof requires cases<br>Std.Do.SPred.SPred:156 · conjunction_apply · unsupported: equation proof requires cases<br>Std.Data.DHashMap.Internal.Model:736 · Const.insertMany_eq_insertListₘ · unsupported: equation proof requires cases |
| 21 | terms | obtain without a single inferred value | 33 | 33 | 0 | 0 | 5 | Mathlib.Analysis.Analytic.Composition:548 · compChangeOfVariables · unsupported: obtain without a single inferred value<br>Mathlib.Dynamics.Ergodic.MeasurePreserving:210 · exists_mem_iterate_mem_of_measure_univ_lt_mul_measure · unsupported: obtain without a single inferred value<br>Mathlib.Topology.Algebra.Order.Field:97 · IsStrictOrderedRing.toContinuousInv₀ · unsupported: obtain without a single inferred value |
| 22 | match | predicate matcher discriminant order | 30 | 30 | 0 | 0 | 5 | Mathlib.Data.List.Forall2:215 · rel_append · unsupported: predicate matcher discriminant order<br>Mathlib.Data.List.Forall2:116 · left_unique_forall₂' · unsupported: predicate matcher discriminant order<br>Mathlib.Data.List.Forall2:124 · right_unique_forall₂' · unsupported: predicate matcher discriminant order |
| 23 | olean | runtime: simproc: UInt64.reduceToNat | 30 | 30 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:97 · bucket_updateBucket · unsupported: simproc: UInt64.reduceToNat |
| 24 | olean | unavailable resolved constant | 28 | 28 | 0 | 0 | 13 | Lean.Data.Lsp.LanguageFeatures:146 · of · unsupported: unavailable resolved constant<br>Mathlib.Combinatorics.Matroid.Closure:605 · indep_iff_forall_notMem_closure_sdiff · unsupported: unavailable resolved constant<br>Mathlib.Geometry.Convex.Cone.Pointed:380 · salient_iff_inter_neg_eq_singleton · unsupported: unavailable resolved constant |
| 25 | tactics | could not assign tactic goal | 27 | 27 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:320 · subtypeSubtypeEquivSubtypeExists · error: 12778: could not assign tactic goal |
| 26 | olean | Mathlib.Tactic.Abel.abelNF | 26 | 26 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:394 · toSubmodule · unsupported: Mathlib.Tactic.Abel.abelNF |
| 27 | terms | no coercion to function or sort | 25 | 25 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:399 · conGen_eq · error: 18466: no coercion to function or sort<br>Mathlib.FieldTheory.Fixed:261 · minpoly_eq_minpoly · error: 10436: no coercion to function or sort<br>Mathlib.Order.OmegaCompletePartialOrder:711 · ωSup_apply_ωSup · error: 26784: no coercion to function or sort |
| 28 | terms | generalizing elimination target | 24 | 24 | 0 | 0 | 4 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:50 · aux4 · unsupported: generalizing elimination target<br>Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · unsupported: generalizing elimination target<br>Mathlib.LinearAlgebra.Orientation:147 · map_orientation_eq_det_inv_smul · unsupported: generalizing elimination target |
| 29 | commands | depends on failed declaration (upstream not resolved) | 24 | 24 | 0 | 0 | 3 | Mathlib.Tactic.DefEqAbuse:169 · findLeafFailures · unsupported: depends on failed Lean.MessageData.visitTraceNodesM<br>Mathlib.Tactic.DefEqAbuse:179 · collectIsDefEqChecks · unsupported: depends on failed Lean.MessageData.visitTraceNodesM<br>Mathlib.Tactic.DefEqAbuse:248 · findSynthSuccessApps · unsupported: depends on failed Lean.MessageData.visitTraceNodesM |
| 30 | terms | instance binder type is not a class | 24 | 24 | 0 | 0 | 2 | Std.WP.Assertion:53 · NondetFun · error: 0: instance binder type is not a class<br>Std.WP.Assertion:80 · NondetFun.evalsTo_pure · error: 0: instance binder type is not a class |
| 31 | olean | Mathlib.Tactic.Tauto.tauto | 24 | 24 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:357 · Con.instCompleteLattice · unsupported: Mathlib.Tactic.Tauto.tauto |
| 32 | terms | elimination targets | 21 | 21 | 0 | 0 | 2 | Init.Data.Order.PackageFactories:607 · LinearPreorderPackage.ofOrd · unsupported: elimination targets<br>Init.Data.Order.PackageFactories:516 · _root_.Std.OrientedCmp.of_gt_iff_lt · unsupported: elimination targets |
| 33 | inductive | constructor form of a value pattern | 20 | 20 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.Subfield:33 · Operands · unsupported: constructor form of a value pattern |
| 34 | terms | failed to synthesize instance: BoundedOrder | 20 | 20 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · error: 0: failed to synthesize instance: BoundedOrder |
| 35 | terms | Lean.modCast | 19 | 19 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:607 · padicValNat_factorial · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:651 · padicValNat_choose · unsupported: Lean.modCast |
| 36 | tactics | Nat.casesAuxOn | 19 | 19 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:119 · succ_div_of_dvd · unsupported: Nat.casesAuxOn<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:504 · padicValNat_le_nat_log · unsupported: Nat.casesAuxOn<br>Mathlib.Logic.Equiv.Basic:206 · sigmaNatSucc · unsupported: Nat.casesAuxOn |
| 37 | commands | attribute norm_cast | 18 | 18 | 0 | 0 | 12 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.Geometry.Convex.Cone.Pointed:252 · toConvexCone_map · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast |
| 38 | terms | failed to synthesize instance: Monoid | 18 | 18 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:711 · liftOnUnits · error: 0: failed to synthesize instance: Monoid<br>Mathlib.GroupTheory.Congruence.Defs:746 · induction_on_units · error: 0: failed to synthesize instance: Monoid |
| 39 | terms | dependent cases or local let generalization | 16 | 16 | 0 | 0 | 2 | Init.Data.Array.MinMax:81 · _root_.List.min_toArray · unsupported: dependent cases or local let generalization<br>Init.Data.Array.MinMax:121 · _root_.List.max_toArray · unsupported: dependent cases or local let generalization |
| 40 | olean | unhandled syntax or residual goals: Mathlib.Tactic.clear! | 16 | 16 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.clear! |
| 41 | match | missing matcher metadata for recursion | 15 | 15 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: missing matcher metadata for recursion |
| 42 | terms | the expected type of a dotted identifier is not of the form C ... | 14 | 14 | 0 | 0 | 2 | Lean.ResolveName:340 · resolveNamespace · error: 14806: the expected type of a dotted identifier is not of the form C ...<br>Lean.ResolveName:382 · preprocessSyntaxAndResolve · error: 16673: the expected type of a dotted identifier is not of the form C ... |
| 43 | tactics | simp configuration | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith |
| 44 | olean | runtime: simproc: reduceCtorEq (natural offset) | 12 | 12 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:31 · mod_add_mod_eq · unsupported: simproc: reduceCtorEq (natural offset) |
| 45 | terms | typed rcases pattern | 11 | 11 | 0 | 0 | 2 | Mathlib.MeasureTheory.Measure.OpenPos:113 · eqOn_open_of_ae_eq · unsupported: typed rcases pattern<br>Mathlib.Logic.Equiv.Basic:725 · Equiv.instNontrivialPerm · unsupported: typed rcases pattern |
| 46 | commands | Lean.Parser.Command.classAbbrev | 11 | 11 | 0 | 0 | 1 | Std.WP.Assertion:33 · abbrev · unsupported: Lean.Parser.Command.classAbbrev |
| 47 | meta | abstracting a proof with metavariables | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · unsupported: abstracting a proof with metavariables |
| 48 | tactics | simp made no progress | 10 | 10 | 0 | 0 | 6 | Init.Data.Array.MinMax:95 · _root_.List.min_eq_min_toArray · error: 2574: simp made no progress<br>Mathlib.LinearAlgebra.Matrix.Diagonal:63 · range_diagonal · error: 2056: simp made no progress<br>Mathlib.Logic.Equiv.Basic:460 · sigmaSigmaSubtype_symm_apply · error: 19535: simp made no progress |
| 49 | terms | failed to synthesize instance: OmegaCompletePartialOrder | 10 | 10 | 0 | 0 | 4 | Mathlib.Order.OmegaCompletePartialOrder:663 · ωSup · error: 0: failed to synthesize instance: OmegaCompletePartialOrder<br>Mathlib.Order.OmegaCompletePartialOrder:574 · ωScottContinuous.bind · error: 0: failed to synthesize instance: OmegaCompletePartialOrder<br>Mathlib.Order.OmegaCompletePartialOrder:579 · ωScottContinuous.map · error: 0: failed to synthesize instance: OmegaCompletePartialOrder |
| 50 | terms | invalid target | 10 | 10 | 0 | 0 | 3 | Mathlib.LinearAlgebra.Orientation:213 · eq_or_eq_neg_of_isEmpty · error: 7999: invalid target<br>Mathlib.LinearAlgebra.Orientation:247 · orientation_eq_or_eq_neg · error: 9393: invalid target<br>Mathlib.LinearAlgebra.Orientation:115 · Orientation.map_of_isEmpty · error: 3984: invalid target |
| 51 | match | error | 9 | 8 | 1 | 0 | 8 | Mathlib.GroupTheory.Congruence.Defs:351 · AddCon.instPartialOrder · unsupported: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:351 · AddCon.instPartialOrder._proof_4 · unsupported: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:351 · AddCon.instPartialOrder._proof_1 · unsupported: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch |
| 52 | olean | Mathlib.Tactic.Contrapose.contrapose | 9 | 9 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:377 · num_or_den_zero_padicVal · unsupported: Mathlib.Tactic.Contrapose.contrapose<br>Mathlib.Basic.Finite.Prod:233 · finite_image2 · unsupported: Mathlib.Tactic.Contrapose.contrapose<br>Mathlib.MeasureTheory.Measure.OpenPos:219 · measure_closedBall_pos_iff · unsupported: Mathlib.Tactic.Contrapose.contrapose |
| 53 | commands | attribute mono | 9 | 9 | 0 | 0 | 3 | Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:543 · apply_mono · unsupported: attribute mono |
| 54 | commands | attribute builtin_command_elab | 9 | 9 | 0 | 0 | 2 | Lean.Elab.Recall:44 · elabRecall · unsupported: attribute builtin_command_elab<br>Lean.Elab.Recall:33 · elabRecall? · unsupported: attribute builtin_command_elab |
| 55 | olean | Batteries.Tactic.tacticTrans___ | 9 | 9 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:215 · ωSup_le_iff · unsupported: Batteries.Tactic.tacticTrans___<br>Mathlib.Analysis.Calculus.TangentCone.Basic:232 · UniqueDiffWithinAt.mono_field · unsupported: Batteries.Tactic.tacticTrans___ |
| 56 | commands | attribute | 9 | 9 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:343 · finrank_eq_card · unsupported: attribute  |
| 57 | olean | unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 9 | 9 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic |
| 58 | terms | failed to synthesize instance: TopologicalSpace | 8 | 8 | 0 | 0 | 3 | Mathlib.Geometry.Convex.ConvexSpace.Topology:41 · continuous_iff · error: 0: failed to synthesize instance: TopologicalSpace<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:46 · continuous_weights_apply · error: 0: failed to synthesize instance: TopologicalSpace<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:51 · continuous_map_weights_apply · error: 0: failed to synthesize instance: TopologicalSpace |
| 59 | commands | expected unhygienic identifier | 8 | 8 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:113 · UniqueDiffWithinAt.closure · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Calculus.TangentCone.Basic:106 · UniqueDiffWithinAt.mono · unsupported: expected unhygienic identifier |
| 60 | inductive | nested inductive predicate recursive call | 8 | 8 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:249 · rel_filter · unsupported: nested inductive predicate recursive call<br>Mathlib.Data.List.Forall2:262 · rel_filterMap · unsupported: nested inductive predicate recursive call |
| 61 | instances | stuck coercion | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:277 · ωScottContinuous.map_ωSup · unsupported: stuck coercion: Monotone<br>Mathlib.Order.OmegaCompletePartialOrder:269 · ωScottContinuous.isLUB · unsupported: stuck coercion: Monotone |
| 62 | match | type mismatch | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:525 · ofFun · error: 19719: type mismatch<br>Mathlib.Order.OmegaCompletePartialOrder:280 · ωScottContinuous_iff_monotone_map_ωSup · error: 10661: type mismatch |
| 63 | terms | Mathlib.Meta.FunProp.funPropTacStx | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: Mathlib.Meta.FunProp.funPropTacStx |
| 64 | terms | fields missing: bot | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · error: 3867: fields missing: bot |
| 65 | commands | mutual declaration modifiers | 7 | 7 | 0 | 0 | 1 | Lean.Compiler.LCNF.Renaming:35 · FunDecl.applyRenaming · unsupported: mutual declaration modifiers |
| 66 | match | below argument not refined by nested matcher | 7 | 7 | 0 | 0 | 1 | Mathlib.Tactic.DefEqAbuse:75 · visitTraceNodesM · unsupported: below argument not refined by nested matcher |
| 67 | terms | unknown free variable | 7 | 7 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:467 · sigmaSigmaSubtypeEq · error: 0: unknown free variable |
| 68 | commands | scoped or local attribute | 6 | 6 | 0 | 0 | 9 | Mathlib.Logic.Equiv.Basic:444 · Equiv.sigmaAssoc.eq_1 · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute |
| 69 | terms | ext generator | 6 | 6 | 0 | 0 | 6 | Mathlib.Algebra.Order.Module.PositiveLinearMap:89 · PositiveLinearMap.ext_iff · unsupported: ext generator<br>Mathlib.Geometry.Convex.Cone.Pointed:123 · PointedCone.ext_iff · unsupported: ext generator<br>Mathlib.Order.OmegaCompletePartialOrder:89 · OmegaCompletePartialOrder.Chain.ext_iff · unsupported: ext generator |
| 70 | terms | failed to synthesize instance: SupSet | 6 | 6 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:483 · sSup_def · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:462 · conGen_sSup · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:465 · conGen_iSup · error: 0: failed to synthesize instance: SupSet |
| 71 | match | Lean.Parser.Tactic.match | 6 | 6 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:159 · forall₂_zip · unsupported: Lean.Parser.Tactic.match<br>Mathlib.Analysis.Analytic.Composition:362 · id_apply_of_one_lt · unsupported: Lean.Parser.Tactic.match |
| 72 | meta | postponed elaboration | 6 | 6 | 0 | 0 | 2 | Init.Data.Array.MinMax:214 · min?_eq_some_iff · unsupported: postponed elaboration<br>Init.Data.Array.MinMax:286 · max?_eq_some_iff · unsupported: postponed elaboration |
| 73 | tactics | Lean.Parser.Tactic.lia | 6 | 6 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:555 · range_pow_padicValNat_subset_divisors · unsupported: Lean.Parser.Tactic.lia<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:527 · nat_log_eq_padicValNat_iff · unsupported: Lean.Parser.Tactic.lia |
| 74 | terms | failed to synthesize instance: Min | 6 | 6 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:374 · coe_inf · error: 0: failed to synthesize instance: Min<br>Mathlib.GroupTheory.Congruence.Defs:391 · inf_iff_and · error: 0: failed to synthesize instance: Min |
| 75 | instances | stuck instance | 6 | 6 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:151 · GroupTopology.instCompleteSemilatticeInf · unsupported: stuck instance: Group |
| 76 | terms | Lean.Parser.Term.quot | 6 | 6 | 0 | 0 | 1 | Mathlib.Util.DelabNonCanonical:30 · delabCheckingCanonical · unsupported: Lean.Parser.Term.quot |
| 77 | terms | failed to synthesize instance: Max | 5 | 5 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:468 · sup_def · error: 0: failed to synthesize instance: Max<br>Mathlib.GroupTheory.Congruence.Defs:459 · conGen_sup · error: 0: failed to synthesize instance: Max |
| 78 | commands | local Lean.Parser.Command.attribute | 5 | 5 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:80 · topologicalSpace · unsupported: local Lean.Parser.Command.attribute |
| 79 | meta | heartbeat limit | 5 | 5 | 0 | 0 | 1 | Mathlib.FieldTheory.IntermediateField.Algebraic:87 · eq_of_le_of_finrank_le'' · unsupported: heartbeat limit |
| 80 | tactics | Lean.Parser.Tactic.normCast0 | 5 | 5 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Orientation:175 · orientation_unitsSMul · unsupported: Lean.Parser.Tactic.normCast0 |
| 81 | tactics | Lean.Parser.Tactic.quot | 5 | 5 | 0 | 0 | 1 | Mathlib.Lean.Meta:28 · existsi · unsupported: Lean.Parser.Tactic.quot |
| 82 | tactics | open native tactic target | 5 | 5 | 0 | 0 | 1 | Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · unsupported: open native tactic target |
| 83 | tactics | postponed simp argument | 5 | 5 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:176 · subset_closure · unsupported: postponed simp argument |
| 84 | terms | mixed mutual declarations | 5 | 5 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas:29 · go_Inv_of_Inv · unsupported: mixed mutual declarations |
| 85 | terms | nested trailing rcases alternatives | 5 | 5 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:275 · tendsto_const_mul_pow_nhds_iff' · unsupported: nested trailing rcases alternatives |
| 86 | inductive | ordered simp recursor or projection | 4 | 4 | 0 | 0 | 4 | Mathlib.Topology.Algebra.Order.Field:47 · Filter.Tendsto.pos_mul_atTop · unsupported: ordered simp recursor or projection<br>Mathlib.Topology.Algebra.Order.Field:155 · Filter.Tendsto.neg_mul_atTop · unsupported: ordered simp recursor or projection<br>Mathlib.Topology.Algebra.Order.Field:175 · Filter.Tendsto.pos_mul_atBot · unsupported: ordered simp recursor or projection |
| 87 | tactics | simp expression metavariable scope | 4 | 4 | 0 | 0 | 3 | Mathlib.Control.Basic:78 · fish_pure · unsupported: simp expression metavariable scope<br>Mathlib.Control.Basic:82 · fish_pipe · unsupported: simp expression metavariable scope<br>Mathlib.Control.Basic:87 · fish_assoc · unsupported: simp expression metavariable scope |
| 88 | terms | instance key function telescope | 4 | 4 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:350 · id_apply_one · unsupported: instance key function telescope<br>Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: instance key function telescope<br>Mathlib.Analysis.Analytic.Composition:347 · id_apply_zero · unsupported: instance key function telescope |
| 89 | terms | local instance declaration | 4 | 4 | 0 | 0 | 3 | Init.Omega.LinearCombo:31 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instToStringInt · unsupported: local instance declaration<br>Init.Omega.LinearCombo:28 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instAppendString · unsupported: local instance declaration<br>Init.Omega.LinearCombo:36 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instReprInt · unsupported: local instance declaration |
| 90 | parser | unresolved macro-scoped identifier | 4 | 4 | 0 | 0 | 2 | Mathlib.Basic.Finite.Prod:167 · infinite_prod · unsupported: unresolved macro-scoped identifier: h._@.Mathlib.Basic.Finite.Prod._hyg.7<br>Mathlib.Combinatorics.Matroid.Closure:223 · exists_of_closure_ssubset · unsupported: unresolved macro-scoped identifier: h._@.Mathlib.Combinatorics.Matroid.Closure._hyg.10 |
| 91 | terms | failed to synthesize instance: Bot | 4 | 4 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:383 · toSetoid_bot · error: 0: failed to synthesize instance: Bot<br>Mathlib.Topology.Algebra.Group.GroupTopology:111 · toTopologicalSpace_bot · error: 0: failed to synthesize instance: Bot |
| 92 | terms | failed to synthesize instance: ContinuousMul | 4 | 4 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:213 · Filter.Tendsto.div_atTop · error: 0: failed to synthesize instance: ContinuousMul<br>Mathlib.Topology.Algebra.Order.Field:218 · Filter.Tendsto.div_atBot · error: 0: failed to synthesize instance: ContinuousMul |
| 93 | to_additive | to_additive nested declaration | 4 | 2 | 2 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:214 · AddCon.instDecidableEqQuotientOfDecidableCoeForallProp · unsupported: to_additive nested declaration<br>Mathlib.GroupTheory.Congruence.Defs:584 · AddCon.nsmul · unsupported: to_additive nested declaration |
| 94 | to_additive | to_additive shared proof | 4 | 2 | 2 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap · unsupported: to_additive shared proof<br>Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap._proof_2 · unsupported: to_additive shared proof |
| 95 | commands | file runtime | 4 | 4 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:117 · toSetoid_injective · unsupported: file runtime: compiled command added a different declaration set |
| 96 | match | local recursive binder result type | 4 | 4 | 0 | 0 | 1 | Mathlib.Lean.Meta:39 · intros! · unsupported: local recursive binder result type |
| 97 | meta | unassigned declaration metavariable | 4 | 4 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:110 · IsTopologicalRing.of_norm · unsupported: unassigned declaration metavariable |
| 98 | terms | application conclusion does not unify with target | 4 | 4 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:48 · Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 · error: 1669: application conclusion does not unify with target |
| 99 | olean | Mathlib.Tactic.GRewrite.grewriteSeq | 3 | 3 | 0 | 0 | 3 | Mathlib.Analysis.Calculus.TangentCone.Basic:91 · tangentConeAt_closure · unsupported: Mathlib.Tactic.GRewrite.grewriteSeq<br>Mathlib.Dynamics.Ergodic.MeasurePreserving:197 · measure_symmDiff_preimage_iterate_le · unsupported: Mathlib.Tactic.GRewrite.grewriteSeq<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:82 · mul_padicValNat_le · unsupported: Mathlib.Tactic.GRewrite.grewriteSeq |
| 100 | terms | meta declaration | 3 | 3 | 0 | 0 | 3 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: meta declaration<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: meta declaration<br>Mathlib.Probability.ConditionalProbability:103 · delabCondApplied · unsupported: meta declaration |
| 101 | terms | no applicable extensionality theorem | 3 | 3 | 0 | 0 | 3 | Mathlib.Algebra.Order.Module.PositiveLinearMap:139 · toLinearMap_injective · error: 5385: no applicable extensionality theorem<br>Mathlib.Order.OmegaCompletePartialOrder:131 · map_id · error: 4002: no applicable extensionality theorem<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:159 · comp_zero · error: 6124: no applicable extensionality theorem |
| 102 | olean | runtime: simproc: Nat.reduceDvd | 3 | 3 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceDvd<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:534 · Nat.log_ne_padicValNat_succ · unsupported: simproc: Nat.reduceDvd |
| 103 | conv | Lean.Parser.Tactic.Conv.conv | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:168 · add_div · unsupported: Lean.Parser.Tactic.Conv.conv |
| 104 | match | file runtime | 3 | 3 | 0 | 0 | 1 | Mathlib.Control.Traversable.Basic:120 · ext · unsupported: file runtime: declaration mismatch: ApplicativeTransformation.noConfusion |
| 105 | olean | runtime: 0.MacroMethods.expandMacro? | 3 | 3 | 0 | 0 | 1 | Lean.Attributes:121 · getAttrParamOptPrio · unsupported: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? |
| 106 | tactics | Lean.Parser.Tactic.as_aux_lemma | 3 | 3 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:281 · subtypeEquiv_symm · unsupported: Lean.Parser.Tactic.as_aux_lemma |
| 107 | tactics | Lean.Parser.Tactic.simpaUsingBang | 3 | 3 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:84 · tendsto_pow_neg_atTop · unsupported: Lean.Parser.Tactic.simpaUsingBang |
| 108 | terms | elimination alternative syntax | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:256 · base_induction · unsupported: elimination alternative syntax |
| 109 | terms | failed to synthesize instance: SeparatelyContinuousMul | 3 | 3 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:309 · comap_mulLeft_nhdsGT_zero · error: 0: failed to synthesize instance: SeparatelyContinuousMul |
| 110 | terms | rcases target type | 3 | 3 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:82 · mem_closure_of_nonempty_tangentConeAt · unsupported: rcases target type |
| 111 | simps | mk_iff generator | 2 | 2 | 0 | 0 | 2 | Mathlib.Combinatorics.Matroid.Closure:92 · Matroid.isFlat_iff · unsupported: mk_iff generator<br>Mathlib.Combinatorics.Matroid.Closure:824 · Matroid.spanning_iff · unsupported: mk_iff generator |
| 112 | commands | Lean.Parser.Command.elab | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:150 · Mathlib.Tactic.CategoryTheory.ToApp.«termTo_app_of%_» · unsupported: Lean.Parser.Command.elab |
| 113 | commands | local Lean.Parser.Command.universe | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:95 · toNatTrans_congr · unsupported: local Lean.Parser.Command.universe |
| 114 | olean | Mathlib.Tactic.GCongr.gcongr | 2 | 2 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:179 · UniqueDiffWithinAt.accPt · unsupported: Mathlib.Tactic.GCongr.gcongr |
| 115 | olean | Mathlib.Tactic.filterUpwards | 2 | 2 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:142 · measure_iInter_of_ae_monotone · unsupported: Mathlib.Tactic.filterUpwards |
| 116 | olean | Mathlib.Tactic.setTactic | 2 | 2 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:320 · Indep.closure_eq_setOfPred_isBasis_insert · unsupported: Mathlib.Tactic.setTactic |
| 117 | terms | contradiction search for empty types and disequalities | 2 | 2 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:96 · div_pos · unsupported: contradiction search for empty types and disequalities |
| 118 | terms | failed to synthesize instance: Top | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:382 · toSetoid_top · error: 0: failed to synthesize instance: Top |
| 119 | terms | rwa rewritten local identity | 2 | 2 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:229 · irreducible_aux · unsupported: rwa rewritten local identity |
| 120 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · error: 11504: unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom |
| 121 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · error: 11013: unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup |
| 122 | commands | attribute unification_hint._@.Init.Hints._hyg.2 | 1 | 1 | 0 | 0 | 1 | Init.Hints:14 · hint._@.Init.Hints.1215944719._hygCtx._hyg.3 · unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| 123 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 124 | olean | Mathlib.Tactic.casesM | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:176 · Sum.instLawfulFunctor_mathlib · unsupported: Mathlib.Tactic.casesM |
| 125 | olean | runtime: simproc: Int.reduceAbs | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: simproc: Int.reduceAbs |
| 126 | olean | unhandled syntax or residual goals: Mathlib.Tactic.convert | 1 | 1 | 0 | 0 | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving:121 · comp_left_iff · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.convert |
| 127 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 128 | tactics | Lean.Parser.Tactic.symm | 1 | 1 | 0 | 0 | 1 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:321 · hsymm_one · unsupported: Lean.Parser.Tactic.symm |
| 129 | terms | change at | 1 | 1 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:280 · comap_cond · unsupported: change at |
| 130 | terms | failed to synthesize instance: IsTopologicalRing | 1 | 1 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:305 · IsStrictOrderedRing.toIsTopologicalDivisionRing · error: 0: failed to synthesize instance: IsTopologicalRing |
| 131 | terms | fields missing: map_const, id_map | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:179 · Sum.instLawfulMonad_mathlib · error: 5670: fields missing: map_const, id_map |
| 132 | terms | function expected | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:214 · CommApplicative.commutative_map · error: 0: function expected |
| 133 | terms | generalize multiple arguments or hypotheses | 1 | 1 | 0 | 0 | 1 | Init.Data.Iterators.Consumers.Monadic.Access:49 · IterM.not_isPlausibleNthOutputStep_yield · unsupported: generalize multiple arguments or hypotheses |
| 134 | terms | indexed rcases | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 135 | terms | obtain named hypothesis | 1 | 1 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:792 · ωSup_iterate_le_fixedPoint · unsupported: obtain named hypothesis |
| 136 | terms | unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq | 1 | 1 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · error: 44324: unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq |
| 137 | to_additive | to_additive nested reorder or unfolding | 1 | 1 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:591 · AddCon.instNSMulQuotientNat · unsupported: to_additive nested reorder or unfolding |
| 138 | commands | meta section | 0 | 0 | 0 | 0 | 4 | Mathlib.Tactic.CategoryTheory.ToApp:32 · (unnamed command) · unsupported: meta section<br>Mathlib.Tactic.DefEqAbuse:53 · (unnamed command) · unsupported: meta section<br>Mathlib.Util.DelabNonCanonical:20 · (unnamed command) · unsupported: meta section |
| 139 | terms | Lean.guardMsgsCmd | 0 | 0 | 0 | 0 | 3 | Mathlib.Probability.ConditionalProbability:99 · (unnamed command) · unsupported: Lean.guardMsgsCmd<br>Mathlib.Probability.ConditionalProbability:116 · (unnamed command) · unsupported: Lean.guardMsgsCmd<br>Mathlib.Probability.ConditionalProbability:119 · (unnamed command) · unsupported: Lean.guardMsgsCmd |
| 140 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 141 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:733 · (unnamed command) · error: 34343: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 33 | elabRecall? | unsupported: attribute builtin_command_elab | 2 |
| Mathlib.Tactic.DefEqAbuse | 53 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Order.OmegaCompletePartialOrder | 84 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 45 | schroeder_bernstein_of_rel | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 9 |
| Lean.Compiler.LCNF.Renaming | 35 | FunDecl.applyRenaming | unsupported: mutual declaration modifiers | 7 |
| Mathlib.SetTheory.Cardinal.Subfield | 33 | Operands | unsupported: constructor form of a value pattern | 20 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 137 | neg | unsupported: simproc: Int.reduceAbs | 1 |
| Std.Data.HashSet.RawDecidableEquiv | — | — | complete match | — |
| Init.Data.Queue | 68 | filterM | unsupported: unavailable resolved constant | 1 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 63 | range_diagonal | error: 2056: simp made no progress | 2 |
| Mathlib.Geometry.Convex.Cone.Pointed | 123 | PointedCone.ext_iff | unsupported: ext generator | 1 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | — | — | complete match | — |
| Mathlib.Dynamics.FixedPoints.Defs | — | — | complete match | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 32 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Analysis.Analytic.Composition | 107 | applyComposition_ones | unsupported: obtain without a single inferred value | 2 |
| Mathlib.Util.DelabNonCanonical | 20 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Util.Tactic | 17 | (unnamed command) | unsupported: meta section | 0 |
| Lean.Meta.Tactic.Grind.Arith.Linear | — | — | complete match | — |
| Mathlib.Logic.Equiv.Basic | 96 | Perm.subtypeCongr.trans | unsupported: Lean.Parser.Tactic.grind | 15 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | — | — | complete match | — |
| Mathlib.GroupTheory.Congruence.Defs | 117 | toSetoid_injective | unsupported: file runtime: compiled command added a different declaration set | 4 |
| Init.Data.Iterators.Consumers.Monadic.Access | 49 | IterM.not_isPlausibleNthOutputStep_yield | unsupported: generalize multiple arguments or hypotheses | 1 |
| Lean.Meta.Tactic.Grind.VarRename | — | — | complete match | — |
| Lean.ResolveName | 164 | resolveOpenDecls | error: 0: unknown constant | 36 |
| Std.Time.Date.Unit.Weekday | 47 | Ordinal | unsupported: deriving clause | 45 |
| Mathlib.Probability.ConditionalProbability | 93 | condUnexpander | unsupported: meta declaration | 1 |
| Mathlib.Lean.Meta | 28 | existsi | unsupported: Lean.Parser.Tactic.quot | 5 |
| Mathlib.Basic.Nonempty | — | — | complete match | — |
| Mathlib.FieldTheory.Fixed | 133 | linearIndependent_smul_of_linearIndependent | unsupported: simproc: ExistsAndEq.existsAndEq | 5 |
| Init.Data.Order.PackageFactories | 512 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Topology.Algebra.Order.Field | 47 | Filter.Tendsto.pos_mul_atTop | unsupported: ordered simp recursor or projection | 1 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 121 | comp_left_iff | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.convert | 1 |
| Mathlib.Data.Rat.BigOperators | 24 | cast_list_sum | unsupported: attribute norm_cast | 1 |
| Mathlib.MeasureTheory.Measure.OpenPos | 113 | eqOn_open_of_ae_eq | unsupported: typed rcases pattern | 10 |
| Mathlib.Algebra.Group.WithOne.Map | — | — | no failing command observed | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 95 | esymm_pair_one | unsupported: unavailable resolved constant | 1 |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 82 | mem_closure_of_nonempty_tangentConeAt | unsupported: rcases target type | 3 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 97 | bucket_updateBucket | unsupported: simproc: UInt64.reduceToNat | 30 |
| Mathlib.Control.Basic | 78 | fish_pure | unsupported: simp expression metavariable scope | 2 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 58 | eq_zero_iff | unsupported: simproc: Nat.reduceDvd | 2 |
| Std.Data.TreeSet.Raw | — | — | no failing command observed | — |
| Init.Data.Nat.Div.Lemmas | 31 | mod_add_mod_eq | unsupported: simproc: reduceCtorEq (natural offset) | 12 |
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
| Init.Data.Nat.Control | 19 | forM | unsupported: universe metavariable generalization | 9 |
| Lean.Data.Lsp.LanguageFeatures | 146 | of | unsupported: unavailable resolved constant | 6 |
| Lean.Attributes | 121 | getAttrParamOptPrio | unsupported: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? | 3 |
| Mathlib.RingTheory.Ideal.Lattice | 57 | eq_top_iff_one | unsupported: intro rfl | 3 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 50 | aux4 | unsupported: generalizing elimination target | 12 |
| Init.Omega.LinearCombo | 28 | _private.Init.Omega.LinearCombo.0.Lean.Omega.instAppendString | unsupported: local instance declaration | 1 |
| Mathlib.LinearAlgebra.Orientation | 115 | Orientation.map_of_isEmpty | error: 3984: invalid target | 2 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 87 | eq_of_le_of_finrank_le'' | unsupported: heartbeat limit | 5 |
| Mathlib.Control.Traversable.Basic | 120 | ext | unsupported: file runtime: declaration mismatch: ApplicativeTransformation.noConfusion | 3 |
| Std.Sat.AIG.CachedGates | — | — | complete match | — |
| Mathlib.Combinatorics.Matroid.Closure | 92 | Matroid.isFlat_iff | unsupported: mk_iff generator | 1 |
| Std.Time.Time.HourMarker | — | — | no failing command observed | — |
| Init.Data.Array.MinMax | 81 | _root_.List.min_toArray | unsupported: dependent cases or local let generalization | 9 |
| Std.Do.SPred.SPred | 41 | Std.Do.SPred.ext_nil_iff | unsupported: ext generator | 1 |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.clear! | 16 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 103 | GroupTopology.instBot | unsupported: Mathlib.Meta.FunProp.funPropTacStx | 8 |
| Mathlib.Basic.Finite.Prod | 167 | infinite_prod | unsupported: unresolved macro-scoped identifier: h._@.Mathlib.Basic.Finite.Prod._hyg.7 | 3 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 87 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.Probability.UniformOn | 52 | uniformOn | unsupported: deriving clause | 36 |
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
| Mathlib.FieldTheory.IntermediateField.Algebraic | 6160 | 119 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 5982 | 57 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 5546 | 52 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 5544 | 52 |
| Mathlib.MeasureTheory.Measure.Continuity | 5246 | 71 |
| Mathlib.Topology.Algebra.Order.Field | 4781 | 47 |
| Mathlib.Basic.Finite.Prod | 4540 | 40 |
| Mathlib.Order.OmegaCompletePartialOrder | 4364 | 79 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 4019 | 54 |
| Mathlib.Order.PropInstances | 3531 | 52 |
| Mathlib.GroupTheory.Congruence.Defs | 3415 | 36 |
| Mathlib.Analysis.Analytic.Composition | 2913 | 48 |
| Mathlib.Control.Traversable.Basic | 2618 | 56 |
| Mathlib.LinearAlgebra.Orientation | 2350 | 39 |
| Mathlib.FieldTheory.Fixed | 2114 | 45 |

## Complete files

Std.Data.HashSet.RawDecidableEquiv, Mathlib.CategoryTheory.ObjectProperty.ContainsZero, Mathlib.Dynamics.FixedPoints.Defs, Lean.Meta.Tactic.Grind.Arith.Linear, Mathlib.CategoryTheory.ConcreteCategory.Bundled, Lean.Meta.Tactic.Grind.VarRename, Mathlib.Basic.Nonempty, Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Lean.Meta.Tactic.Grind.Order, Init.Data.String.Hashable, Init.Grind.Homo.UInt8, Std.Sat.AIG.CachedGates

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 8 | Mathlib.Order.OmegaCompletePartialOrder: OmegaCompletePartialOrder.ContinuousHom.id_comp |
| commands | depends on failed declaration (upstream not resolved) | 340 | Mathlib.Tactic.DefEqAbuse: depends on failed Lean.MessageData.visitTraceNodesM |
| deriving | deriving Lean.FromJson: error: 0: failed to synthesize instance: Lean.FromJson | 59 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.FromJson: error: 0: failed to synthesize instance: Lean.FromJson |
| meta | alternate body: dependency outside reference set (oracle guard) | 28 | Mathlib.LinearAlgebra.Matrix.Diagonal: unavailable local dependency or sorry: _private.Mathlib.LinearAlgebra.Matrix.Diagonal.0.Matrix.ker_diagonal_toLin'._simp_1_1 |
| deriving | deriving Repr: error: 0: failed to synthesize instance: Repr | 21 | Init.Omega.LinearCombo: deriving Repr: error: 0: failed to synthesize instance: Repr |
| instances | stuck coercion | 17 | Mathlib.Order.OmegaCompletePartialOrder: stuck coercion: OmegaCompletePartialOrder.Chain |
| olean | Mathlib.Tactic.tacticSimp_rw___ | 17 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.tacticSimp_rw___ |
| tactics | unsolved goals | 15 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unsolved goals |
| olean | runtime: Lean.Parser.Tactic.omega | 13 | Mathlib.Analysis.Analytic.Composition: Lean.Parser.Tactic.omega |
| olean | runtime: registered term elaborator | 13 | Mathlib.Order.OmegaCompletePartialOrder: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| commands | attribute norm_cast | 11 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| commands | declaration metadata differs | 11 | Lean.Data.Lsp.LanguageFeatures: declaration metadata differs |
| olean | Mathlib.Tactic.convert | 10 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| terms | generalizing elimination target | 9 | Mathlib.FieldTheory.Fixed: generalizing elimination target |
| inductive | ordered simp recursor or projection | 8 | Mathlib.Topology.Algebra.Order.Field: ordered simp recursor or projection |
| match | error | 8 | Mathlib.GroupTheory.Congruence.Defs: error: kernel rejected AddCon.instPartialOrder._proof_4: Error.TypeMismatch |
| olean | Mathlib.Tactic.splitIfs | 8 | Mathlib.Order.OmegaCompletePartialOrder: Mathlib.Tactic.splitIfs |
| terms | intro rfl | 8 | Mathlib.Analysis.Analytic.Composition: intro rfl |
| terms | unavailable field | 7 | Mathlib.Order.OmegaCompletePartialOrder: unavailable field: OmegaCompletePartialOrder.ContinuousHom.ωScottContinuous |
| terms | ext generator | 6 | Mathlib.Order.OmegaCompletePartialOrder: ext generator |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| match | predicate matcher discriminant order | 5 | Mathlib.Data.List.Forall2: predicate matcher discriminant order |
| tactics | simp made no progress | 5 | Mathlib.LinearAlgebra.Matrix.Diagonal: simp made no progress |
| terms | Lean.modCast | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| terms | equation proof requires cases | 5 | Std.Data.DHashMap.Internal.Model: equation proof requires cases |
| terms | failed to synthesize instance: OmegaCompletePartialOrder | 5 | Mathlib.Order.OmegaCompletePartialOrder: failed to synthesize instance: OmegaCompletePartialOrder |
| terms | obtain without a single inferred value | 5 | Mathlib.Analysis.Analytic.Composition: obtain without a single inferred value |
| terms | failed to synthesize instance: SupSet | 4 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: SupSet |
| terms | instance binder type is not a class | 4 | Std.WP.Assertion: instance binder type is not a class |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| olean | runtime: Lean.Parser.Tactic.grind | 3 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| olean | runtime: simproc: ExistsAndEq.existsAndEq | 3 | Mathlib.SetTheory.Cardinal.SchroederBernstein: simproc: ExistsAndEq.existsAndEq |
| olean | unavailable resolved constant | 3 | Init.Data.Queue: unavailable resolved constant |
| tactics | simp expression metavariable scope | 3 | Mathlib.Control.Basic: simp expression metavariable scope |
| terms | failed to synthesize instance: Max | 3 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Max |
| terms | instance key function telescope | 3 | Mathlib.Analysis.Analytic.Composition: instance key function telescope |
| terms | invalid target | 3 | Mathlib.LinearAlgebra.Orientation: invalid target |
| terms | meta declaration | 3 | Mathlib.Geometry.Convex.Cone.Pointed: meta declaration |
| terms | no coercion to function or sort | 3 | Mathlib.Order.OmegaCompletePartialOrder: no coercion to function or sort |
| commands | attribute builtin_command_elab | 2 | Lean.Elab.Recall: attribute builtin_command_elab |
| commands | expected unhygienic identifier | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: expected unhygienic identifier |
| conv | Lean.Parser.Tactic.Conv.conv | 2 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.Conv.conv |
| deriving | deriving clause | 2 | Std.Time.Date.Unit.Weekday: deriving clause |
| inductive | nested inductive predicate recursive call | 2 | Mathlib.Data.List.Forall2: nested inductive predicate recursive call |
| match | Lean.Parser.Tactic.match | 2 | Mathlib.Analysis.Analytic.Composition: Lean.Parser.Tactic.match |
| meta | postponed elaboration | 2 | Init.Data.Array.MinMax: postponed elaboration |
| meta | universe metavariable generalization | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract: universe metavariable generalization |
| olean | Aesop.Frontend.Parser.aesopTactic | 2 | Mathlib.Order.OmegaCompletePartialOrder: Aesop.Frontend.Parser.aesopTactic |
| olean | Batteries.Tactic.tacticTrans___ | 2 | Mathlib.Order.OmegaCompletePartialOrder: Batteries.Tactic.tacticTrans___ |
| olean | Mathlib.Tactic.Contrapose.contrapose | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.Contrapose.contrapose |
| olean | Mathlib.Tactic.GRewrite.grewriteSeq | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GRewrite.grewriteSeq |
| simps | mk_iff generator | 2 | Mathlib.Combinatorics.Matroid.Closure: mk_iff generator |
| tactics | Lean.Parser.Tactic.as_aux_lemma | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.as_aux_lemma |
| tactics | Nat.casesAuxOn | 2 | Mathlib.Logic.Equiv.Basic: Nat.casesAuxOn |
| terms | dependent cases or local let generalization | 2 | Init.Data.Array.MinMax: dependent cases or local let generalization |
| terms | elimination alternative syntax | 2 | Mathlib.FieldTheory.Fixed: elimination alternative syntax |
| terms | elimination targets | 2 | Init.Data.Order.PackageFactories: elimination targets |
| terms | failed to synthesize instance: ContinuousMul | 2 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: ContinuousMul |
| terms | failed to synthesize instance: Min | 2 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Min |
| terms | failed to synthesize instance: Monoid | 2 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Monoid |
| terms | the expected type of a dotted identifier is not of the form C ... | 2 | Lean.ResolveName: the expected type of a dotted identifier is not of the form C ... |
| terms | unknown identifier | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unknown identifier: push_cast |
| to_additive | to_additive nested declaration | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested declaration |
| to_additive | to_additive shared proof | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive shared proof |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| commands | set_option backward.defeqAttrib.useBackward | 1 | Mathlib.Analysis.Analytic.Composition: set_option backward.defeqAttrib.useBackward |
| inductive | constructor form of a value pattern | 1 | Mathlib.SetTheory.Cardinal.Subfield: constructor form of a value pattern |
| instances | stuck instance | 1 | Std.Data.DHashMap.Internal.Model: stuck instance: BEq |
| match | below argument not refined by nested matcher | 1 | Mathlib.Tactic.DefEqAbuse: below argument not refined by nested matcher |
| match | file runtime | 1 | Mathlib.Control.Traversable.Basic: file runtime: declaration mismatch: ApplicativeTransformation.noConfusion |
| match | local recursion captures a let declaration | 1 | Lean.ResolveName: local recursion captures a let declaration |
| match | local recursion termination hint | 1 | Init.Data.Nat.Power2.Basic: local recursion termination hint |
| match | local recursive binder result type | 1 | Mathlib.Lean.Meta: local recursive binder result type |
| match | non-unary well-founded measure | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: non-unary well-founded measure |
| match | type mismatch | 1 | Mathlib.Order.OmegaCompletePartialOrder: type mismatch |
| meta | abstracting a proof with metavariables | 1 | Mathlib.Logic.Equiv.Basic: abstracting a proof with metavariables |
| meta | heartbeat limit | 1 | Mathlib.FieldTheory.IntermediateField.Algebraic: heartbeat limit |
| meta | unassigned declaration metavariable | 1 | Mathlib.Topology.Algebra.Order.Field: unassigned declaration metavariable |
| olean | Mathlib.Tactic.Abel.abelNF | 1 | Mathlib.Geometry.Convex.Cone.Pointed: Mathlib.Tactic.Abel.abelNF |
| olean | Mathlib.Tactic.GCongr.gcongr | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GCongr.gcongr |
| olean | Mathlib.Tactic.filterUpwards | 1 | Mathlib.MeasureTheory.Measure.Continuity: Mathlib.Tactic.filterUpwards |
| olean | Mathlib.Tactic.introv | 1 | Mathlib.Order.OmegaCompletePartialOrder: Mathlib.Tactic.introv |
| olean | Mathlib.Tactic.lift | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.lift |
| olean | Mathlib.Tactic.setTactic | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.setTactic |
| olean | runtime: 0.MacroMethods.expandMacro? | 1 | Lean.Attributes: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? |
| olean | runtime: simproc: Int.reduceAbs | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceAbs |
| olean | runtime: simproc: Nat.reduceDvd | 1 | Mathlib.NumberTheory.Padics.PadicVal.Defs: simproc: Nat.reduceDvd |
| olean | runtime: simproc: UInt64.reduceToNat | 1 | Std.Data.DHashMap.Internal.Model: simproc: UInt64.reduceToNat |
| olean | runtime: simproc: reduceCtorEq (natural offset) | 1 | Init.Data.Nat.Div.Lemmas: simproc: reduceCtorEq (natural offset) |
| olean | unavailable local dependency or sorry: _private.Mathlib.Tactic.DefEqAbuse.0.Mathlib.Tactic.DefEqAbuse.reportDefEqAbuse.match_1 | 1 | Mathlib.Tactic.DefEqAbuse: unavailable local dependency or sorry: _private.Mathlib.Tactic.DefEqAbuse.0.Mathlib.Tactic.DefEqAbuse.reportDefEqAbuse.match_1 |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.clear! | 1 | Mathlib.MeasureTheory.Measure.Continuity: unhandled syntax or residual goals: Mathlib.Tactic.clear! |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.convert | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving: unhandled syntax or residual goals: Mathlib.Tactic.convert |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein: unhandled syntax or residual goals: Mathlib.Tactic.setTactic |
| parser | unresolved macro-scoped identifier | 1 | Mathlib.Basic.Finite.Prod: unresolved macro-scoped identifier: h._@.Mathlib.Basic.Finite.Prod._hyg.7 |
| tactics | Lean.Parser.Tactic.lia | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.lia |
| tactics | Lean.Parser.Tactic.normCast0 | 1 | Mathlib.LinearAlgebra.Orientation: Lean.Parser.Tactic.normCast0 |
| tactics | Lean.Parser.Tactic.quot | 1 | Mathlib.Lean.Meta: Lean.Parser.Tactic.quot |
| tactics | Lean.Parser.Tactic.simpaUsingBang | 1 | Mathlib.Topology.Algebra.Order.Field: Lean.Parser.Tactic.simpaUsingBang |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | Lean.Parser.Tactic.symm | 1 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: Lean.Parser.Tactic.symm |
| tactics | could not assign tactic goal | 1 | Mathlib.Logic.Equiv.Basic: could not assign tactic goal |
| tactics | open native tactic target | 1 | Mathlib.GroupTheory.MonoidLocalization.Divisibility: open native tactic target |
| tactics | rewrite pattern not found | 1 | Std.Data.DHashMap.Internal.Model: rewrite pattern not found |
| tactics | simp configuration | 1 | Init.Data.Nat.Power2.Basic: simp configuration: arith |
| terms | Mathlib.Meta.FunProp.funPropTacStx | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Meta.FunProp.funPropTacStx |
| terms | contradiction search for empty types and disequalities | 1 | Init.Data.Nat.Div.Lemmas: contradiction search for empty types and disequalities |
| terms | failed to synthesize instance: Bot | 1 | Mathlib.Topology.Algebra.Group.GroupTopology: failed to synthesize instance: Bot |
| terms | failed to synthesize instance: IsTopologicalRing | 1 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: IsTopologicalRing |
| terms | failed to synthesize instance: SeparatelyContinuousMul | 1 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: SeparatelyContinuousMul |
| terms | field receiver has no type namespace | 1 | Mathlib.Combinatorics.Matroid.Closure: field receiver has no type namespace |
| terms | function expected | 1 | Mathlib.Control.Basic: function expected |
| terms | generalize multiple arguments or hypotheses | 1 | Init.Data.Iterators.Consumers.Monadic.Access: generalize multiple arguments or hypotheses |
| terms | generalized field receiver type | 1 | Mathlib.Order.OmegaCompletePartialOrder: generalized field receiver type |
| terms | indexed rcases | 1 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | instance synthesis failed | 1 | Mathlib.FieldTheory.Fixed: instance synthesis failed |
| terms | invalid projection | 1 | Mathlib.GroupTheory.Congruence.Defs: invalid projection |
| terms | nested trailing rcases alternatives | 1 | Mathlib.Topology.Algebra.Order.Field: nested trailing rcases alternatives |
| terms | obtain named hypothesis | 1 | Mathlib.Order.OmegaCompletePartialOrder: obtain named hypothesis |
| terms | rcases target type | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: rcases target type |
| terms | rwa rewritten local identity | 1 | Mathlib.FieldTheory.Fixed: rwa rewritten local identity |
| terms | subst reducible equality sides | 1 | Init.Omega.LinearCombo: subst reducible equality sides |
| terms | typed rcases pattern | 1 | Mathlib.MeasureTheory.Measure.OpenPos: typed rcases pattern |
| terms | unknown constant | 1 | Lean.ResolveName: unknown constant |
| terms | unknown free variable | 1 | Mathlib.Logic.Equiv.Basic: unknown free variable |
| to_additive | to_additive nested reorder or unfolding | 1 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested reorder or unfolding |

1,597 reference declarations were not reached; 0 were unverified because a comparison did not finish. 45 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 2 / 11 | no | ok | — |
| Mathlib.Tactic.DefEqAbuse | 35 / 72 | no | ok | unsupported: meta section |
| Mathlib.Order.OmegaCompletePartialOrder | 121 / 263 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 1 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 5 / 12 | no | ok | unsupported: mutual declaration modifiers |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: depends on failed Subfield.rangeOfWType |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 43 / 114 | no | ok | unsupported: depends on failed padicValRat.min_le_padicValRat_add |
| Std.Data.HashSet.RawDecidableEquiv | 2 / 2 | yes | ok | — |
| Init.Data.Queue | 29 / 30 | no | ok | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 4 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 76 / 142 | no | ok | unsupported: depends on failed ConvexCone.toPointedCone |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 22 / 22 | yes | ok | — |
| Mathlib.Dynamics.FixedPoints.Defs | 9 / 9 | yes | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 0 / 22 | no | ok | unsupported: meta section |
| Mathlib.Analysis.Analytic.Composition | 29 / 150 | no | ok | unsupported: depends on failed AnalyticWithinAt.comp |
| Mathlib.Util.DelabNonCanonical | 2 / 9 | no | ok | unsupported: meta section |
| Mathlib.Util.Tactic | 1 / 5 | no | ok | unsupported: meta section |
| Lean.Meta.Tactic.Grind.Arith.Linear | 15 / 15 | yes | ok | — |
| Mathlib.Logic.Equiv.Basic | 134 / 357 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Nat.Power2.Basic | 6 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 22 / 22 | yes | ok | — |
| Mathlib.GroupTheory.Congruence.Defs | 182 / 434 | no | ok | unsupported: file runtime: compiled command added a different declaration set |
| Init.Data.Iterators.Consumers.Monadic.Access | 30 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 26 / 26 | yes | ok | — |
| Lean.ResolveName | 68 / 122 | no | ok | unexpected declaration |
| Std.Time.Date.Unit.Weekday | 50 / 96 | no | ok | unsupported: depends on failed Std.Time.Weekday.Ordinal |
| Mathlib.Probability.ConditionalProbability | 32 / 52 | no | ok | unsupported: Lean.guardMsgsCmd |
| Mathlib.Lean.Meta | 6 / 15 | no | ok | — |
| Mathlib.Basic.Nonempty | 69 / 69 | yes | ok | — |
| Mathlib.FieldTheory.Fixed | 52 / 80 | no | ok | unsupported: generalizing elimination target |
| Init.Data.Order.PackageFactories | 255 / 280 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Topology.Algebra.Order.Field | 15 / 50 | no | ok | unsupported: depends on failed Filter.Tendsto.div_atTop |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 41 / 50 | no | ok | unsupported: Mathlib.Tactic.GRewrite.grewriteSeq |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 41 / 53 | no | ok | unsupported: Mathlib.Tactic.Contrapose.contrapose |
| Mathlib.Algebra.Group.WithOne.Map | 17 / 26 | no | ok | unexpected declaration |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 58 / 98 | no | ok | unsupported: unavailable resolved constant |
| Std.WP.Assertion | 0 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 27 / 56 | no | ok | unsupported: depends on failed uniqueDiffWithinAt_closure |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 129 / 251 | no | ok | unexpected declaration |
| Mathlib.Control.Basic | 54 / 62 | no | ok | unsupported: Mathlib.Tactic.casesM |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 7 / 10 | no | ok | — |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 12 / 68 | no | ok | — |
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
| Init.Data.Nat.Control | 0 / 41 | no | ok | — |
| Lean.Data.Lsp.LanguageFeatures | 1818 / 1898 | no | ok | unsupported: unavailable resolved constant |
| Lean.Attributes | 280 / 293 | no | ok | — |
| Mathlib.RingTheory.Ideal.Lattice | 16 / 19 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 4 / 16 | no | ok | — |
| Init.Omega.LinearCombo | 36 / 81 | no | ok | unsupported: local instance declaration |
| Mathlib.LinearAlgebra.Orientation | 42 / 72 | no | ok | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 30 / 35 | no | ok | unsupported: depends on failed IntermediateField.eq_of_le_of_finrank_eq' |
| Mathlib.Control.Traversable.Basic | 63 / 74 | no | ok | — |
| Std.Sat.AIG.CachedGates | 10 / 10 | yes | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 36 / 293 | no | ok | unsupported: Aesop.Frontend.Parser.aesopTactic |
| Std.Time.Time.HourMarker | 41 / 43 | no | ok | — |
| Init.Data.Array.MinMax | 18 / 89 | no | ok | unexpected declaration |
| Std.Do.SPred.SPred | 80 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | unsupported: depends on failed MeasureTheory.measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 76 / 140 | no | ok | unexpected declaration |
| Mathlib.Basic.Finite.Prod | 35 / 42 | no | ok | unsupported: Mathlib.Tactic.Contrapose.contrapose |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 54 / 77 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.Probability.UniformOn | 0 / 36 | no | ok | unsupported: depends on failed ProbabilityTheory.uniformOn |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 33 / 36 | no | ok | — |
| Mathlib.Data.List.Forall2 | 53 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 18 / 20 | no | ok | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | unexpected declaration |

## Reproduce

Frontend base: `12cbd7b6d6aa24b72d7612a94f588ddbb4c6b52a`. Lean: Lean (version 4.35.0, arm64-apple-darwin24.6.0, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `4433a91f9e7c86bc81872c0a6d7a5aa4b38eb0dd8f91db9fae5873d56e0aef72`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 12cbd7b6d6aa24b72d7612a94f588ddbb4c6b52a --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
