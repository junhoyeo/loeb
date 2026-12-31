# Strict library survey

**5,847 / 6,979 declarations matched (83.8%); 32 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

**Median strict share per file: 96.8%** across 77 nonempty files. **Without the largest file: 3,954 / 5,081 (77.8%)** across the other 79 files. Largest by Lean declaration count: `Lean.Data.Lsp.LanguageFeatures` (1,898). Empty files have no per-file share; nonempty files with no verified matches count as zero.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 634 | 95.6% | 7 | 0 | 0 |
| Std | 12 | 593 | 524 | 88.4% | 5 | 0 | 0 |
| Lean | 10 | 2387 | 2357 | 98.7% | 3 | 0 | 0 |
| Mathlib | 45 | 3336 | 2332 | 69.9% | 17 | 2 | 1 |
| Init + Std | 25 | 1256 | 1158 | 92.2% | 12 | 0 | 0 |
| All | 80 | 6979 | 5847 | 83.8% | 32 | 2 | 1 |

## Trend

| Base | Matched | Share | Median per file | Without the largest file | Complete files | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- |
| `90d6d05` | 2,313 | 33.1% | 14.8% | 1,185 / 5,081 | 5 | 22 |
| `926c454` | 2,487 | 35.6% | 19.3% | 1,350 / 5,081 | 5 | 8 |
| `12cbd7b` | 4,509 | 64.6% | 53.5% | 2,691 / 5,081 | 13 | 8 |
| `3df90fc` | 4,689 | 67.2% | 55.7% | 2,802 / 5,081 | 16 | 7 |
| `70e3a88` | 4,830 | 69.2% | 66.2% | 2,943 / 5,081 | 17 | 7 |
| `b15ed54` | 5,088 | 72.9% | 75.0% | 3,198 / 5,081 | 20 | 7 |
| `f6ccda4` | 5,143 | 73.7% | 80.0% | 3,253 / 5,081 | 20 | 10 |
| `34252cf` | 5,163 | 74.0% | 81.2% | 3,272 / 5,081 | 21 | 9 |
| `86ec84a` | 5,449 | 78.1% | 90.5% | 3,556 / 5,081 | 27 | 9 |
| `2afdd84` | 5,423 | 77.7% | 90.5% | 3,530 / 5,081 | 27 | 9 |
| `64d1d83` | 5,442 | 78.0% | 90.8% | 3,549 / 5,081 | 27 | 9 |
| `558a3d9` | 5,617 | 80.5% | 95.7% | 3,724 / 5,081 | 30 | 1 |
| `a455811` | 5,631 | 80.7% | 95.7% | 3,738 / 5,081 | 30 | 1 |
| `a336629` | 5,687 | 81.5% | 96.0% | 3,794 / 5,081 | 31 | 1 |
| `9c3d5c1` | 5,707 | 81.8% | 96.0% | 3,814 / 5,081 | 31 | 1 |
| `670a309` | 5,847 | 83.8% | 96.8% | 3,954 / 5,081 | 32 | 1 |

Measured differently: `90d6d05`: Lean's default options for the Mathlib references; 120 s per file.

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 2,794; same term, other binder names: 3,053; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 0; same type and the kernel accepts the value: 44; different type: 2; unsupported: 223; error: 63; not reached: 800.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 1 |
| b: definitionally equal type | 1 |
| c: depends on failed declaration | 0 |
| unchecked type comparison | 0 |

Alarm outcomes: unequal: 1. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

**a: kernel type alarm**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSigmaSubtype._proof_4 | unequal | — |

**b: definitionally equal type**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | PositiveLinearMap.instAdd._proof_1 | equal | — |

