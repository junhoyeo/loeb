# Strict library survey

**5,423 / 6,979 declarations matched (77.7%); 27 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

**Median strict share per file: 90.5%** across 77 nonempty files. **Without the largest file: 3,530 / 5,081 (69.5%)** across the other 79 files. Largest by Lean declaration count: `Lean.Data.Lsp.LanguageFeatures` (1,898). Empty files have no per-file share; nonempty files with no verified matches count as zero.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 627 | 94.6% | 7 | 0 | 0 |
| Std | 12 | 593 | 408 | 68.8% | 3 | 16 | 8 |
| Lean | 10 | 2387 | 2320 | 97.2% | 3 | 0 | 0 |
| Mathlib | 45 | 3336 | 2068 | 62.0% | 14 | 10 | 1 |
| Init + Std | 25 | 1256 | 1035 | 82.4% | 10 | 16 | 8 |
| All | 80 | 6979 | 5423 | 77.7% | 27 | 26 | 9 |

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

Measured differently: `90d6d05`: Lean's default options for the Mathlib references; 120 s per file.

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 2,686; same term, other binder names: 2,737; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 0; same type and the kernel accepts the value: 35; different type: 26; unsupported: 339; error: 83; not reached: 1,073.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 9 |
| b: definitionally equal type | 17 |
| c: depends on failed declaration | 0 |
| unchecked type comparison | 0 |

Alarm outcomes: ill-typed: 6; unequal: 3. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

**a: kernel type alarm**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSigmaSubtype._proof_4 | unequal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.consₘ.eq_1 | ill-typed | (kernel) application type mismatch |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.containsₘ.eq_1 | ill-typed | (kernel) application type mismatch |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.eraseₘaux.eq_1 | ill-typed | (kernel) application type mismatch |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.get?ₘ.eq_1 | ill-typed | (kernel) application type mismatch |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.getKey?ₘ.eq_1 | ill-typed | (kernel) application type mismatch |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.replaceₘ._proof_1 | unequal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.replaceₘ._proof_2 | unequal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.replaceₘ.eq_1 | ill-typed | (kernel) application type mismatch |

**b: definitionally equal type**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.injEq | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.injEq | equal | — |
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
| Mathlib.Algebra.Order.Module.PositiveLinearMap | PositiveLinearMap.instAdd._proof_1 | equal | — |