For category (c) the strict driver must have reported an earlier failed declaration, and its reference constant must be absent from the candidate type and replaced by a same-named implicit binder. Generated siblings inherit that witness only across explicit type or inductive-family links in the same source command. A generated name or an earlier error by itself does not suppress an alarm. A `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.

## Cross-library root priorities

**888 unique declarations attributed to 230 observed roots.** 872 come from failed commands, 16 from dependent kernel terms, and 0 from source left unvisited after a terminal stop. 200 other nonmatching declarations lack a traced root; 0 were not verified.

An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | terms | unavailable field | 159 | 159 | 0 | 0 | 41 | Mathlib.Combinatorics.Matroid.Closure:203 · closure_closure · error: 9933: unavailable field: Matroid.subset_closure<br>Mathlib.Order.OmegaCompletePartialOrder:588 · continuous · error: 22404: unavailable field: OmegaCompletePartialOrder.ContinuousHom.ωScottContinuous<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:357 · lt_sum_of_lt · error: 15937: unavailable field: Function.lt_add_of_lt |
| 2 | olean | runtime: Lean.Parser.Tactic.grind | 101 | 101 | 0 | 0 | 4 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.GroupTheory.Congruence.Defs:523 · comap_comp · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.Logic.Equiv.Basic:802 · piCongrLeft' · unsupported: Lean.Parser.Tactic.grind |
| 3 | terms | field receiver has no type namespace | 38 | 38 | 0 | 0 | 18 | Mathlib.Combinatorics.Matroid.Closure:877 · spanning_iff_exists_isBase_subset' · error: 45133: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:961 · isBase_iff_minimal_spanning · error: 49280: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:732 · Indep.closure_sdiff_ssubset · error: 38485: field receiver has no type namespace |
| 4 | terms | unknown identifier | 37 | 37 | 0 | 0 | 6 | Mathlib.Analysis.Analytic.Composition:445 · comp_summable_nnreal · error: 23744: unknown identifier: field<br>Mathlib.Control.Traversable.Basic:161 · comp · error: 6047: unknown identifier: functor_norm<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:435 · pow · error: 19052: unknown identifier: push_cast |
| 5 | match | file runtime | 36 | 36 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:357 · Con.instCompleteLattice · unsupported: file runtime: declaration mismatch: Con.toSetoid_inj._simp_1<br>Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: file runtime: declaration mismatch: GroupTopology.toTopologicalSpace_le._simp_1<br>Mathlib.Logic.Equiv.Basic:519 · coe_subtypeEquivCodomain_symm · unsupported: file runtime: declaration mismatch: Equiv.sigmaSigmaSubtype |
| 6 | terms | Lean.modCast | 34 | 34 | 0 | 0 | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:283 · le_padicValRat_add_of_le · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:607 · padicValNat_factorial · unsupported: Lean.modCast |
| 7 | tactics | simp configuration | 34 | 34 | 0 | 0 | 3 | Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: simp configuration: arith<br>Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith<br>Std.Data.DHashMap.Internal.Model:134 · exists_bucket_of_update · unsupported: simp configuration: arith |
| 8 | commands | attribute to_fun | 28 | 28 | 0 | 0 | 7 | Mathlib.Order.OmegaCompletePartialOrder:314 · ωScottContinuous.const · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun |
| 9 | match | error | 27 | 20 | 7 | 0 | 20 | Mathlib.GroupTheory.Congruence.Defs:613 · AddCon.addMonoid · unsupported: error: kernel rejected AddCon.addMonoid._proof_5: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:654 · AddCon.neg · unsupported: error: kernel rejected AddCon.neg: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:659 · AddCon.sub · unsupported: error: kernel rejected AddCon.sub: Error.TypeMismatch |
| 10 | terms | no coercion to function or sort | 23 | 23 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:399 · conGen_eq · error: 18466: no coercion to function or sort<br>Mathlib.Order.OmegaCompletePartialOrder:711 · ωSup_apply_ωSup · error: 26784: no coercion to function or sort |
| 11 | terms | failed to synthesize instance: BoundedOrder | 20 | 20 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · error: 0: failed to synthesize instance: BoundedOrder |
| 12 | tactics | unsolved goals | 17 | 17 | 0 | 0 | 6 | Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: unsolved goals<br>Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · error: 12227: unsolved goals<br>Mathlib.Logic.Equiv.Basic:477 · sigmaSigmaSubtypeEq_apply · error: 20460: unsolved goals |
| 13 | commands | compiled goal uses a definition of its own command | 15 | 15 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: compiled goal uses a definition of its own command |
| 14 | tactics | kernel rejected PointedCone.congr_simp | 15 | 15 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:419 · span_eq_hull_neg_sup_hull · error: kernel rejected PointedCone.congr_simp: Error.BadDeclaration |
| 15 | tactics | Lean.Elab.Tactic.Ext.applyExtTheorem | 14 | 14 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:1022 · sigma_composition_eq_iff · unsupported: Lean.Elab.Tactic.Ext.applyExtTheorem |
| 16 | parser | incomplete compiled result | 12 | 12 | 0 | 0 | 3 | Mathlib.Combinatorics.Matroid.Closure:499 · closure_iInter_eq_iInter_closure_of_iUnion_indep · error: 0: incomplete compiled result: Invalid field notation: Field projection operates on types of the form `C ...` where C is a constant. The expression
  h
has type `M.3 (⋃ i, Is i)` which does not have the necessary form.<br>Mathlib.Combinatorics.Matroid.Closure:605 · indep_iff_forall_notMem_closure_sdiff · error: 31613: incomplete compiled result: Invalid field notation: Field projection operates on types of the form `C ...` where C is a constant. The expression
  h
has type `M.3 I` which does not have the necessary form.<br>Mathlib.Combinatorics.Matroid.Closure:536 · Indep.inter_isBasis_iInter · error: 27648: incomplete compiled result: Invalid field notation: Field projection operates on types of the form `C ...` where C is a constant. The expression
  hI
has type `M.3 I` which does not have the necessary form. |
| 17 | to_additive | to_additive shared proof | 11 | 8 | 3 | 0 | 8 | Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap · unsupported: to_additive shared proof<br>Mathlib.GroupTheory.Congruence.Defs:691 · AddCon.addGroup · unsupported: to_additive shared proof<br>Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap._proof_2 · unsupported: to_additive shared proof |
| 18 | terms | delta or unfold at | 11 | 11 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:136 · _root_.ConvexCone.toPointedCone · unsupported: delta or unfold at |
| 19 | commands | Lean.Parser.Command.elab | 10 | 10 | 0 | 0 | 2 | Mathlib.Tactic.DefEqAbuse:360 · Mathlib.Tactic.DefEqAbuse.defeqAbuse · unsupported: Lean.Parser.Command.elab<br>Mathlib.Tactic.CategoryTheory.ToApp:150 · Mathlib.Tactic.CategoryTheory.ToApp.«termTo_app_of%_» · unsupported: Lean.Parser.Command.elab |
| 20 | commands | attribute mono | 9 | 9 | 0 | 0 | 3 | Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:543 · apply_mono · unsupported: attribute mono |
| 21 | commands | attribute builtin_command_elab | 9 | 9 | 0 | 0 | 2 | Lean.Elab.Recall:44 · elabRecall · unsupported: attribute builtin_command_elab<br>Lean.Elab.Recall:33 · elabRecall? · unsupported: attribute builtin_command_elab |
| 22 | commands | attribute | 9 | 9 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:343 · finrank_eq_card · unsupported: attribute  |
| 23 | commands | local Lean.Parser.Command.attribute | 9 | 9 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:80 · topologicalSpace · unsupported: local Lean.Parser.Command.attribute |
| 24 | meta | heartbeat limit | 8 | 8 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:239 · comp_coeff_zero · unsupported: heartbeat limit<br>Mathlib.Combinatorics.Matroid.Closure:252 · closure_iUnion_congr · unsupported: heartbeat limit<br>Mathlib.Analysis.Analytic.Composition:505 · le_comp_radius_of_summable · unsupported: heartbeat limit |
| 25 | instances | stuck coercion | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:277 · ωScottContinuous.map_ωSup · unsupported: stuck coercion: Monotone<br>Mathlib.Order.OmegaCompletePartialOrder:269 · ωScottContinuous.isLUB · unsupported: stuck coercion: Monotone |
| 26 | match | type mismatch | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:525 · ofFun · error: 19719: type mismatch<br>Mathlib.Order.OmegaCompletePartialOrder:280 · ωScottContinuous_iff_monotone_map_ωSup · error: 10661: type mismatch |
| 27 | tactics | postponed simp argument | 8 | 8 | 0 | 0 | 2 | Mathlib.Combinatorics.Matroid.Closure:176 · subset_closure · unsupported: postponed simp argument<br>Mathlib.Combinatorics.Matroid.Closure:448 · IsBase.exchange_base_of_notMem_closure · unsupported: postponed simp argument |
| 28 | terms | failed to synthesize instance: Bot | 8 | 8 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:383 · toSetoid_bot · error: 0: failed to synthesize instance: Bot<br>Mathlib.Topology.Algebra.Group.GroupTopology:111 · toTopologicalSpace_bot · error: 0: failed to synthesize instance: Bot |
| 29 | terms | fields missing: bot | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · error: 3867: fields missing: bot |
| 30 | commands | mutual declaration modifiers | 7 | 7 | 0 | 0 | 1 | Lean.Compiler.LCNF.Renaming:35 · FunDecl.applyRenaming · unsupported: mutual declaration modifiers |
| 31 | tactics | Tactic `contrapose` failed | 7 | 7 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:377 · num_or_den_zero_padicVal · error: 0: Tactic `contrapose` failed: the goal `padicValInt p a.num = 0 ∨
  padicValNat p a.den = 0` is not of the form `_ → _` or `_ ↔ _`

a : ℚ
p : ℕ
hp : Nat.Prime p
⊢ padicValInt p a.num = 0 ∨ padicValNat p a.den = 0 |
| 32 | terms | failed to synthesize instance: OmegaCompletePartialOrder | 7 | 7 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:663 · ωSup · error: 0: failed to synthesize instance: OmegaCompletePartialOrder |
| 33 | commands | scoped or local attribute | 6 | 6 | 0 | 0 | 8 | Mathlib.Logic.Equiv.Basic:444 · Equiv.sigmaAssoc.eq_1 · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute |
| 34 | terms | failed to synthesize instance: SupSet | 6 | 6 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:483 · sSup_def · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:462 · conGen_sSup · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:465 · conGen_iSup · error: 0: failed to synthesize instance: SupSet |
| 35 | terms | failed to synthesize instance: Min | 6 | 6 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:374 · coe_inf · error: 0: failed to synthesize instance: Min<br>Mathlib.GroupTheory.Congruence.Defs:391 · inf_iff_and · error: 0: failed to synthesize instance: Min |
| 36 | to_additive | to_additive nested reorder or unfolding | 6 | 2 | 4 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:591 · AddCon.instNSMulQuotientNat · unsupported: to_additive nested reorder or unfolding<br>Mathlib.GroupTheory.Congruence.Defs:684 · AddCon.instZSMul · unsupported: to_additive nested reorder or unfolding |
| 37 | terms | failed to synthesize instance: Top | 6 | 6 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:382 · toSetoid_top · error: 0: failed to synthesize instance: Top |
| 38 | terms | unknown constant | 6 | 6 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:136 · Forall₂.length_eq · error: 5360: incomplete compiled result: Unknown constant `List.Forall₂.length_eq` |
| 39 | instances | stuck instance | 5 | 5 | 0 | 0 | 5 | Std.WP.Assertion:94 · NondetFun.evalsTo_apply_1 · unsupported: stuck instance: Std.WP.Assertion.NondetFun<br>Std.WP.Assertion:99 · NondetFun.evalsTo_apply_2 · unsupported: stuck instance: Std.WP.Assertion.NondetFun<br>Std.WP.Assertion:104 · NondetFun.evalsTo_apply_3 · unsupported: stuck instance: Std.WP.Assertion.NondetFun |
| 40 | terms | failed to synthesize instance: Max | 5 | 5 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:468 · sup_def · error: 0: failed to synthesize instance: Max<br>Mathlib.GroupTheory.Congruence.Defs:459 · conGen_sup · error: 0: failed to synthesize instance: Max |
| 41 | terms | failed to synthesize instance: SeparatelyContinuousMul | 5 | 5 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:309 · comap_mulLeft_nhdsGT_zero · error: 0: failed to synthesize instance: SeparatelyContinuousMul<br>Mathlib.Topology.Algebra.Order.Field:271 · tendsto_const_mul_zpow_atTop_zero · error: 0: failed to synthesize instance: SeparatelyContinuousMul |
| 42 | olean | runtime: Lean.Parser.Tactic.omega | 5 | 5 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:1102 · length_sigmaCompositionAux · unsupported: Lean.Parser.Tactic.omega |
| 43 | tactics | open native tactic target | 5 | 5 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:133 · linearIndependent_smul_of_linearIndependent · unsupported: open native tactic target |
| 44 | terms | mixed mutual declarations | 5 | 5 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas:29 · go_Inv_of_Inv · unsupported: mixed mutual declarations |
| 45 | terms | rwa rewritten local identity | 5 | 5 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:229 · irreducible_aux · unsupported: rwa rewritten local identity |
| 46 | tactics | simp expression metavariable scope | 4 | 4 | 0 | 0 | 3 | Mathlib.Control.Basic:78 · fish_pure · unsupported: simp expression metavariable scope<br>Mathlib.Control.Basic:82 · fish_pipe · unsupported: simp expression metavariable scope<br>Mathlib.Control.Basic:87 · fish_assoc · unsupported: simp expression metavariable scope |
| 47 | terms | failed to synthesize instance: ContinuousMul | 4 | 4 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:213 · Filter.Tendsto.div_atTop · error: 0: failed to synthesize instance: ContinuousMul<br>Mathlib.Topology.Algebra.Order.Field:218 · Filter.Tendsto.div_atBot · error: 0: failed to synthesize instance: ContinuousMul |
| 48 | to_additive | to_additive nested declaration | 4 | 2 | 2 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:214 · AddCon.instDecidableEqQuotientOfDecidableCoeForallProp · unsupported: to_additive nested declaration<br>Mathlib.GroupTheory.Congruence.Defs:584 · AddCon.nsmul · unsupported: to_additive nested declaration |
| 49 | match | Lean.Parser.Tactic.match | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:159 · forall₂_zip · unsupported: Lean.Parser.Tactic.match |
| 50 | match | kernel rejected _private.Mathlib.SetTheory.Cardinal.SchroederBernstein.0.Function.Embedding.total.match_1_1 | 4 | 4 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:143 · total · error: kernel rejected _private.Mathlib.SetTheory.Cardinal.SchroederBernstein.0.Function.Embedding.total.match_1_1: Error.TypeMismatch |
| 51 | meta | unassigned declaration metavariable | 4 | 4 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:110 · IsTopologicalRing.of_norm · unsupported: unassigned declaration metavariable |
| 52 | tactics | could not assign tactic goal | 4 | 4 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Orientation:213 · eq_or_eq_neg_of_isEmpty · error: 7999: could not assign tactic goal |
| 53 | terms | application conclusion does not unify with target | 4 | 4 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:48 · Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 · error: 1669: application conclusion does not unify with target |
| 54 | terms | partial non-definition | 4 | 4 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:361 · Lean.Lsp.instToJsonDocumentSymbol · unsupported: partial non-definition |
| 55 | terms | change at | 3 | 3 | 0 | 0 | 2 | Mathlib.Analysis.Analytic.Composition:1034 · sigma_pi_composition_eq_iff · unsupported: change at<br>Mathlib.Probability.ConditionalProbability:280 · comap_cond · unsupported: change at |
| 56 | olean | runtime: lean_string_isempty | 3 | 3 | 0 | 0 | 1 | Init.Omega.LinearCombo:52 · Lean.Omega.LinearCombo.instToString · unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| 57 | commands | attribute app_unexpander | 2 | 2 | 0 | 0 | 2 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: attribute app_unexpander<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: attribute app_unexpander |
| 58 | commands | Lean.Parser.Command.elab_rules | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.DefEqAbuse:444 · Mathlib.Tactic.DefEqAbuse._aux_Mathlib_Tactic_DefEqAbuse___elabRules_Mathlib_Tactic_DefEqAbuse_defeqAbuseCmd_1 · unsupported: Lean.Parser.Command.elab_rules |
| 59 | olean | runtime: registered term elaborator | 2 | 2 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:146 · toTopologicalSpace_iInf · unsupported: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| 60 | tactics | simp made no progress | 2 | 2 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:460 · sigmaSigmaSubtype_symm_apply · error: 19535: simp made no progress |
| 61 | terms | file runtime timeout | 2 | 2 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.Subfield:74 · cardinalMk_closure_le_max · unsupported: file runtime timeout |
| 62 | terms | invalid projection | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:532 · comap_injective · error: 0: invalid projection |
| 63 | terms | rcases quotient | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:746 · induction_on_units · unsupported: rcases quotient |
| 64 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · error: 11504: unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom |
| 65 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · error: 11013: unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup |
| 66 | commands | attribute app_delab | 1 | 1 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:103 · delabCondApplied · unsupported: attribute app_delab |
| 67 | olean | runtime: simproc: Int.reduceAbs | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: simproc: Int.reduceAbs |
| 68 | simps | file runtime: compiled command rejected: Invalid simp lemma PositiveLinearMap.id_apply. Structure PositiveLinearMap does not have projection apply.
The known projections are:
  [toLinearMap, monotone', toFun, map_add', map_smul']
You can also see this information by running
  `initialize_simps_projections? PositiveLinearMap`.
Note: these projection names might be customly defined for `simps`, and could differ from the projection names of the structure. | 1 | 1 | 0 | 0 | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap:139 · toLinearMap_injective · unsupported: file runtime: compiled command rejected: Invalid simp lemma PositiveLinearMap.id_apply. Structure PositiveLinearMap does not have projection apply.
The known projections are:
  [toLinearMap, monotone', toFun, map_add', map_smul']
You can also see this information by running
  `initialize_simps_projections? PositiveLinearMap`.
Note: these projection names might be customly defined for `simps`, and could differ from the projection names of the structure. |
| 69 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 70 | terms | failed to synthesize instance: IsTopologicalRing | 1 | 1 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:305 · IsStrictOrderedRing.toIsTopologicalDivisionRing · error: 0: failed to synthesize instance: IsTopologicalRing |
| 71 | terms | failed to synthesize instance: Lean.ToJson | 1 | 1 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:372 · Lean.Lsp.instToJsonDocumentSymbolResult · error: 0: failed to synthesize instance: Lean.ToJson |
| 72 | terms | function expected | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:214 · CommApplicative.commutative_map · error: 0: function expected |
| 73 | terms | generalize at hypotheses | 1 | 1 | 0 | 0 | 1 | Init.Data.Iterators.Consumers.Monadic.Access:49 · IterM.not_isPlausibleNthOutputStep_yield · unsupported: generalize at hypotheses |
| 74 | terms | unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq | 1 | 1 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · error: 44324: unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq |
| 75 | to_additive | to_additive simp auxiliary unfolding | 1 | 1 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:626 · AddCon.map_of_add_left_rel_zero · unsupported: to_additive simp auxiliary unfolding |
| 76 | terms | Lean.guardMsgsCmd | 0 | 0 | 0 | 0 | 3 | Mathlib.Probability.ConditionalProbability:99 · (unnamed command) · unsupported: Lean.guardMsgsCmd<br>Mathlib.Probability.ConditionalProbability:116 · (unnamed command) · unsupported: Lean.guardMsgsCmd<br>Mathlib.Probability.ConditionalProbability:119 · (unnamed command) · unsupported: Lean.guardMsgsCmd |
| 77 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 78 | tactics | Lean.Parser.Tactic.nativeDecide | 0 | 0 | 0 | 0 | 2 | Lean.Data.Lsp.LanguageFeatures:470 · (unnamed command) · unsupported: Lean.Parser.Tactic.nativeDecide<br>Lean.Data.Lsp.LanguageFeatures:501 · (unnamed command) · unsupported: Lean.Parser.Tactic.nativeDecide |
| 79 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:733 · (unnamed command) · error: 34343: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 33 | elabRecall? | unsupported: attribute builtin_command_elab | 2 |
| Mathlib.Tactic.DefEqAbuse | 360 | Mathlib.Tactic.DefEqAbuse.defeqAbuse | unsupported: Lean.Parser.Command.elab | 8 |
| Mathlib.Order.OmegaCompletePartialOrder | 84 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 143 | total | error: kernel rejected _private.Mathlib.SetTheory.Cardinal.SchroederBernstein.0.Function.Embedding.total.match_1_1: Error.TypeMismatch | 4 |
| Lean.Compiler.LCNF.Renaming | 35 | FunDecl.applyRenaming | unsupported: mutual declaration modifiers | 7 |
| Mathlib.SetTheory.Cardinal.Subfield | 74 | cardinalMk_closure_le_max | unsupported: file runtime timeout | 2 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 137 | neg | unsupported: simproc: Int.reduceAbs | 1 |
| Std.Data.HashSet.RawDecidableEquiv | — | — | complete match | — |
| Init.Data.Queue | — | — | complete match | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | — | — | complete match | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 136 | _root_.ConvexCone.toPointedCone | unsupported: delta or unfold at | 11 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | — | — | complete match | — |
| Mathlib.Dynamics.FixedPoints.Defs | — | — | complete match | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 48 | toCatExpr | unsupported: simp configuration: arith | 15 |
| Mathlib.Analysis.Analytic.Composition | 239 | comp_coeff_zero | unsupported: heartbeat limit | 6 |
| Mathlib.Util.DelabNonCanonical | — | — | complete match | — |
| Mathlib.Util.Tactic | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Arith.Linear | — | — | complete match | — |
| Mathlib.Logic.Equiv.Basic | 444 | Equiv.sigmaAssoc.eq_1 | unsupported: scoped or local attribute | 3 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | — | — | complete match | — |
| Mathlib.GroupTheory.Congruence.Defs | 214 | AddCon.instDecidableEqQuotientOfDecidableCoeForallProp | unsupported: to_additive nested declaration | 2 |
| Init.Data.Iterators.Consumers.Monadic.Access | 49 | IterM.not_isPlausibleNthOutputStep_yield | unsupported: generalize at hypotheses | 1 |
| Lean.Meta.Tactic.Grind.VarRename | — | — | complete match | — |
| Lean.ResolveName | — | — | no failing command observed | — |
| Std.Time.Date.Unit.Weekday | — | — | no failing command observed | — |
| Mathlib.Probability.ConditionalProbability | 93 | condUnexpander | unsupported: attribute app_unexpander | 1 |
| Mathlib.Lean.Meta | — | — | complete match | — |
| Mathlib.Basic.Nonempty | — | — | complete match | — |
| Mathlib.FieldTheory.Fixed | 133 | linearIndependent_smul_of_linearIndependent | unsupported: open native tactic target | 5 |
| Init.Data.Order.PackageFactories | 512 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Topology.Algebra.Order.Field | 110 | IsTopologicalRing.of_norm | unsupported: unassigned declaration metavariable | 4 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | — | — | no failing command observed | — |
| Mathlib.Data.Rat.BigOperators | — | — | complete match | — |
| Mathlib.MeasureTheory.Measure.OpenPos | — | — | complete match | — |
| Mathlib.Algebra.Group.WithOne.Map | — | — | no failing command observed | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | — | — | no failing command observed | — |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 204 | tangentConeAt_univ | error: 8561: unsolved goals | 9 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 134 | exists_bucket_of_update | unsupported: simp configuration: arith | 6 |
| Mathlib.Control.Basic | 78 | fish_pure | unsupported: simp expression metavariable scope | 2 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | — | — | complete match | — |
| Std.Data.TreeSet.Raw | — | — | no failing command observed | — |
| Init.Data.Nat.Div.Lemmas | — | — | no failing command observed | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 29 | go_Inv_of_Inv | unsupported: mixed mutual declarations | 5 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 80 | topologicalSpace | unsupported: local Lean.Parser.Command.attribute | 9 |
| Init.Data.Range.Polymorphic.Stream | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Order | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 48 | Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 | error: 1669: application conclusion does not unify with target | 4 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | — | — | no failing command observed | — |
| Init.Hints | — | — | complete match | — |
| Init.Data.String.Hashable | — | — | complete match | — |
| Init.Grind.Homo.UInt8 | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | — | — | no failing command observed | — |
| Init.Data.Nat.Control | — | — | complete match | — |
| Lean.Data.Lsp.LanguageFeatures | 361 | Lean.Lsp.instToJsonDocumentSymbol | unsupported: partial non-definition | 4 |
| Lean.Attributes | — | — | no failing command observed | — |
| Mathlib.RingTheory.Ideal.Lattice | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | — | — | complete match | — |
| Init.Omega.LinearCombo | 52 | Lean.Omega.LinearCombo.instToString | unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty | 3 |
| Mathlib.LinearAlgebra.Orientation | 213 | eq_or_eq_neg_of_isEmpty | error: 7999: could not assign tactic goal | 4 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | — | — | complete match | — |
| Mathlib.Control.Traversable.Basic | 161 | comp | error: 6047: unknown identifier: functor_norm | 7 |
| Std.Sat.AIG.CachedGates | — | — | complete match | — |
| Mathlib.Combinatorics.Matroid.Closure | 176 | subset_closure | unsupported: postponed simp argument | 5 |
| Std.Time.Time.HourMarker | — | — | complete match | — |
| Init.Data.Array.MinMax | — | — | no failing command observed | — |
| Std.Do.SPred.SPred | — | — | complete match | — |
| Mathlib.MeasureTheory.Measure.Continuity | — | — | no failing command observed | — |
| Mathlib.Topology.Algebra.Group.GroupTopology | 103 | GroupTopology.instBot | unsupported: file runtime: declaration mismatch: GroupTopology.toTopologicalSpace_le._simp_1 | 8 |
| Mathlib.Basic.Finite.Prod | — | — | complete match | — |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 87 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.Probability.UniformOn | — | — | no failing command observed | — |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | — | — | complete match | — |
| Mathlib.Data.List.Forall2 | 35 | Forall₂.imp | unsupported: Lean.Parser.Tactic.solveByElim | 1 |
| Lean.Data.Iterators.Producers | — | — | no failing command observed | — |
| Mathlib.Logic.Function.CompTypeclasses | — | — | complete match | — |
| Mathlib.Lean.Expr.ExtraRecognizers | — | — | complete match | — |

## Crashes, timeouts and measurement failures

0 crashes; 0 timeouts (900 s per file, including the reference check); 0 protocol errors; 0 oracle/harness errors. Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison contribute no matches; their built private-module constant counts stay in the denominator.

## Files stopped by the time limit

The limit is the same for all files: 900 s. The first compiled tactic of a file also starts the runtime inside this limit. These files were not verified; they are not failures of the elaborator.

None.

## Files above 2 GB

Peak resident memory of the strict driver, without the Lean reference. Seconds cover the whole measurement of the file on a loaded machine and are not a benchmark.

| Module | Peak MB | Seconds |
| --- | --- | --- |
| Mathlib.Analysis.Analytic.Composition | 7925 | 118 |
| Mathlib.Combinatorics.Matroid.Closure | 6147 | 129 |
| Mathlib.LinearAlgebra.Orientation | 4799 | 33 |
| Mathlib.Probability.ConditionalProbability | 4656 | 33 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 4520 | 25 |
| Mathlib.Probability.UniformOn | 4520 | 17 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 4508 | 23 |
| Mathlib.Geometry.Convex.Cone.Pointed | 4446 | 69 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 4360 | 34 |
| Mathlib.MeasureTheory.Measure.Continuity | 4300 | 15 |
| Mathlib.MeasureTheory.Measure.OpenPos | 4194 | 10 |
| Mathlib.Topology.Algebra.Order.Field | 4004 | 26 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 4003 | 25 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 3899 | 15 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 3895 | 18 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 3520 | 14 |
| Mathlib.SetTheory.Cardinal.Subfield | 3428 | 8 |
| Mathlib.Order.OmegaCompletePartialOrder | 3321 | 24 |
| Mathlib.Basic.Finite.Prod | 3289 | 13 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 3248 | 16 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 3226 | 7 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 3189 | 20 |
| Mathlib.Tactic.CategoryTheory.ToApp | 3180 | 10 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 3088 | 12 |
| Mathlib.Data.List.Forall2 | 3025 | 11 |
| Mathlib.GroupTheory.Congruence.Defs | 2749 | 11 |
| Mathlib.Logic.Equiv.Basic | 2581 | 33 |
| Mathlib.Control.Traversable.Basic | 2086 | 6 |

## Complete files

Std.Data.HashSet.RawDecidableEquiv, Init.Data.Queue, Mathlib.LinearAlgebra.Matrix.Diagonal, Mathlib.CategoryTheory.ObjectProperty.ContainsZero, Mathlib.Dynamics.FixedPoints.Defs, Mathlib.Util.DelabNonCanonical, Mathlib.Util.Tactic, Lean.Meta.Tactic.Grind.Arith.Linear, Mathlib.CategoryTheory.ConcreteCategory.Bundled, Lean.Meta.Tactic.Grind.VarRename, Mathlib.Lean.Meta, Mathlib.Basic.Nonempty, Mathlib.Data.Rat.BigOperators, Mathlib.MeasureTheory.Measure.OpenPos, Init.Grind.Homo.Int8, Mathlib.NumberTheory.Padics.PadicVal.Defs, Init.Data.Range.Polymorphic.Stream, Lean.Meta.Tactic.Grind.Order, Init.Hints, Init.Data.String.Hashable, Init.Grind.Homo.UInt8, Init.Data.Nat.Control, Mathlib.RingTheory.Ideal.Lattice, Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate, Mathlib.FieldTheory.IntermediateField.Algebraic, Std.Sat.AIG.CachedGates, Std.Time.Time.HourMarker, Std.Do.SPred.SPred, Mathlib.Basic.Finite.Prod, Mathlib.Order.PropInstances, Mathlib.Logic.Function.CompTypeclasses, Mathlib.Lean.Expr.ExtraRecognizers

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 1 | Mathlib.Logic.Equiv.Basic: Equiv.sigmaSigmaSubtype._proof_4 |
| commands | depends on failed declaration (upstream not resolved) | 137 | Mathlib.Order.OmegaCompletePartialOrder: depends on failed OmegaCompletePartialOrder.ContinuousHom.bind |
| match | error | 20 | Mathlib.GroupTheory.Congruence.Defs: error: kernel rejected AddCon.addMonoid._proof_5: Error.TypeMismatch |
| meta | alternate body: dependency outside reference set (oracle guard) | 15 | Mathlib.Geometry.Convex.Cone.Pointed: unavailable local dependency or sorry: PointedCone.ofConeComb.match_1 |
| to_additive | to_additive shared proof | 8 | Mathlib.GroupTheory.Congruence.Defs: to_additive shared proof |
| commands | declaration metadata differs | 6 | Lean.Attributes: declaration metadata differs |
| instances | stuck instance | 6 | Std.WP.Assertion: stuck instance: Std.WP.Assertion.NondetFun |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| terms | Lean.modCast | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| olean | runtime: Lean.Parser.Tactic.grind | 4 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| terms | failed to synthesize instance: SupSet | 4 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: SupSet |
| terms | unavailable field | 4 | Mathlib.Order.OmegaCompletePartialOrder: unavailable field: OmegaCompletePartialOrder.ContinuousHom.ωScottContinuous |
| terms | unknown identifier | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: incomplete compiled result: Unknown identifier `sub_one_mul_padicValNat_choose_eq_sub_sum_digits'` |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| tactics | simp configuration | 3 | Mathlib.Tactic.CategoryTheory.ToApp: simp configuration: arith |
| tactics | simp expression metavariable scope | 3 | Mathlib.Control.Basic: simp expression metavariable scope |
| tactics | unsolved goals | 3 | Mathlib.Analysis.Analytic.Composition: unsolved goals |
| terms | failed to synthesize instance: Max | 3 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Max |
| commands | attribute app_unexpander | 2 | Mathlib.Geometry.Convex.Cone.Pointed: attribute app_unexpander |
| commands | attribute builtin_command_elab | 2 | Lean.Elab.Recall: attribute builtin_command_elab |
| meta | heartbeat limit | 2 | Mathlib.Analysis.Analytic.Composition: heartbeat limit |
| terms | failed to synthesize instance: ContinuousMul | 2 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: ContinuousMul |
| terms | failed to synthesize instance: Min | 2 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Min |
| terms | failed to synthesize instance: OmegaCompletePartialOrder | 2 | Mathlib.Order.OmegaCompletePartialOrder: failed to synthesize instance: OmegaCompletePartialOrder |
| terms | failed to synthesize instance: SeparatelyContinuousMul | 2 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: SeparatelyContinuousMul |
| terms | no coercion to function or sort | 2 | Mathlib.Order.OmegaCompletePartialOrder: no coercion to function or sort |
| to_additive | to_additive nested declaration | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested declaration |
| to_additive | to_additive nested reorder or unfolding | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested reorder or unfolding |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute app_delab | 1 | Mathlib.Probability.ConditionalProbability: attribute app_delab |
| commands | compiled goal uses a definition of its own command | 1 | Mathlib.Order.OmegaCompletePartialOrder: compiled goal uses a definition of its own command |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| match | Lean.Parser.Tactic.match | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.match |
| match | file runtime | 1 | Mathlib.Logic.Equiv.Basic: file runtime: declaration mismatch: Equiv.sigmaSigmaSubtype |
| match | kernel rejected | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein: kernel rejected: Error.TypeMismatch |
| match | type mismatch | 1 | Mathlib.Order.OmegaCompletePartialOrder: type mismatch |
| meta | unassigned declaration metavariable | 1 | Mathlib.Topology.Algebra.Order.Field: unassigned declaration metavariable |
| olean | runtime: Lean.Parser.Tactic.omega | 1 | Mathlib.Analysis.Analytic.Composition: Lean.Parser.Tactic.omega |
| olean | runtime: registered term elaborator | 1 | Mathlib.Topology.Algebra.Group.GroupTopology: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| olean | runtime: simproc: Int.reduceAbs | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceAbs |
| tactics | Lean.Elab.Tactic.Ext.applyExtTheorem | 1 | Mathlib.Analysis.Analytic.Composition: Lean.Elab.Tactic.Ext.applyExtTheorem |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | Tactic `contrapose` failed | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Tactic `contrapose` failed: the goal `padicValInt p a.num = 0 ∨
  padicValNat p a.den = 0` is not of the form `_ → _` or `_ ↔ _`

a : ℚ
p : ℕ
hp : Nat.Prime p
⊢ padicValInt p a.num = 0 ∨ padicValNat p a.den = 0 |
| tactics | could not assign tactic goal | 1 | Mathlib.LinearAlgebra.Orientation: could not assign tactic goal |
| tactics | open native tactic target | 1 | Mathlib.FieldTheory.Fixed: open native tactic target |
| terms | change at | 1 | Mathlib.Analysis.Analytic.Composition: change at |
| terms | delta or unfold at | 1 | Mathlib.Geometry.Convex.Cone.Pointed: delta or unfold at |
| terms | failed to synthesize instance: Bot | 1 | Mathlib.Topology.Algebra.Group.GroupTopology: failed to synthesize instance: Bot |
| terms | failed to synthesize instance: Fintype | 1 | Mathlib.FieldTheory.Fixed: failed to synthesize instance: Fintype |
| terms | failed to synthesize instance: IsTopologicalRing | 1 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: IsTopologicalRing |
| terms | field receiver has no type namespace | 1 | Mathlib.Combinatorics.Matroid.Closure: field receiver has no type namespace |
| terms | function expected | 1 | Mathlib.Control.Basic: function expected |
| terms | generalize at hypotheses | 1 | Init.Data.Iterators.Consumers.Monadic.Access: generalize at hypotheses |
| terms | generalized field receiver type | 1 | Mathlib.Order.OmegaCompletePartialOrder: generalized field receiver type |
| terms | instance synthesis failed | 1 | Mathlib.FieldTheory.Fixed: instance synthesis failed |
| terms | invalid projection | 1 | Mathlib.GroupTheory.Congruence.Defs: invalid projection |
| terms | rcases quotient | 1 | Mathlib.GroupTheory.Congruence.Defs: rcases quotient |
| terms | rwa rewritten local identity | 1 | Mathlib.FieldTheory.Fixed: rwa rewritten local identity |
| terms | unknown constant | 1 | Mathlib.Data.List.Forall2: incomplete compiled result: Unknown constant `List.Forall₂.length_eq` |
| terms | wildcard alternative with variables | 1 | Mathlib.FieldTheory.Fixed: wildcard alternative with variables |
| to_additive | to_additive simp auxiliary unfolding | 1 | Mathlib.GroupTheory.Congruence.Defs: to_additive simp auxiliary unfolding |