For category (c) the strict driver must have reported an earlier failed declaration, and its reference constant must be absent from the candidate type and replaced by a same-named implicit binder. Generated siblings inherit that witness only across explicit type or inductive-family links in the same source command. A generated name or an earlier error by itself does not suppress an alarm. A `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.

## Cross-library root priorities

**1,258 unique declarations attributed to 287 observed roots.** 1,197 come from failed commands, 16 from dependent kernel terms, and 45 from source left unvisited after a terminal stop. 263 other nonmatching declarations lack a traced root; 0 were not verified.

An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | terms | unavailable field | 133 | 133 | 0 | 0 | 42 | Mathlib.Combinatorics.Matroid.Closure:180 · IsFlat.closure · error: 8971: unavailable field: Matroid.subset_closure<br>Mathlib.Order.OmegaCompletePartialOrder:588 · continuous · error: 22404: unavailable field: OmegaCompletePartialOrder.ContinuousHom.ωScottContinuous<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:357 · lt_sum_of_lt · error: 15937: unavailable field: Function.lt_add_of_lt |
| 2 | olean | runtime: Lean.Parser.Tactic.grind | 101 | 101 | 0 | 0 | 4 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.GroupTheory.Congruence.Defs:523 · comap_comp · unsupported: Lean.Parser.Tactic.grind<br>Mathlib.Logic.Equiv.Basic:802 · piCongrLeft' · unsupported: Lean.Parser.Tactic.grind |
| 3 | tactics | open native tactic target | 72 | 72 | 0 | 0 | 6 | Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: open native tactic target<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:258 · support_esymm'' · unsupported: open native tactic target<br>Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · unsupported: open native tactic target |
| 4 | terms | field receiver has no type namespace | 60 | 60 | 0 | 0 | 32 | Mathlib.Combinatorics.Matroid.Closure:877 · spanning_iff_exists_isBase_subset' · error: 45133: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:387 · Indep.notMem_closure_iff · error: 19369: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:961 · isBase_iff_minimal_spanning · error: 49280: field receiver has no type namespace |
| 5 | terms | named projection argument | 49 | 49 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: named projection argument |
| 6 | parser | could not parse command | 46 | 1 | 0 | 45 | 1 | Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: command at byte 3359; furthest token at byte 3526 |
| 7 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 39 | 39 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.SetTheory.Cardinal.SchroederBernstein:112 · min_injective · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.FieldTheory.Fixed:133 · linearIndependent_smul_of_linearIndependent · unsupported: simproc: ExistsAndEq.existsAndEq |
| 8 | match | file runtime | 37 | 37 | 0 | 0 | 4 | Mathlib.GroupTheory.Congruence.Defs:357 · Con.instCompleteLattice · unsupported: file runtime: declaration mismatch: Con.toSetoid_inj._simp_1<br>Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: file runtime: declaration mismatch: GroupTopology.toTopologicalSpace_le._simp_1<br>Mathlib.Logic.Equiv.Basic:519 · coe_subtypeEquivCodomain_symm · unsupported: file runtime: declaration mismatch: Equiv.sigmaSigmaSubtype._proof_5 |
| 9 | olean | unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 33 | 33 | 0 | 0 | 4 | Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic<br>Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic<br>Mathlib.LinearAlgebra.Orientation:213 · eq_or_eq_neg_of_isEmpty · unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic |
| 10 | match | local recursion captures a let declaration | 33 | 33 | 0 | 0 | 1 | Lean.ResolveName:187 · resolveGlobalName · unsupported: local recursion captures a let declaration |
| 11 | olean | runtime: simproc: UInt64.reduceToNat | 30 | 30 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:97 · bucket_updateBucket · unsupported: simproc: UInt64.reduceToNat |
| 12 | commands | attribute to_fun | 28 | 28 | 0 | 0 | 7 | Mathlib.Order.OmegaCompletePartialOrder:314 · ωScottContinuous.const · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun |
| 13 | match | error | 27 | 20 | 7 | 0 | 20 | Mathlib.GroupTheory.Congruence.Defs:613 · AddCon.addMonoid · unsupported: error: kernel rejected AddCon.addMonoid._proof_5: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:654 · AddCon.neg · unsupported: error: kernel rejected AddCon.neg: Error.TypeMismatch<br>Mathlib.GroupTheory.Congruence.Defs:659 · AddCon.sub · unsupported: error: kernel rejected AddCon.sub: Error.TypeMismatch |
| 14 | terms | Lean.modCast | 27 | 27 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:607 · padicValNat_factorial · unsupported: Lean.modCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:651 · padicValNat_choose · unsupported: Lean.modCast |
| 15 | olean | Mathlib.Tactic.Abel.abelNF | 26 | 26 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:394 · toSubmodule · unsupported: Mathlib.Tactic.Abel.abelNF |
| 16 | terms | no coercion to function or sort | 23 | 23 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:399 · conGen_eq · error: 18466: no coercion to function or sort<br>Mathlib.Order.OmegaCompletePartialOrder:711 · ωSup_apply_ωSup · error: 26784: no coercion to function or sort |
| 17 | terms | failed to synthesize instance: BoundedOrder | 20 | 20 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · error: 0: failed to synthesize instance: BoundedOrder |
| 18 | commands | attribute norm_cast | 18 | 18 | 0 | 0 | 12 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.Geometry.Convex.Cone.Pointed:252 · toConvexCone_map · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast |
| 19 | terms | incomplete compiled result | 18 | 18 | 0 | 0 | 4 | Mathlib.Data.List.Forall2:136 · Forall₂.length_eq · error: 5360: incomplete compiled result<br>Mathlib.Combinatorics.Matroid.Closure:499 · closure_iInter_eq_iInter_closure_of_iUnion_indep · error: 0: incomplete compiled result<br>Mathlib.Combinatorics.Matroid.Closure:605 · indep_iff_forall_notMem_closure_sdiff · error: 31613: incomplete compiled result |
| 20 | tactics | unsolved goals | 17 | 17 | 0 | 0 | 6 | Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: unsolved goals<br>Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · error: 12227: unsolved goals<br>Mathlib.Logic.Equiv.Basic:477 · sigmaSigmaSubtypeEq_apply · error: 20460: unsolved goals |
| 21 | terms | unknown identifier | 16 | 16 | 0 | 0 | 5 | Mathlib.Control.Traversable.Basic:161 · comp · error: 6047: unknown identifier: functor_norm<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:435 · pow · error: 19052: unknown identifier: push_cast<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:142 · toLinearMap_inj · error: 5511: unknown identifier: toLinearMap_injective.eq_iff |
| 22 | match | local recursion termination hint | 16 | 16 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:33 · blastExtract · unsupported: local recursion termination hint |
| 23 | commands | compiled goal uses a definition of its own command | 15 | 15 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: compiled goal uses a definition of its own command |
| 24 | match | recursion that is not structural | 15 | 15 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: recursion that is not structural: failed to eliminate recursive application |
| 25 | meta | unsolved metavariable | 15 | 15 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · error: 4218: unsolved metavariable |
| 26 | terms | indexed rcases | 13 | 13 | 0 | 0 | 3 | Mathlib.Data.List.Forall2:278 · sublistForall₂_iff · unsupported: indexed rcases<br>Mathlib.GroupTheory.Congruence.Defs:746 · induction_on_units · unsupported: indexed rcases<br>Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 27 | tactics | Lean.Elab.Tactic.Ext.applyExtTheorem | 13 | 13 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:1022 · sigma_composition_eq_iff · unsupported: Lean.Elab.Tactic.Ext.applyExtTheorem |
| 28 | tactics | simp configuration | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith |
| 29 | to_additive | to_additive shared proof | 11 | 8 | 3 | 0 | 8 | Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap · unsupported: to_additive shared proof<br>Mathlib.GroupTheory.Congruence.Defs:691 · AddCon.addGroup · unsupported: to_additive shared proof<br>Mathlib.GroupTheory.Congruence.Defs:505 · AddCon.comap._proof_2 · unsupported: to_additive shared proof |
| 30 | match | non-unary well-founded measure | 11 | 11 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:55 · go_get_aux · unsupported: non-unary well-founded measure |
| 31 | meta | abstracting a proof with a delayed metavariable | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · unsupported: abstracting a proof with a delayed metavariable |
| 32 | tactics | No goals to be solved | 10 | 10 | 0 | 0 | 3 | Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · error: 3389: No goals to be solved<br>Mathlib.Probability.UniformOn:176 · uniformOn_union · error: 7801: No goals to be solved<br>Mathlib.Probability.UniformOn:187 · uniformOn_disjoint_union · error: 9196: No goals to be solved |
| 33 | commands | Lean.Parser.Command.elab | 10 | 10 | 0 | 0 | 2 | Mathlib.Tactic.DefEqAbuse:360 · Mathlib.Tactic.DefEqAbuse.defeqAbuse · unsupported: Lean.Parser.Command.elab<br>Mathlib.Tactic.CategoryTheory.ToApp:150 · Mathlib.Tactic.CategoryTheory.ToApp.«termTo_app_of%_» · unsupported: Lean.Parser.Command.elab |
| 34 | terms | delta or unfold at | 10 | 10 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:136 · _root_.ConvexCone.toPointedCone · unsupported: delta or unfold at |
| 35 | commands | attribute mono | 9 | 9 | 0 | 0 | 3 | Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:543 · apply_mono · unsupported: attribute mono |
| 36 | commands | attribute builtin_command_elab | 9 | 9 | 0 | 0 | 2 | Lean.Elab.Recall:44 · elabRecall · unsupported: attribute builtin_command_elab<br>Lean.Elab.Recall:33 · elabRecall? · unsupported: attribute builtin_command_elab |
| 37 | commands | attribute | 9 | 9 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:343 · finrank_eq_card · unsupported: attribute  |
| 38 | instances | stuck coercion | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:277 · ωScottContinuous.map_ωSup · unsupported: stuck coercion: Monotone<br>Mathlib.Order.OmegaCompletePartialOrder:269 · ωScottContinuous.isLUB · unsupported: stuck coercion: Monotone |
| 39 | match | type mismatch | 8 | 8 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:525 · ofFun · error: 19719: type mismatch<br>Mathlib.Order.OmegaCompletePartialOrder:280 · ωScottContinuous_iff_monotone_map_ωSup · error: 10661: type mismatch |
| 40 | terms | failed to synthesize instance: Bot | 8 | 8 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:383 · toSetoid_bot · error: 0: failed to synthesize instance: Bot<br>Mathlib.Topology.Algebra.Group.GroupTopology:111 · toTopologicalSpace_bot · error: 0: failed to synthesize instance: Bot |
| 41 | terms | fields missing: bot | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · error: 3867: fields missing: bot |
| 42 | commands | mutual declaration modifiers | 7 | 7 | 0 | 0 | 1 | Lean.Compiler.LCNF.Renaming:35 · FunDecl.applyRenaming · unsupported: mutual declaration modifiers |
| 43 | terms | failed to synthesize instance: OmegaCompletePartialOrder | 7 | 7 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:663 · ωSup · error: 0: failed to synthesize instance: OmegaCompletePartialOrder |
| 44 | commands | scoped or local attribute | 6 | 6 | 0 | 0 | 8 | Mathlib.Logic.Equiv.Basic:444 · Equiv.sigmaAssoc.eq_1 · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute |
| 45 | tactics | simp expression metavariable scope | 6 | 6 | 0 | 0 | 4 | Mathlib.Control.Basic:78 · fish_pure · unsupported: simp expression metavariable scope<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:370 · rename_psum · unsupported: simp expression metavariable scope<br>Mathlib.Control.Basic:82 · fish_pipe · unsupported: simp expression metavariable scope |
| 46 | terms | instance key function telescope | 6 | 6 | 0 | 0 | 4 | Mathlib.Analysis.Analytic.Composition:350 · id_apply_one · unsupported: instance key function telescope<br>Mathlib.Analysis.Analytic.Composition:362 · id_apply_of_one_lt · unsupported: instance key function telescope<br>Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: instance key function telescope |
| 47 | terms | failed to synthesize instance: SupSet | 6 | 6 | 0 | 0 | 3 | Mathlib.GroupTheory.Congruence.Defs:483 · sSup_def · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:462 · conGen_sSup · error: 0: failed to synthesize instance: SupSet<br>Mathlib.GroupTheory.Congruence.Defs:465 · conGen_iSup · error: 0: failed to synthesize instance: SupSet |
| 48 | terms | failed to synthesize instance: Min | 6 | 6 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:374 · coe_inf · error: 0: failed to synthesize instance: Min<br>Mathlib.GroupTheory.Congruence.Defs:391 · inf_iff_and · error: 0: failed to synthesize instance: Min |
| 49 | to_additive | to_additive nested reorder or unfolding | 6 | 2 | 4 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:591 · AddCon.instNSMulQuotientNat · unsupported: to_additive nested reorder or unfolding<br>Mathlib.GroupTheory.Congruence.Defs:684 · AddCon.instZSMul · unsupported: to_additive nested reorder or unfolding |
| 50 | commands | local Lean.Parser.Command.attribute | 6 | 6 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:80 · topologicalSpace · unsupported: local Lean.Parser.Command.attribute |
| 51 | terms | failed to synthesize instance: Top | 6 | 6 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:382 · toSetoid_top · error: 0: failed to synthesize instance: Top |
| 52 | instances | stuck instance | 5 | 5 | 0 | 0 | 5 | Std.WP.Assertion:94 · NondetFun.evalsTo_apply_1 · unsupported: stuck instance: Std.WP.Assertion.NondetFun<br>Std.WP.Assertion:99 · NondetFun.evalsTo_apply_2 · unsupported: stuck instance: Std.WP.Assertion.NondetFun<br>Std.WP.Assertion:104 · NondetFun.evalsTo_apply_3 · unsupported: stuck instance: Std.WP.Assertion.NondetFun |
| 53 | terms | failed to synthesize instance: Max | 5 | 5 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:468 · sup_def · error: 0: failed to synthesize instance: Max<br>Mathlib.GroupTheory.Congruence.Defs:459 · conGen_sup · error: 0: failed to synthesize instance: Max |
| 54 | terms | failed to synthesize instance: SeparatelyContinuousMul | 5 | 5 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:309 · comap_mulLeft_nhdsGT_zero · error: 0: failed to synthesize instance: SeparatelyContinuousMul<br>Mathlib.Topology.Algebra.Order.Field:271 · tendsto_const_mul_zpow_atTop_zero · error: 0: failed to synthesize instance: SeparatelyContinuousMul |
| 55 | olean | runtime: Lean.Parser.Tactic.omega | 5 | 5 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:1102 · length_sigmaCompositionAux · unsupported: Lean.Parser.Tactic.omega |
| 56 | tactics | postponed simp argument | 5 | 5 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:176 · subset_closure · unsupported: postponed simp argument |
| 57 | terms | mixed mutual declarations | 5 | 5 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas:29 · go_Inv_of_Inv · unsupported: mixed mutual declarations |
| 58 | terms | rwa rewritten local identity | 5 | 5 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:229 · irreducible_aux · unsupported: rwa rewritten local identity |
| 59 | terms | failed to synthesize instance: ContinuousMul | 4 | 4 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Order.Field:213 · Filter.Tendsto.div_atTop · error: 0: failed to synthesize instance: ContinuousMul<br>Mathlib.Topology.Algebra.Order.Field:218 · Filter.Tendsto.div_atBot · error: 0: failed to synthesize instance: ContinuousMul |
| 60 | terms | kind of the parser alias noWs | 4 | 4 | 0 | 0 | 2 | Mathlib.Probability.ConditionalProbability:78 · ProbabilityTheory.«term__[\|_]» · unsupported: kind of the parser alias noWs<br>Mathlib.Probability.ConditionalProbability:81 · ProbabilityTheory.«term__[_\|_]» · unsupported: kind of the parser alias noWs |
| 61 | to_additive | to_additive nested declaration | 4 | 2 | 2 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:214 · AddCon.instDecidableEqQuotientOfDecidableCoeForallProp · unsupported: to_additive nested declaration<br>Mathlib.GroupTheory.Congruence.Defs:584 · AddCon.nsmul · unsupported: to_additive nested declaration |
| 62 | commands | file runtime | 4 | 4 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:364 · gc_ofSubmodule_lineal · unsupported: file runtime: compiled command added a different declaration set: _private.Mathlib.Geometry.Convex.Cone.Pointed.0._aux_Mathlib_Geometry_Convex_Cone_Pointed___macroRules__private_Mathlib_Geometry_Convex_Cone_Pointed_0_termR≥0_1 |
| 63 | match | Lean.Parser.Tactic.match | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:159 · forall₂_zip · unsupported: Lean.Parser.Tactic.match |
| 64 | match | local recursive binder result type | 4 | 4 | 0 | 0 | 1 | Mathlib.Lean.Meta:39 · intros! · unsupported: local recursive binder result type |
| 65 | meta | unassigned declaration metavariable | 4 | 4 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:110 · IsTopologicalRing.of_norm · unsupported: unassigned declaration metavariable |
| 66 | tactics | Tactic `contrapose` failed | 4 | 4 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:377 · num_or_den_zero_padicVal · error: 0: Tactic `contrapose` failed: the goal `padicValInt p a.num = 0 ∨
  padicValNat p a.den = 0` is not of the form `_ → _` or `_ ↔ _`

a : ℚ
p : ℕ
hp : Nat.Prime p
⊢ padicValInt p a.num = 0 ∨ padicValNat p a.den = 0 |
| 67 | terms | application conclusion does not unify with target | 4 | 4 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:48 · Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 · error: 1669: application conclusion does not unify with target |
| 68 | terms | partial non-definition | 4 | 4 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:361 · Lean.Lsp.instToJsonDocumentSymbol · unsupported: partial non-definition |
| 69 | commands | expected unhygienic identifier | 3 | 3 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:106 · UniqueDiffWithinAt.mono · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Calculus.TangentCone.Basic:113 · UniqueDiffWithinAt.closure · unsupported: expected unhygienic identifier |
| 70 | olean | runtime: simproc: Nat.reduceDvd | 3 | 3 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceDvd<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:534 · Nat.log_ne_padicValNat_succ · unsupported: simproc: Nat.reduceDvd |
| 71 | olean | runtime: 0.MacroMethods.expandMacro? | 3 | 3 | 0 | 0 | 1 | Lean.Attributes:121 · getAttrParamOptPrio · unsupported: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? |
| 72 | olean | runtime: lean_string_isempty | 3 | 3 | 0 | 0 | 1 | Init.Omega.LinearCombo:52 · Lean.Omega.LinearCombo.instToString · unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| 73 | terms | `fun_prop` was unable to prove `∀ (i : ι₂), Continuous[topologicalSpaceInduced i ι₁, inst✝³] fun t => (map f t).weights i`

Issues:
  No theorems found for `Finsupp.mapDomain` in order to prove `Continuous[?inst✝, inst✝³] fun t5 => (Finsupp.mapDomain f t5) i`
  No theorems found for `Finsupp.mapDomain` in order to prove `Continuous[topologicalSpaceInduced R ι₁, inst✝³] fun t => (Finsupp.mapDomain f t.weights) i` | 3 | 3 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:70 · continuous_map · error: 2755: `fun_prop` was unable to prove `∀ (i : ι₂), Continuous[topologicalSpaceInduced i ι₁, inst✝³] fun t => (map f t).weights i`

Issues:
  No theorems found for `Finsupp.mapDomain` in order to prove `Continuous[?inst✝, inst✝³] fun t5 => (Finsupp.mapDomain f t5) i`
  No theorems found for `Finsupp.mapDomain` in order to prove `Continuous[topologicalSpaceInduced R ι₁, inst✝³] fun t => (Finsupp.mapDomain f t.weights) i` |
| 74 | commands | Lean.Parser.Command.elab_rules | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.DefEqAbuse:444 · Mathlib.Tactic.DefEqAbuse._aux_Mathlib_Tactic_DefEqAbuse___elabRules_Mathlib_Tactic_DefEqAbuse_defeqAbuseCmd_1 · unsupported: Lean.Parser.Command.elab_rules |
| 75 | olean | runtime: registered term elaborator | 2 | 2 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:146 · toTopologicalSpace_iInf · unsupported: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| 76 | tactics | Lean.Parser.Tactic.symm | 2 | 2 | 0 | 0 | 1 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:393 · msymm_one · unsupported: Lean.Parser.Tactic.symm |
| 77 | tactics | simp made no progress | 2 | 2 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:460 · sigmaSigmaSubtype_symm_apply · error: 19535: simp made no progress |
| 78 | tactics | simp theorem on a projection | 2 | 2 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:413 · Indep.insert_sdiff_indep_iff · unsupported: simp theorem on a projection |
| 79 | terms | change at | 2 | 2 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:1034 · sigma_pi_composition_eq_iff · unsupported: change at |
| 80 | terms | file runtime timeout | 2 | 2 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.Subfield:74 · cardinalMk_closure_le_max · unsupported: file runtime timeout |
| 81 | terms | invalid projection | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:532 · comap_injective · error: 0: invalid projection |
| 82 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · error: 11504: unknown or ambiguous declaration: ωScottContinuous_iff_map_ωSup_of_orderHom |
| 83 | terms | unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · error: 11013: unknown or ambiguous declaration: ωScottContinuous_iff_monotone_map_ωSup |
| 84 | commands | attribute app_unexpander | 1 | 1 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: attribute app_unexpander |
| 85 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 86 | olean | runtime: simproc: Int.reduceAbs | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: simproc: Int.reduceAbs |
| 87 | simps | file runtime: compiled command rejected: Invalid simp lemma PositiveLinearMap.id_apply. Structure PositiveLinearMap does not have projection apply.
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
| 88 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 89 | terms | failed to synthesize instance: IsTopologicalRing | 1 | 1 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:305 · IsStrictOrderedRing.toIsTopologicalDivisionRing · error: 0: failed to synthesize instance: IsTopologicalRing |
| 90 | terms | failed to synthesize instance: Lean.ToJson | 1 | 1 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:372 · Lean.Lsp.instToJsonDocumentSymbolResult · error: 0: failed to synthesize instance: Lean.ToJson |
| 91 | terms | function expected | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:214 · CommApplicative.commutative_map · error: 0: function expected |
| 92 | terms | generalize at hypotheses | 1 | 1 | 0 | 0 | 1 | Init.Data.Iterators.Consumers.Monadic.Access:49 · IterM.not_isPlausibleNthOutputStep_yield · unsupported: generalize at hypotheses |
| 93 | terms | unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq | 1 | 1 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · error: 44324: unknown or ambiguous declaration: AnalyticAt.fun_comp_of_eq |
| 94 | to_additive | to_additive simp auxiliary unfolding | 1 | 1 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:626 · AddCon.map_of_add_left_rel_zero · unsupported: to_additive simp auxiliary unfolding |
| 95 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 96 | tactics | Lean.Parser.Tactic.nativeDecide | 0 | 0 | 0 | 0 | 2 | Lean.Data.Lsp.LanguageFeatures:470 · (unnamed command) · unsupported: Lean.Parser.Tactic.nativeDecide<br>Lean.Data.Lsp.LanguageFeatures:501 · (unnamed command) · unsupported: Lean.Parser.Tactic.nativeDecide |
| 97 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:733 · (unnamed command) · error: 34343: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 33 | elabRecall? | unsupported: attribute builtin_command_elab | 2 |
| Mathlib.Tactic.DefEqAbuse | 360 | Mathlib.Tactic.DefEqAbuse.defeqAbuse | unsupported: Lean.Parser.Command.elab | 8 |
| Mathlib.Order.OmegaCompletePartialOrder | 84 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 45 | schroeder_bernstein_of_rel | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 9 |
| Lean.Compiler.LCNF.Renaming | 35 | FunDecl.applyRenaming | unsupported: mutual declaration modifiers | 7 |
| Mathlib.SetTheory.Cardinal.Subfield | 74 | cardinalMk_closure_le_max | unsupported: file runtime timeout | 2 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 137 | neg | unsupported: simproc: Int.reduceAbs | 1 |
| Std.Data.HashSet.RawDecidableEquiv | — | — | complete match | — |
| Init.Data.Queue | — | — | complete match | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | — | — | complete match | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 136 | _root_.ConvexCone.toPointedCone | unsupported: delta or unfold at | 10 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | — | — | complete match | — |
| Mathlib.Dynamics.FixedPoints.Defs | — | — | complete match | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 48 | toCatExpr | unsupported: recursion that is not structural: failed to eliminate recursive application | 15 |
| Mathlib.Analysis.Analytic.Composition | 129 | removeZero_applyComposition | unsupported: instance key function telescope | 1 |
| Mathlib.Util.DelabNonCanonical | — | — | complete match | — |
| Mathlib.Util.Tactic | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Arith.Linear | — | — | complete match | — |
| Mathlib.Logic.Equiv.Basic | 444 | Equiv.sigmaAssoc.eq_1 | unsupported: scoped or local attribute | 3 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | — | — | complete match | — |
| Mathlib.GroupTheory.Congruence.Defs | 214 | AddCon.instDecidableEqQuotientOfDecidableCoeForallProp | unsupported: to_additive nested declaration | 2 |
| Init.Data.Iterators.Consumers.Monadic.Access | 49 | IterM.not_isPlausibleNthOutputStep_yield | unsupported: generalize at hypotheses | 1 |
| Lean.Meta.Tactic.Grind.VarRename | — | — | complete match | — |
| Lean.ResolveName | 187 | resolveGlobalName | unsupported: local recursion captures a let declaration | 33 |
| Std.Time.Date.Unit.Weekday | — | — | no failing command observed | — |
| Mathlib.Probability.ConditionalProbability | 78 | ProbabilityTheory.«term__[\|_]» | unsupported: kind of the parser alias noWs | 2 |
| Mathlib.Lean.Meta | 39 | intros! | unsupported: local recursive binder result type | 4 |
| Mathlib.Basic.Nonempty | — | — | complete match | — |
| Mathlib.FieldTheory.Fixed | 133 | linearIndependent_smul_of_linearIndependent | unsupported: simproc: ExistsAndEq.existsAndEq | 5 |
| Init.Data.Order.PackageFactories | 512 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Topology.Algebra.Order.Field | 110 | IsTopologicalRing.of_norm | unsupported: unassigned declaration metavariable | 4 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 210 | exists_mem_iterate_mem_of_measure_univ_lt_mul_measure | unsupported: simproc: ExistsAndEq.existsAndEq | 2 |
| Mathlib.Data.Rat.BigOperators | 24 | cast_list_sum | unsupported: attribute norm_cast | 1 |
| Mathlib.MeasureTheory.Measure.OpenPos | — | — | complete match | — |
| Mathlib.Algebra.Group.WithOne.Map | — | — | no failing command observed | — |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 258 | support_esymm'' | unsupported: open native tactic target | 6 |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 106 | UniqueDiffWithinAt.mono | unsupported: expected unhygienic identifier | 2 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 97 | bucket_updateBucket | unsupported: simproc: UInt64.reduceToNat | 30 |
| Mathlib.Control.Basic | 78 | fish_pure | unsupported: simp expression metavariable scope | 2 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 58 | eq_zero_iff | unsupported: simproc: Nat.reduceDvd | 2 |
| Std.Data.TreeSet.Raw | — | — | no failing command observed | — |
| Init.Data.Nat.Div.Lemmas | 192 | add_div_of_dvd_add_add_one | unsupported: open native tactic target | 3 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 29 | go_Inv_of_Inv | unsupported: mixed mutual declarations | 5 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 51 | continuous_map_weights_apply | unsupported: open native tactic target | 2 |
| Init.Data.Range.Polymorphic.Stream | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Order | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 48 | Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.eq_1 | error: 1669: application conclusion does not unify with target | 4 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 21 | map_isUnit_iff | unsupported: open native tactic target | 5 |
| Init.Hints | — | — | complete match | — |
| Init.Data.String.Hashable | — | — | complete match | — |
| Init.Grind.Homo.UInt8 | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 33 | blastExtract | unsupported: local recursion termination hint | 16 |
| Init.Data.Nat.Control | — | — | complete match | — |
| Lean.Data.Lsp.LanguageFeatures | 361 | Lean.Lsp.instToJsonDocumentSymbol | unsupported: partial non-definition | 4 |
| Lean.Attributes | 121 | getAttrParamOptPrio | unsupported: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? | 3 |
| Mathlib.RingTheory.Ideal.Lattice | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 55 | go_get_aux | unsupported: non-unary well-founded measure | 11 |
| Init.Omega.LinearCombo | 52 | Lean.Omega.LinearCombo.instToString | unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty | 3 |
| Mathlib.LinearAlgebra.Orientation | 213 | eq_or_eq_neg_of_isEmpty | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 4 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | — | — | complete match | — |
| Mathlib.Control.Traversable.Basic | 161 | comp | error: 6047: unknown identifier: functor_norm | 7 |
| Std.Sat.AIG.CachedGates | — | — | complete match | — |
| Mathlib.Combinatorics.Matroid.Closure | 103 | IsFlat.iInter | unsupported: named projection argument | 49 |
| Std.Time.Time.HourMarker | — | — | complete match | — |
| Init.Data.Array.MinMax | — | — | no failing command observed | — |
| Std.Do.SPred.SPred | — | — | no failing command observed | — |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 18 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 103 | GroupTopology.instBot | unsupported: file runtime: declaration mismatch: GroupTopology.toTopologicalSpace_le._simp_1 | 8 |
| Mathlib.Basic.Finite.Prod | — | — | complete match | — |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 87 | (unnamed command) | unsupported: Lean.Parser.Command.initialize_simps_projections | 0 |
| Mathlib.Probability.UniformOn | 176 | uniformOn_union | error: 7801: No goals to be solved | 2 |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | — | — | complete match | — |
| Mathlib.Data.List.Forall2 | 33 | List.forall₂_iff | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 |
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
| Mathlib.Analysis.Analytic.Composition | 8055 | 62 |
| Mathlib.LinearAlgebra.Orientation | 6162 | 33 |
| Mathlib.Probability.UniformOn | 5853 | 29 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 5829 | 44 |
| Mathlib.MeasureTheory.Measure.OpenPos | 5480 | 21 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 5210 | 32 |
| Mathlib.MeasureTheory.Measure.Continuity | 5171 | 12 |
| Mathlib.Geometry.Convex.Cone.Pointed | 5145 | 24 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 5117 | 30 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 5100 | 36 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 4932 | 13 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 4846 | 16 |
| Mathlib.Topology.Algebra.Order.Field | 4841 | 42 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 4524 | 15 |
| Mathlib.SetTheory.Cardinal.Subfield | 4450 | 12 |
| Mathlib.Combinatorics.Matroid.Closure | 4390 | 39 |
| Mathlib.Basic.Finite.Prod | 4169 | 18 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 4150 | 9 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 4074 | 25 |
| Mathlib.Order.OmegaCompletePartialOrder | 4040 | 31 |
| Mathlib.Tactic.CategoryTheory.ToApp | 3898 | 9 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 3745 | 11 |
| Mathlib.Data.List.Forall2 | 3542 | 9 |
| Mathlib.GroupTheory.Congruence.Defs | 3455 | 14 |
| Mathlib.Logic.Equiv.Basic | 3090 | 41 |
| Mathlib.Control.Traversable.Basic | 2551 | 8 |
| Mathlib.Control.Basic | 2476 | 13 |

## Complete files

Std.Data.HashSet.RawDecidableEquiv, Init.Data.Queue, Mathlib.LinearAlgebra.Matrix.Diagonal, Mathlib.CategoryTheory.ObjectProperty.ContainsZero, Mathlib.Dynamics.FixedPoints.Defs, Mathlib.Util.DelabNonCanonical, Mathlib.Util.Tactic, Lean.Meta.Tactic.Grind.Arith.Linear, Mathlib.CategoryTheory.ConcreteCategory.Bundled, Lean.Meta.Tactic.Grind.VarRename, Mathlib.Basic.Nonempty, Mathlib.MeasureTheory.Measure.OpenPos, Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Lean.Meta.Tactic.Grind.Order, Init.Hints, Init.Data.String.Hashable, Init.Grind.Homo.UInt8, Init.Data.Nat.Control, Mathlib.RingTheory.Ideal.Lattice, Mathlib.FieldTheory.IntermediateField.Algebraic, Std.Sat.AIG.CachedGates, Std.Time.Time.HourMarker, Mathlib.Basic.Finite.Prod, Mathlib.Order.PropInstances, Mathlib.Logic.Function.CompTypeclasses, Mathlib.Lean.Expr.ExtraRecognizers

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 9 | Mathlib.Logic.Equiv.Basic: Equiv.sigmaSigmaSubtype._proof_4 |
| commands | depends on failed declaration (upstream not resolved) | 211 | Mathlib.Order.OmegaCompletePartialOrder: depends on failed OmegaCompletePartialOrder.ContinuousHom.bind |
| meta | alternate body: dependency outside reference set (oracle guard) | 31 | Mathlib.Geometry.Convex.Cone.Pointed: unavailable local dependency or sorry: PointedCone.ofConeComb.match_1 |
| match | error | 20 | Mathlib.GroupTheory.Congruence.Defs: error: kernel rejected AddCon.addMonoid._proof_5: Error.TypeMismatch |
| commands | attribute norm_cast | 11 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| to_additive | to_additive shared proof | 8 | Mathlib.GroupTheory.Congruence.Defs: to_additive shared proof |
| commands | declaration metadata differs | 6 | Lean.Attributes: declaration metadata differs |
| instances | stuck instance | 6 | Std.WP.Assertion: stuck instance: Std.WP.Assertion.NondetFun |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| tactics | open native tactic target | 5 | Mathlib.Analysis.Analytic.Composition: open native tactic target |
| terms | Lean.modCast | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| olean | runtime: Lean.Parser.Tactic.grind | 4 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| olean | runtime: simproc: ExistsAndEq.existsAndEq | 4 | Mathlib.SetTheory.Cardinal.SchroederBernstein: simproc: ExistsAndEq.existsAndEq |
| olean | unhandled syntax or residual goals: Mathlib.Tactic.setTactic | 4 | Mathlib.SetTheory.Cardinal.SchroederBernstein: unhandled syntax or residual goals: Mathlib.Tactic.setTactic |
| tactics | simp expression metavariable scope | 4 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: simp expression metavariable scope |
| terms | failed to synthesize instance: SupSet | 4 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: SupSet |
| terms | instance key function telescope | 4 | Mathlib.Analysis.Analytic.Composition: instance key function telescope |
| terms | unavailable field | 4 | Mathlib.Order.OmegaCompletePartialOrder: unavailable field: OmegaCompletePartialOrder.ContinuousHom.ωScottContinuous |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| tactics | No goals to be solved | 3 | Mathlib.MeasureTheory.Measure.Continuity: No goals to be solved |
| tactics | unsolved goals | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unsolved goals |
| terms | failed to synthesize instance: Max | 3 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Max |
| terms | incomplete compiled result | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: incomplete compiled result |
| terms | indexed rcases | 3 | Mathlib.GroupTheory.Congruence.Defs: indexed rcases |
| commands | attribute builtin_command_elab | 2 | Lean.Elab.Recall: attribute builtin_command_elab |
| commands | expected unhygienic identifier | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: expected unhygienic identifier |
| match | file runtime | 2 | Mathlib.Logic.Equiv.Basic: file runtime: declaration mismatch: Equiv.sigmaSigmaSubtype._proof_5 |
| match | local recursion termination hint | 2 | Init.Data.Nat.Power2.Basic: local recursion termination hint |
| match | local recursive binder result type | 2 | Lean.ResolveName: local recursive binder result type |
| match | non-unary well-founded measure | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: non-unary well-founded measure |
| meta | Lean kernel rejected candidate value | 2 | Std.Data.DHashMap.Internal.Model: Lean kernel rejected candidate value |
| terms | failed to synthesize instance: ContinuousMul | 2 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: ContinuousMul |
| terms | failed to synthesize instance: Min | 2 | Mathlib.GroupTheory.Congruence.Defs: failed to synthesize instance: Min |
| terms | failed to synthesize instance: OmegaCompletePartialOrder | 2 | Mathlib.Order.OmegaCompletePartialOrder: failed to synthesize instance: OmegaCompletePartialOrder |
| terms | failed to synthesize instance: SeparatelyContinuousMul | 2 | Mathlib.Topology.Algebra.Order.Field: failed to synthesize instance: SeparatelyContinuousMul |
| terms | no coercion to function or sort | 2 | Mathlib.Order.OmegaCompletePartialOrder: no coercion to function or sort |
| terms | unknown identifier | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unknown identifier: push_cast |
| to_additive | to_additive nested declaration | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested declaration |
| to_additive | to_additive nested reorder or unfolding | 2 | Mathlib.GroupTheory.Congruence.Defs: to_additive nested reorder or unfolding |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute app_unexpander | 1 | Mathlib.Geometry.Convex.Cone.Pointed: attribute app_unexpander |
| commands | compiled goal uses a definition of its own command | 1 | Mathlib.Order.OmegaCompletePartialOrder: compiled goal uses a definition of its own command |
| commands | file runtime | 1 | Mathlib.Geometry.Convex.Cone.Pointed: file runtime: compiled command added a different declaration set: _private.Mathlib.Geometry.Convex.Cone.Pointed.0._aux_Mathlib_Geometry_Convex_Cone_Pointed___macroRules__private_Mathlib_Geometry_Convex_Cone_Pointed_0_termR≥0_1 |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| match | Lean.Parser.Tactic.match | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.match |
| match | local recursion captures a let declaration | 1 | Lean.ResolveName: local recursion captures a let declaration |
| match | recursion that is not structural | 1 | Mathlib.Tactic.CategoryTheory.ToApp: recursion that is not structural: failed to eliminate recursive application |
| match | type mismatch | 1 | Mathlib.Order.OmegaCompletePartialOrder: type mismatch |
| meta | abstracting a proof with a delayed metavariable | 1 | Mathlib.Logic.Equiv.Basic: abstracting a proof with a delayed metavariable |
| meta | unassigned declaration metavariable | 1 | Mathlib.Topology.Algebra.Order.Field: unassigned declaration metavariable |
| meta | unsolved metavariable | 1 | Std.Data.DHashMap.Internal.Model: unsolved metavariable |
| olean | Mathlib.Tactic.Abel.abelNF | 1 | Mathlib.Geometry.Convex.Cone.Pointed: Mathlib.Tactic.Abel.abelNF |
| olean | runtime: 0.MacroMethods.expandMacro? | 1 | Lean.Attributes: runtime macro Lean._aux_Init_Meta___macroRules_Lean_termEval_prio__1: 0.MacroMethods.expandMacro? |
| olean | runtime: Lean.Parser.Tactic.omega | 1 | Mathlib.Analysis.Analytic.Composition: Lean.Parser.Tactic.omega |
| olean | runtime: registered term elaborator | 1 | Mathlib.Topology.Algebra.Group.GroupTopology: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| olean | runtime: simproc: Int.reduceAbs | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceAbs |
| olean | runtime: simproc: Nat.reduceDvd | 1 | Mathlib.NumberTheory.Padics.PadicVal.Defs: simproc: Nat.reduceDvd |
| olean | runtime: simproc: UInt64.reduceToNat | 1 | Std.Data.DHashMap.Internal.Model: simproc: UInt64.reduceToNat |
| tactics | Lean.Elab.Tactic.Ext.applyExtTheorem | 1 | Mathlib.Analysis.Analytic.Composition: Lean.Elab.Tactic.Ext.applyExtTheorem |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | Lean.Parser.Tactic.symm | 1 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: Lean.Parser.Tactic.symm |
| tactics | Tactic `contrapose` failed | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Tactic `contrapose` failed: the goal `padicValInt p a.num = 0 ∨
  padicValNat p a.den = 0` is not of the form `_ → _` or `_ ↔ _`

a : ℚ
p : ℕ
hp : Nat.Prime p
⊢ padicValInt p a.num = 0 ∨ padicValNat p a.den = 0 |
| tactics | simp configuration | 1 | Init.Data.Nat.Power2.Basic: simp configuration: arith |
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
| terms | rwa rewritten local identity | 1 | Mathlib.FieldTheory.Fixed: rwa rewritten local identity |
| terms | wildcard alternative with variables | 1 | Mathlib.FieldTheory.Fixed: wildcard alternative with variables |
| to_additive | to_additive simp auxiliary unfolding | 1 | Mathlib.GroupTheory.Congruence.Defs: to_additive simp auxiliary unfolding |

1,073 reference declarations were not reached; 0 were unverified because a comparison did not finish. 35 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 2 / 11 | no | ok | — |
| Mathlib.Tactic.DefEqAbuse | 58 / 72 | no | ok | unsupported: Lean.Parser.Command.elab |
| Mathlib.Order.OmegaCompletePartialOrder | 153 / 263 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 1 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 5 / 12 | no | ok | unsupported: mutual declaration modifiers |
| Mathlib.SetTheory.Cardinal.Subfield | 18 / 20 | no | ok | unsupported: file runtime timeout |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 50 / 114 | no | ok | unsupported: depends on failed padicValRat.min_le_padicValRat_add |
| Std.Data.HashSet.RawDecidableEquiv | 2 / 2 | yes | ok | — |
| Init.Data.Queue | 30 / 30 | yes | ok | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 8 / 8 | yes | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 86 / 142 | no | ok | unsupported: depends on failed ConvexCone.toPointedCone |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 22 / 22 | yes | ok | — |
| Mathlib.Dynamics.FixedPoints.Defs | 9 / 9 | yes | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 5 / 22 | no | ok | unsupported: depends on failed Mathlib.Tactic.CategoryTheory.ToApp.toCatExpr |
| Mathlib.Analysis.Analytic.Composition | 57 / 150 | no | ok | unsupported: depends on failed AnalyticWithinAt.comp |
| Mathlib.Util.DelabNonCanonical | 9 / 9 | yes | ok | — |
| Mathlib.Util.Tactic | 5 / 5 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Arith.Linear | 15 / 15 | yes | ok | — |
| Mathlib.Logic.Equiv.Basic | 204 / 357 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Nat.Power2.Basic | 7 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 22 / 22 | yes | ok | — |
| Mathlib.GroupTheory.Congruence.Defs | 235 / 434 | no | ok | unexpected declaration |
| Init.Data.Iterators.Consumers.Monadic.Access | 30 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 26 / 26 | yes | ok | — |
| Lean.ResolveName | 86 / 122 | no | ok | unexpected declaration |
| Std.Time.Date.Unit.Weekday | 88 / 96 | no | ok | — |
| Mathlib.Probability.ConditionalProbability | 2 / 52 | no | ok | unsupported: kind of the parser alias noWs |
| Mathlib.Lean.Meta | 11 / 15 | no | ok | — |
| Mathlib.Basic.Nonempty | 69 / 69 | yes | ok | — |
| Mathlib.FieldTheory.Fixed | 60 / 80 | no | ok | unsupported: depends on failed FixedPoints.rank_le_card |
| Init.Data.Order.PackageFactories | 274 / 280 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Topology.Algebra.Order.Field | 31 / 50 | no | ok | unsupported: depends on failed Filter.Tendsto.div_atTop |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 46 / 50 | no | ok | — |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 53 / 53 | yes | ok | — |
| Mathlib.Algebra.Group.WithOne.Map | 17 / 26 | no | ok | unexpected declaration |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 78 / 98 | no | ok | — |
| Std.WP.Assertion | 30 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 42 / 56 | no | ok | — |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 119 / 251 | no | ok | unexpected declaration |
| Mathlib.Control.Basic | 57 / 62 | no | ok | — |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 8 / 10 | no | ok | — |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 63 / 68 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0 / 5 | no | ok | unsupported: mixed mutual declarations |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 3 / 14 | no | ok | unsupported: open native tactic target |
| Init.Data.Range.Polymorphic.Stream | 9 / 9 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Order | 10 / 10 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 4 / 8 | no | ok | error: 1669: application conclusion does not unify with target |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 0 / 10 | no | ok | — |
| Init.Hints | 1 / 1 | yes | ok | — |
| Init.Data.String.Hashable | 9 / 9 | yes | ok | — |
| Init.Grind.Homo.UInt8 | 3 / 3 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 18 / 34 | no | ok | unsupported: depends on failed Std.Tactic.BVDecide.BVExpr.bitblast.blastExtract |
| Init.Data.Nat.Control | 41 / 41 | yes | ok | — |
| Lean.Data.Lsp.LanguageFeatures | 1893 / 1898 | no | ok | unsupported: partial non-definition |
| Lean.Attributes | 283 / 293 | no | ok | — |
| Mathlib.RingTheory.Ideal.Lattice | 19 / 19 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 5 / 16 | no | ok | — |
| Init.Omega.LinearCombo | 78 / 81 | no | ok | unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| Mathlib.LinearAlgebra.Orientation | 64 / 72 | no | ok | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 35 / 35 | yes | ok | — |
| Mathlib.Control.Traversable.Basic | 67 / 74 | no | ok | — |
| Std.Sat.AIG.CachedGates | 10 / 10 | yes | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 62 / 293 | no | ok | unsupported: named projection argument |
| Std.Time.Time.HourMarker | 43 / 43 | yes | ok | — |
| Init.Data.Array.MinMax | 81 / 89 | no | ok | unexpected declaration |
| Std.Do.SPred.SPred | 89 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | unsupported: depends on failed MeasureTheory.measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 83 / 140 | no | ok | unexpected declaration |
| Mathlib.Basic.Finite.Prod | 42 / 42 | yes | ok | — |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 67 / 77 | no | ok | unsupported: Lean.Parser.Command.initialize_simps_projections |
| Mathlib.Probability.UniformOn | 31 / 36 | no | ok | — |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 36 / 36 | yes | ok | — |
| Mathlib.Data.List.Forall2 | 118 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 20 / 20 | yes | ok | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 5 / 5 | yes | ok | — |

## Reproduce

Frontend base: `2afdd84eeba936f9948f43c59ae0164ca8cc065b`. Lean: Lean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `087776cd0dcb1802810d207f19f2ab1109c1273400cf3a5781ff03ee61dc180a`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 2afdd84eeba936f9948f43c59ae0164ca8cc065b --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