800 reference declarations were not reached; 0 were unverified because a comparison did not finish. 44 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 2 / 11 | no | ok | — |
| Mathlib.Tactic.DefEqAbuse | 62 / 72 | no | ok | unsupported: Lean.Parser.Command.elab |
| Mathlib.Order.OmegaCompletePartialOrder | 153 / 263 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 15 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 5 / 12 | no | ok | unsupported: mutual declaration modifiers |
| Mathlib.SetTheory.Cardinal.Subfield | 18 / 20 | no | ok | unsupported: file runtime timeout |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 65 / 114 | no | ok | unsupported: depends on failed padicValRat.min_le_padicValRat_add |
| Std.Data.HashSet.RawDecidableEquiv | 2 / 2 | yes | ok | — |
| Init.Data.Queue | 30 / 30 | yes | ok | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 8 / 8 | yes | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 107 / 142 | no | ok | unsupported: depends on failed ConvexCone.toPointedCone |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 22 / 22 | yes | ok | — |
| Mathlib.Dynamics.FixedPoints.Defs | 9 / 9 | yes | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 5 / 22 | no | ok | unsupported: depends on failed Mathlib.Tactic.CategoryTheory.ToApp.toCatExpr |
| Mathlib.Analysis.Analytic.Composition | 81 / 150 | no | ok | unsupported: depends on failed AnalyticWithinAt.comp |
| Mathlib.Util.DelabNonCanonical | 9 / 9 | yes | ok | — |
| Mathlib.Util.Tactic | 5 / 5 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Arith.Linear | 15 / 15 | yes | ok | — |
| Mathlib.Logic.Equiv.Basic | 215 / 357 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Nat.Power2.Basic | 7 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 22 / 22 | yes | ok | — |
| Mathlib.GroupTheory.Congruence.Defs | 238 / 434 | no | ok | unexpected declaration |
| Init.Data.Iterators.Consumers.Monadic.Access | 30 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 26 / 26 | yes | ok | — |
| Lean.ResolveName | 120 / 122 | no | ok | — |
| Std.Time.Date.Unit.Weekday | 88 / 96 | no | ok | — |
| Mathlib.Probability.ConditionalProbability | 48 / 52 | no | ok | unsupported: Lean.guardMsgsCmd |
| Mathlib.Lean.Meta | 15 / 15 | yes | ok | — |
| Mathlib.Basic.Nonempty | 69 / 69 | yes | ok | — |
| Mathlib.FieldTheory.Fixed | 60 / 80 | no | ok | unsupported: depends on failed FixedPoints.rank_le_card |
| Init.Data.Order.PackageFactories | 278 / 280 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Topology.Algebra.Order.Field | 31 / 50 | no | ok | unsupported: depends on failed Filter.Tendsto.div_atTop |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 48 / 50 | no | ok | — |
| Mathlib.Data.Rat.BigOperators | 8 / 8 | yes | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 53 / 53 | yes | ok | — |
| Mathlib.Algebra.Group.WithOne.Map | 17 / 26 | no | ok | unexpected declaration |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 92 / 98 | no | ok | — |
| Std.WP.Assertion | 30 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 45 / 56 | no | ok | — |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 208 / 251 | no | ok | unexpected declaration |
| Mathlib.Control.Basic | 57 / 62 | no | ok | — |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 10 / 10 | yes | ok | — |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 66 / 68 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0 / 5 | no | ok | unsupported: mixed mutual declarations |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 5 / 14 | no | ok | unsupported: depends on failed Convexity.StdSimplex.topologicalSpace |
| Init.Data.Range.Polymorphic.Stream | 9 / 9 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Order | 10 / 10 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 4 / 8 | no | ok | error: 1669: application conclusion does not unify with target |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 8 / 10 | no | ok | — |
| Init.Hints | 1 / 1 | yes | ok | — |
| Init.Data.String.Hashable | 9 / 9 | yes | ok | — |
| Init.Grind.Homo.UInt8 | 3 / 3 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 30 / 34 | no | ok | — |
| Init.Data.Nat.Control | 41 / 41 | yes | ok | — |
| Lean.Data.Lsp.LanguageFeatures | 1893 / 1898 | no | ok | unsupported: partial non-definition |
| Lean.Attributes | 286 / 293 | no | ok | — |
| Mathlib.RingTheory.Ideal.Lattice | 19 / 19 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 16 / 16 | yes | ok | — |
| Init.Omega.LinearCombo | 78 / 81 | no | ok | unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| Mathlib.LinearAlgebra.Orientation | 64 / 72 | no | ok | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 35 / 35 | yes | ok | — |
| Mathlib.Control.Traversable.Basic | 67 / 74 | no | ok | — |
| Std.Sat.AIG.CachedGates | 10 / 10 | yes | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 106 / 293 | no | ok | unsupported: postponed simp argument |
| Std.Time.Time.HourMarker | 43 / 43 | yes | ok | — |
| Init.Data.Array.MinMax | 81 / 89 | no | ok | unexpected declaration |
| Std.Do.SPred.SPred | 93 / 93 | yes | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 23 / 24 | no | ok | — |
| Mathlib.Topology.Algebra.Group.GroupTopology | 83 / 140 | no | ok | unexpected declaration |
| Mathlib.Basic.Finite.Prod | 42 / 42 | yes | ok | — |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 67 / 77 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.Probability.UniformOn | 35 / 36 | no | ok | — |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 36 / 36 | yes | ok | — |
| Mathlib.Data.List.Forall2 | 130 / 141 | no | ok | — |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 20 / 20 | yes | ok | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 5 / 5 | yes | ok | — |

## Reproduce

Frontend base: `670a3098ffec610340ab6021f866baeb7d2c836b`. Lean: Lean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `b24068d7432f6b53afd378202fd1f330a29019c902f33907609a280c8aaf0c94`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 670a3098ffec610340ab6021f866baeb7d2c836b --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
