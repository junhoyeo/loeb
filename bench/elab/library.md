# Strict library survey

**2,105 / 6,979 declarations matched (30.2%); 4 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

**Median strict share per file: 11.2%** across 77 nonempty files. **Without the largest file: 977 / 5,081 (19.2%)** across the other 79 files. Largest by Lean declaration count: `Lean.Data.Lsp.LanguageFeatures` (1,898). Empty files have no per-file share; nonempty files with no verified matches count as zero.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 139 | 21.0% | 4 | 22 | 6 |
| Std | 12 | 593 | 178 | 30.0% | 0 | 3 | 0 |
| Lean | 10 | 2387 | 1239 | 51.9% | 0 | 5 | 5 |
| Mathlib | 45 | 3336 | 549 | 16.5% | 0 | 30 | 14 |
| Init + Std | 25 | 1256 | 317 | 25.2% | 4 | 25 | 6 |
| All | 80 | 6979 | 2105 | 30.2% | 4 | 60 | 25 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 1,286; same term, other binder names: 816; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 3; same type and the kernel accepts the value: 67; different type: 60; unsupported: 1,045; error: 149; not reached: 3,446.

Previous frozen run (73a531f): 793 matches, 114 structural type differences and 4,487 not reached. Change on 64b6ec8: +1,312 matches, -54 structural type differences, -1,041 not reached.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 25 |
| b: definitionally equal type | 35 |
| c: depends on failed declaration | 0 |
| unchecked type comparison | 0 |

Alarm outcomes: ill-typed: 6; unequal: 19. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

**a: kernel type alarm**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Logic.Equiv.Basic | Equiv.ofFiberEquiv_map | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.piCurry | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.piCurry_apply | ill-typed | (kernel) application type mismatch |
| Mathlib.Logic.Equiv.Basic | Equiv.piCurry_symm_apply | ill-typed | (kernel) application type mismatch |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaAssocProd | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSubtype._proof_1 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSubtype._proof_2 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.sigmaSubtype._proof_3 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeEquiv._proof_5 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeEquiv._proof_6 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeSigmaEquiv._proof_3 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeSigmaEquiv._proof_4 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeUnivEquiv._proof_1 | unequal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeUnivEquiv._proof_2 | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.casesOn | ill-typed | (kernel) function expected |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.rec | ill-typed | (kernel) function expected |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.recOn | ill-typed | (kernel) function expected |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk._flat_ctor | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk.noConfusion | ill-typed | (kernel) function expected |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.instDecidableEqCompletionItemTag._proof_1 | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.ResolvableCompletionItemData.mk.sizeOf_spec | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SemanticTokensOptions.mk.sizeOf_spec | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | _private.Lean.Data.Lsp.LanguageFeatures.0.Lean.Lsp.instBEqInsertReplaceEdit.beq.match_1 | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | _private.Lean.Data.Lsp.LanguageFeatures.0.Lean.Lsp.instBEqResolvableCompletionItemData.beq.match_1 | unequal | — |

**b: definitionally equal type**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.injEq | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.injEq | equal | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | Matrix.diagonal_toLin' | equal | — |
| Mathlib.LinearAlgebra.Matrix.Diagonal | Matrix.proj_diagonal | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.ofFiberEquiv | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeCongr | equal | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | CategoryTheory.Bundled._sizeOf_inst | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_3 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_4 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_5 | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.beq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.beq_iff_le_and_ge | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.casesOn | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.decidableLT | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.le_refl | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.le_trans | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.lt | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.lt_iff | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.rec | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.recOn | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.inj | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.injEq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.noConfusion | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.sizeOf_spec | equal | — |
| Mathlib.MeasureTheory.Measure.OpenPos | MeasureTheory.Measure.isOpenPosMeasure_smul | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.updateAllBuckets.eq_1 | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.insertListₘ.match_1 | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.Const.insertListₘ.match_1 | equal | — |
| Mathlib.Control.Traversable.Basic | ApplicativeTransformation._sizeOf_inst | equal | — |
| Mathlib.Control.Traversable.Basic | ApplicativeTransformation.idTransformation._proof_1 | equal | — |
| Mathlib.Control.Traversable.Basic | ApplicativeTransformation.idTransformation._proof_2 | equal | — |

For category (c) the strict driver must have reported an earlier failed declaration, and its reference constant must be absent from the candidate type and replaced by a same-named implicit binder. Generated siblings inherit that witness only across explicit type or inductive-family links in the same source command. A generated name or an earlier error by itself does not suppress an alarm. A `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.

## Cross-library root priorities

**4,487 unique declarations attributed to 633 observed roots.** 4,265 come from failed commands, 125 from dependent kernel terms, and 97 from source left unvisited after a terminal stop. 213 other nonmatching declarations lack a traced root; 107 were not verified.

An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | deriving | missing field FromJson instance | 578 | 578 | 0 | 0 | 7 | Lean.Data.Lsp.LanguageFeatures:399 · CallHierarchyItem · unsupported: missing field FromJson instance<br>Lean.Data.Lsp.LanguageFeatures:657 · ParameterInformation · unsupported: missing field FromJson instance<br>Lean.Data.Lsp.LanguageFeatures:348 · DocumentSymbolAux · unsupported: missing field FromJson instance |
| 2 | olean | runtime: registered term elaborator | 358 | 358 | 0 | 0 | 33 | Mathlib.Combinatorics.Matroid.Closure:133 · closure · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderSetOf<br>Mathlib.Analysis.Analytic.Composition:575 · compPartialSumTargetSet · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx<br>Mathlib.MeasureTheory.Measure.OpenPos:113 · eqOn_open_of_ae_eq · unsupported: registered term elaborator: Filter.elabEventuallyEq |
| 3 | meta | heartbeat limit | 291 | 291 | 0 | 0 | 20 | Mathlib.GroupTheory.Congruence.Defs:60 · AddCon · unsupported: heartbeat limit<br>Mathlib.Order.PropInstances:81 · codisjoint_iff · unsupported: heartbeat limit<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:485 · padicValNat_primes · unsupported: heartbeat limit |
| 4 | inductive | structure field type inference | 188 | 188 | 0 | 0 | 1 | Lean.Attributes:25 · AttributeImplCore · unsupported: structure field type inference |
| 5 | instances | stuck instance | 185 | 174 | 11 | 0 | 42 | Init.Data.Order.PackageFactories:273 · isLE_compare · unsupported: stuck instance: Ord<br>Mathlib.Geometry.Convex.Cone.Pointed:182 · hull · unsupported: stuck instance: AddCommMonoid<br>Mathlib.FieldTheory.Fixed:81 · IsInvariantSubfield.toMulSemiringAction · unsupported: stuck instance: MulDistribMulAction |
| 6 | do | Lean.Parser.Term.do | 170 | 168 | 2 | 0 | 40 | Mathlib.Tactic.DefEqAbuse:120 · visitWithM · unsupported: Lean.Parser.Term.do<br>Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: Lean.Parser.Term.do<br>Lean.Compiler.LCNF.Renaming:19 · Param.applyRenaming · unsupported: Lean.Parser.Term.do |
| 7 | terms | no coercion to function or sort | 143 | 85 | 58 | 0 | 12 | Mathlib.Order.OmegaCompletePartialOrder:170 · OmegaCompletePartialOrder · error: 5920: no coercion to function or sort<br>Mathlib.Control.Traversable.Basic:215 · LawfulTraversable · error: 9240: no coercion to function or sort<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:89 · ext · error: 3332: no coercion to function or sort |
| 8 | deriving | JSON deriving for a non-record | 143 | 143 | 0 | 0 | 2 | Lean.Data.Lsp.LanguageFeatures:428 · SemanticTokenType · unsupported: JSON deriving for a non-record<br>Lean.Data.Lsp.LanguageFeatures:474 · SemanticTokenModifier · unsupported: JSON deriving for a non-record |
| 9 | tactics | unsolved goals | 118 | 118 | 0 | 0 | 20 | Mathlib.Logic.Equiv.Basic:66 · Perm.subtypeCongr.apply · error: 2397: unsolved goals<br>Mathlib.Analysis.Analytic.Composition:542 · mem_compPartialSumSource_iff · error: 26637: unsolved goals<br>Mathlib.Topology.Algebra.Order.Field:275 · tendsto_const_mul_pow_nhds_iff' · error: 14091: unsolved goals |
| 10 | olean | runtime: invalid module path component | 112 | 112 | 0 | 0 | 14 | Mathlib.Analysis.Analytic.Composition:227 · comp · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:200 · esymm · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: runtime macro Matroid._aux_Mathlib_Combinatorics_Matroid_Basic___macroRules_Matroid_aesop_mat_1: invalid module path component |
| 11 | match | type mismatch | 109 | 109 | 0 | 0 | 26 | Mathlib.Data.List.Forall2:67 · forall₂_nil_left_iff · error: 0: type mismatch<br>Mathlib.Logic.Equiv.Basic:401 · piEquivSubtypeSigma · error: 0: type mismatch<br>Mathlib.Control.Traversable.Basic:114 · coe_inj · error: 4504: type mismatch |
| 12 | terms | stuck term elaboration | 109 | 109 | 0 | 0 | 8 | Init.Data.Order.PackageFactories:531 · Packages.LinearPreorderOfOrdArgs · unsupported: stuck term term_=_ at 23369: nonconstant<br>Mathlib.GroupTheory.Congruence.Defs:189 · Quotient · unsupported: stuck term  at 7940: Setoid<br>Lean.Data.Lsp.LanguageFeatures:111 · of · unsupported: stuck term Lean.Parser.Term.let at 3555: Except |
| 13 | match | equation on a computed discriminant | 104 | 104 | 0 | 0 | 8 | Std.Data.DHashMap.Internal.Model:246 · updateBucket · unsupported: equation on a computed discriminant<br>Std.Data.DHashMap.Internal.Model:506 · getD_eq_getDₘ · unsupported: equation on a computed discriminant<br>Std.Data.DHashMap.Internal.Model:510 · get!_eq_get!ₘ · unsupported: equation on a computed discriminant |
| 14 | parser | could not parse command | 104 | 8 | 0 | 96 | 5 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: command at byte 7981; furthest token at byte 8311<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: command at byte 3359; furthest token at byte 3526<br>Mathlib.Order.OmegaCompletePartialOrder:493 · OmegaCompletePartialOrder.instFunLikeContinuousHom · unsupported: command at byte 18321; furthest token at byte 18360 |
| 15 | meta | postponed elaboration | 88 | 88 | 0 | 0 | 28 | Std.WP.Assertion:53 · NondetFun · unsupported: postponed elaboration<br>Mathlib.Order.OmegaCompletePartialOrder:481 · ContinuousHom · unsupported: postponed elaboration<br>Mathlib.GroupTheory.Congruence.Defs:197 · toQuotient · unsupported: postponed elaboration |
| 16 | deriving | deriving clause | 81 | 81 | 0 | 0 | 2 | Std.Time.Date.Unit.Weekday:47 · Ordinal · unsupported: deriving clause<br>Mathlib.Probability.UniformOn:52 · uniformOn · unsupported: deriving clause |
| 17 | meta | context change with unassigned metavariables | 76 | 76 | 0 | 0 | 1 | Init.Omega.LinearCombo:39 · LinearCombo · unsupported: context change with unassigned metavariables |
| 18 | olean | runtime: Lean.Parser.Tactic.omega | 71 | 71 | 0 | 0 | 9 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:33 · aux1 · unsupported: Lean.Parser.Tactic.omega<br>Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Div.Lemmas:59 · div_le_iff_le_mul · unsupported: Lean.Parser.Tactic.omega |
| 19 | olean | Mathlib.Tactic.splitIfs | 61 | 61 | 0 | 0 | 6 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.LinearAlgebra.Orientation:302 · adjustToOrientation_apply_eq_or_eq_neg · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Logic.Equiv.Basic:108 · subtypePreimage · unsupported: Mathlib.Tactic.splitIfs |
| 20 | terms | auto-bound implicit local | 60 | 60 | 0 | 0 | 9 | Mathlib.GroupTheory.Congruence.Defs:711 · liftOnUnits · unsupported: auto-bound implicit local<br>Mathlib.GroupTheory.Congruence.Defs:691 · group · unsupported: auto-bound implicit local<br>Mathlib.GroupTheory.Congruence.Defs:573 · mulOneClass · unsupported: auto-bound implicit local |
| 21 | inductive | parent subobject or unrecognized inherited field | 51 | 36 | 15 | 0 | 6 | Mathlib.Order.OmegaCompletePartialOrder:110 · map · unsupported: parent subobject or unrecognized inherited field<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:101 · comp · unsupported: parent subobject or unrecognized inherited field<br>Init.Data.Order.PackageFactories:131 · PreorderPackage.ofLE · unsupported: parent subobject or unrecognized inherited field |
| 22 | commands | attribute export | 51 | 51 | 0 | 0 | 3 | Lean.ResolveName:48 · isReservedName · unsupported: attribute export<br>Lean.Attributes:523 · updateEnvAttributesImpl · unsupported: attribute export<br>Lean.Attributes:535 · getNumBuiltinAttributesImpl · unsupported: attribute export |
| 23 | terms | auto parameter without declaration context | 50 | 50 | 0 | 0 | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving:42 · MeasurePreserving · unsupported: auto parameter without declaration context |
| 24 | tactics | rewrite relation | 47 | 47 | 0 | 0 | 9 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:114 · symmetricSubalgebra · unsupported: rewrite relation<br>Std.Data.DHashMap.Internal.Model:544 · modify_eq_alter · unsupported: rewrite relation<br>Mathlib.RingTheory.Ideal.Lattice:38 · Ideal.instIsTwoSidedBot · unsupported: rewrite relation |
| 25 | terms | unavailable field | 46 | 46 | 0 | 0 | 5 | Init.Data.Iterators.Consumers.Monadic.Access:18 · IterM.IsPlausibleNthOutputStep · unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:182 · padicValNat_self · unsupported: unavailable field: Function.self<br>Mathlib.Data.List.Forall2:38 · Forall₂.mp · unsupported: unavailable field: Function.mp |
| 26 | tactics | rewrite pattern not found | 42 | 42 | 0 | 0 | 17 | Mathlib.NumberTheory.Padics.PadicVal.Basic:462 · padicValNat_dvd_iff_le_of_ne_one · error: 20022: rewrite pattern not found<br>Mathlib.RingTheory.Ideal.Lattice:46 · eq_top_of_unit_mem · error: 1304: rewrite pattern not found<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:34 · padicValNat_eq_emultiplicity_of_ne_one · error: 1026: rewrite pattern not found |
| 27 | commands | set_option backward.isDefEq.respectTransparency.types | 42 | 42 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:100 · subfield · unsupported: set_option backward.isDefEq.respectTransparency.types |
| 28 | tactics | simp unavailable definition body | 34 | 34 | 0 | 0 | 5 | Std.Data.DHashMap.Internal.Model:657 · insertMany_eq_insertListₘ · unsupported: simp unavailable definition body<br>Std.Data.DHashMap.Internal.Model:670 · eraseManyEntries_eq_eraseListₘ · unsupported: simp unavailable definition body<br>Std.Data.DHashMap.Internal.Model:736 · Const.insertMany_eq_insertListₘ · unsupported: simp unavailable definition body |
| 29 | commands | attribute wikidata | 33 | 4 | 29 | 0 | 1 | Mathlib.Probability.ConditionalProbability:70 · cond · unsupported: attribute wikidata |
| 30 | commands | Lean.Parser.Command.initialize | 32 | 32 | 0 | 0 | 28 | Lean.ResolveName:34 · Lean.reservedNamePredicatesRef · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Arith.Linear:30 · _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Order:16 · _private.Lean.Meta.Tactic.Grind.Order.0.Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.3007973156._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize |
| 31 | terms | unknown identifier | 30 | 30 | 0 | 0 | 10 | Mathlib.Topology.Algebra.Order.Field:65 · tendsto_inv_atTop_nhdsGT_zero · error: 2914: unknown identifier: inv_atTop₀.le<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:435 · pow · error: 19052: unknown identifier: push_cast<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:142 · toLinearMap_inj · error: 5511: unknown identifier: toLinearMap_injective.eq_iff |
| 32 | terms | reflexivity through implicit lambdas | 29 | 29 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:1062 · gather · unsupported: reflexivity through implicit lambdas<br>Init.Data.Nat.Div.Lemmas:235 · mod_eq_mod_iff · unsupported: reflexivity through implicit lambdas<br>Mathlib.RingTheory.Ideal.Lattice:104 · eq_bot_or_top · unsupported: reflexivity through implicit lambdas |
| 33 | terms | rcases forward dependencies | 29 | 29 | 0 | 0 | 2 | Mathlib.Logic.Equiv.Basic:320 · subtypeSubtypeEquivSubtypeExists · unsupported: rcases forward dependencies<br>Mathlib.Analysis.Analytic.Composition:1034 · sigma_pi_composition_eq_iff · unsupported: rcases forward dependencies |
| 34 | terms | non-Nat literal pattern | 28 | 28 | 0 | 0 | 4 | Mathlib.SetTheory.Cardinal.Subfield:33 · Operands · unsupported: non-Nat literal pattern<br>Lean.Data.Lsp.LanguageFeatures:289 · \| · unsupported: non-Nat literal pattern<br>Lean.Data.Lsp.LanguageFeatures:379 · Lean.Lsp.instFromJsonSymbolTag · unsupported: non-Nat literal pattern |
| 35 | inductive | missing member of inductive block | 28 | 27 | 1 | 0 | 3 | Lean.Attributes:20 · AttrM · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed<br>Mathlib.Tactic.CategoryTheory.ToApp:38 · catAppSimp · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed<br>Mathlib.Lean.Meta:75 · TacticM.runCore · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| 36 | olean | runtime: Lean.Parser.Tactic.grind | 28 | 28 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:96 · Perm.subtypeCongr.trans · unsupported: Lean.Parser.Tactic.grind |
| 37 | commands | local where declarations | 27 | 27 | 0 | 0 | 3 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:33 · blastExtract · unsupported: local where declarations<br>Mathlib.Tactic.DefEqAbuse:75 · visitTraceNodesM · unsupported: local where declarations<br>Mathlib.Lean.Meta:39 · intros! · unsupported: local where declarations |
| 38 | match | type mismatch after simplification | 25 | 25 | 0 | 0 | 9 | Mathlib.MeasureTheory.Measure.OpenPos:56 · _root_.IsOpen.measure_eq_zero_iff · error: 1897: type mismatch after simplification<br>Std.Data.DHashMap.Internal.Model:97 · bucket_updateBucket · error: 3588: type mismatch after simplification<br>Init.Data.Array.MinMax:99 · min_toList · error: 2687: type mismatch after simplification |
| 39 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 25 | 25 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.SetTheory.Cardinal.SchroederBernstein:112 · min_injective · unsupported: simproc: ExistsAndEq.existsAndEq |
| 40 | tactics | simp function argument | 24 | 24 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: simp function argument<br>Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: simp function argument<br>Mathlib.Analysis.Analytic.Composition:162 · compContinuousLinearMap_applyComposition · unsupported: simp function argument |
| 41 | commands | attribute cbv_eval | 24 | 24 | 0 | 0 | 2 | Init.Data.Array.MinMax:116 · min?_toList · unsupported: attribute cbv_eval<br>Init.Data.Array.MinMax:156 · max?_toList · unsupported: attribute cbv_eval |
| 42 | commands | attribute fun_prop | 23 | 23 | 0 | 0 | 7 | Mathlib.Order.OmegaCompletePartialOrder:256 · ωScottContinuous · unsupported: attribute fun_prop<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:46 · continuous_weights_apply · unsupported: attribute fun_prop<br>Mathlib.Order.OmegaCompletePartialOrder:274 · ωScottContinuous.id · unsupported: attribute fun_prop |
| 43 | inductive | inherited field type mismatch | 23 | 23 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · unsupported: inherited field type mismatch<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:49 · PositiveLinearMap.ofClass · unsupported: inherited field type mismatch |
| 44 | instances | stuck coercion | 22 | 22 | 0 | 0 | 12 | Mathlib.Logic.Equiv.Basic:1028 · equivOfSubsingletonOfSubsingleton · unsupported: stuck coercion: Eq<br>Std.Data.DHashMap.Internal.Model:488 · get?_eq_get?ₘ · unsupported: stuck coercion: Eq<br>Mathlib.Logic.Equiv.Basic:241 · uniqueCongr · unsupported: stuck coercion: Eq |
| 45 | match | nested conditional before matcher | 20 | 20 | 0 | 0 | 4 | Init.Data.Nat.Div.Lemmas:31 · mod_add_mod_eq · unsupported: nested conditional before matcher<br>Init.Data.Array.MinMax:108 · _root_.List.min?_toArray · unsupported: nested conditional before matcher<br>Std.Data.DHashMap.Internal.Model:236 · uset · unsupported: nested conditional before matcher |
| 46 | terms | nested proof capturing a local let | 20 | 20 | 0 | 0 | 4 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:27 · blastUmod · unsupported: nested proof capturing a local let<br>Mathlib.Topology.Algebra.Group.GroupTopology:93 · GroupTopology.instTop · unsupported: nested proof capturing a local let<br>Std.Sat.AIG.CachedGates:50 · mkXorCached · unsupported: nested proof capturing a local let |
| 47 | inductive | explicit index constructor refinement | 16 | 16 | 0 | 0 | 4 | Mathlib.Data.List.Forall2:205 · rel_mem · unsupported: explicit index constructor refinement<br>Mathlib.Data.List.Forall2:249 · rel_filter · unsupported: explicit index constructor refinement<br>Mathlib.Data.List.Forall2:262 · rel_filterMap · unsupported: explicit index constructor refinement |
| 48 | tactics | Lean.Parser.Tactic.decide | 16 | 16 | 0 | 0 | 4 | Std.Time.Time.HourMarker:71 · toRelative · unsupported: Lean.Parser.Tactic.decide<br>Init.Data.Nat.Power2.Basic:49 · isPowerOfTwo_one · unsupported: Lean.Parser.Tactic.decide<br>Std.Time.Time.HourMarker:63 · toAbsolute · unsupported: Lean.Parser.Tactic.decide |
| 49 | olean | Mathlib.Tactic.GCongr.gcongr | 16 | 16 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:63 · tangentConeAt_mono_nhds · unsupported: Mathlib.Tactic.GCongr.gcongr<br>Mathlib.Analysis.Calculus.TangentCone.Basic:31 · tangentConeAt_mono · unsupported: Mathlib.Tactic.GCongr.gcongr |
| 50 | olean | Mathlib.Tactic.tacticSimp_rw___ | 15 | 15 | 0 | 0 | 4 | Mathlib.Geometry.Convex.Cone.Pointed:136 · _root_.ConvexCone.toPointedCone · unsupported: Mathlib.Tactic.tacticSimp_rw___<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:157 · rename · unsupported: Mathlib.Tactic.tacticSimp_rw___<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:722 · padicValInt.mul · unsupported: Mathlib.Tactic.tacticSimp_rw___ |
| 51 | tactics | simp made no progress | 15 | 15 | 0 | 0 | 4 | Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: simp made no progress<br>Mathlib.Order.PropInstances:95 · eq_top_iff_refl_of_subsingleton · error: 2687: simp made no progress<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:176 · zero_le_padicValRat_of_nat · error: 6217: simp made no progress |
| 52 | tactics | Lean.Parser.Tactic.replace | 15 | 15 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:119 · succ_div_of_dvd · unsupported: Lean.Parser.Tactic.replace<br>Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: Lean.Parser.Tactic.replace<br>Init.Data.Nat.Div.Lemmas:145 · succ_div_of_not_dvd · unsupported: Lean.Parser.Tactic.replace |
| 53 | commands | attribute functor_norm | 13 | 13 | 0 | 0 | 8 | Mathlib.Control.Basic:53 · seq_map_assoc · unsupported: attribute functor_norm<br>Mathlib.Control.Traversable.Basic:128 · preserves_pure · unsupported: attribute functor_norm<br>Mathlib.Control.Basic:61 · map_seq · unsupported: attribute functor_norm |
| 54 | inductive | unclosed inductive declaration | 13 | 13 | 0 | 0 | 5 | Init.Data.Array.MinMax:81 · _root_.List.min_toArray · unsupported: unclosed inductive declaration<br>Mathlib.Logic.Equiv.Basic:387 · sigmaOptionEquivOfSome · unsupported: unclosed inductive declaration<br>Init.Data.Array.MinMax:121 · _root_.List.max_toArray · unsupported: unclosed inductive declaration |
| 55 | commands | attribute to_fun | 13 | 13 | 0 | 0 | 4 | Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:863 · AnalyticAt.comp_of_eq · unsupported: attribute to_fun |
| 56 | tactics | simp configuration | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith |
| 57 | olean | Aesop.Frontend.Parser.aesopTactic | 12 | 12 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: Aesop.Frontend.Parser.aesopTactic |
| 58 | tactics | unavailable kernel dependency | 12 | 12 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:339 · id · unsupported: unavailable kernel dependency: _private.Mathlib.Analysis.Normed.Operator.Basic.0.ContinuousLinearMap.uniformity_eq_seminorm._simp_1_8 |
| 59 | terms | typed leading calc hole | 12 | 12 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:119 · _root_.Monotone.measure_iInter · unsupported: typed leading calc hole |
| 60 | commands | attribute norm_cast | 11 | 11 | 0 | 0 | 8 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast<br>Mathlib.Geometry.Convex.Cone.Pointed:156 · _root_.ConvexCone.coe_toPointedCone · unsupported: attribute norm_cast |
| 61 | inductive | inductive elimination target expected | 11 | 11 | 0 | 0 | 2 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · error: 25243: inductive elimination target expected<br>Mathlib.LinearAlgebra.Orientation:247 · orientation_eq_or_eq_neg · error: 9393: inductive elimination target expected |
| 62 | commands | Lean.Parser.Command.classAbbrev | 11 | 11 | 0 | 0 | 1 | Std.WP.Assertion:33 · abbrev · unsupported: Lean.Parser.Command.classAbbrev |
| 63 | terms | Congr!.congr! | 11 | 2 | 9 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:79 · OmegaCompletePartialOrder.Chain.instFunLikeNat · unsupported: Congr!.congr! |
| 64 | tactics | could not assign tactic goal | 10 | 10 | 0 | 0 | 2 | Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · error: 0: could not assign tactic goal<br>Mathlib.GroupTheory.MonoidLocalization.Divisibility:30 · map_dvd_map · error: 0: could not assign tactic goal |
| 65 | terms | Lean.Parser.Term.unreachable | 10 | 10 | 0 | 0 | 1 | Lean.ResolveName:220 · resolveNamespaceUsingScope? · unsupported: Lean.Parser.Term.unreachable |
| 66 | parser | ambiguous notation in a section | 9 | 9 | 0 | 0 | 5 | Lean.Attributes:263 · registerParametricAttributeExt · unsupported: ambiguous notation in a section<br>Mathlib.Combinatorics.Matroid.Closure:413 · Indep.insert_sdiff_indep_iff · unsupported: ambiguous notation in a section<br>Std.Data.HashSet.RawDecidableEquiv:22 · instDecidableEquiv · unsupported: ambiguous notation in a section |
| 67 | meta | unsolved metavariable | 9 | 9 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:161 · tangentConeAt_subset_zero · error: 6907: unsolved metavariable<br>Mathlib.Dynamics.FixedPoints.Defs:42 · fixedPoints_id · error: 1107: unsolved metavariable |
| 68 | terms | neither side of equality occurs in the type | 9 | 9 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:116 · left_unique_forall₂' · error: 4427: neither side of equality occurs in the type<br>Mathlib.Data.List.Forall2:124 · right_unique_forall₂' · error: 4861: neither side of equality occurs in the type |
| 69 | olean | Mathlib.Tactic.setTactic | 9 | 9 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: Mathlib.Tactic.setTactic |
| 70 | terms | instance priority or scope | 8 | 8 | 0 | 0 | 8 | Init.Omega.LinearCombo:31 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instToStringInt · unsupported: instance priority or scope<br>Init.Data.Order.PackageFactories:41 · beqOfDecidableLE · unsupported: instance priority or scope<br>Mathlib.LinearAlgebra.Orientation:196 · (unnamed command) · unsupported: instance priority or scope |
| 71 | commands | expected unhygienic identifier | 8 | 8 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:113 · UniqueDiffWithinAt.closure · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Calculus.TangentCone.Basic:106 · UniqueDiffWithinAt.mono · unsupported: expected unhygienic identifier |
| 72 | inductive | blocked inherited field assignment | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · unsupported: blocked inherited field assignment |
| 73 | olean | Mathlib.Tactic.filterUpwards | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:36 · Filter.Tendsto.atTop_mul_pos · unsupported: Mathlib.Tactic.filterUpwards |
| 74 | terms | Mathlib.Meta.FunProp.funPropTacStx | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: Mathlib.Meta.FunProp.funPropTacStx |
| 75 | commands | scoped or local attribute | 7 | 7 | 0 | 0 | 9 | Mathlib.Logic.Equiv.Basic:444 · Equiv.sigmaAssoc.eq_1 · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute |
| 76 | terms | missing case requiring contradiction search | 7 | 7 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:159 · forall₂_zip · unsupported: missing case requiring contradiction search<br>Mathlib.Data.List.Forall2:146 · forall₂_of_length_eq_of_get · unsupported: missing case requiring contradiction search |
| 77 | terms | equation proof requires cases | 7 | 7 | 0 | 0 | 1 | Std.Do.SPred.SPred:156 · conjunction_apply · unsupported: equation proof requires cases |
| 78 | olean | runtime: simproc: Int.reduceNatCast | 6 | 6 | 0 | 0 | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic:150 · of_int · unsupported: simproc: Int.reduceNatCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:108 · of_nat · unsupported: simproc: Int.reduceNatCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:163 · of_nat · unsupported: simproc: Int.reduceNatCast |
| 79 | tactics | Lean.Parser.Tactic.lia | 6 | 6 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:555 · range_pow_padicValNat_subset_divisors · unsupported: Lean.Parser.Tactic.lia<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:527 · nat_log_eq_padicValNat_iff · unsupported: Lean.Parser.Tactic.lia |
| 80 | inductive | unknown or repeated structure field | 6 | 6 | 0 | 0 | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap:93 · id · error: 3537: unknown or repeated structure field |
| 81 | terms | generalizing elimination target | 6 | 6 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · unsupported: generalizing elimination target |
| 82 | terms | lambda in generated instance name | 5 | 5 | 0 | 0 | 5 | Lean.Meta.Tactic.Grind.VarRename:37 · Lean.Meta.Grind.instCoeFunVarRenameForallVar · unsupported: lambda in generated instance name<br>Mathlib.Control.Traversable.Basic:92 · ApplicativeTransformation.instCoeFunForallForall · unsupported: lambda in generated instance name<br>Mathlib.Logic.Equiv.Basic:1000 · Equiv.instAssociativeCoeForallForallArrowCongr · unsupported: lambda in generated instance name |
| 83 | olean | runtime: simproc: Nat.reducePow | 5 | 5 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:563 · range_pow_padicValNat_subset_divisors' · unsupported: simproc: Nat.reducePow<br>Init.Data.Nat.Power2.Basic:53 · isPowerOfTwo_mul_two_of_isPowerOfTwo · unsupported: simproc: Nat.reducePow |
| 84 | tactics | Nat.casesAuxOn | 5 | 5 | 0 | 0 | 2 | Mathlib.Logic.Equiv.Basic:206 · sigmaNatSucc · unsupported: Nat.casesAuxOn<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:504 · padicValNat_le_nat_log · unsupported: Nat.casesAuxOn |
| 85 | terms | instance synthesis failed | 5 | 5 | 0 | 0 | 2 | Mathlib.Basic.Finite.Prod:183 · Finite.image2 · error: 6282: instance synthesis failed<br>Mathlib.Basic.Finite.Prod:97 · fintypeImage2 · error: 3274: instance synthesis failed |
| 86 | terms | invalid numeral | 5 | 5 | 0 | 0 | 2 | Mathlib.Basic.Nonempty:37 · exists_const_iff · unsupported: invalid numeral<br>Mathlib.RingTheory.Ideal.Lattice:41 · Ideal.instIsTwoSidedTop · unsupported: invalid numeral |
| 87 | commands | local Lean.Parser.Command.attribute | 5 | 5 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:80 · topologicalSpace · unsupported: local Lean.Parser.Command.attribute |
| 88 | terms | mixed mutual declarations | 5 | 5 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas:29 · go_Inv_of_Inv · unsupported: mixed mutual declarations |
| 89 | parser | unresolved macro-scoped identifier | 4 | 4 | 0 | 0 | 4 | Lean.Attributes:137 · throwAttrMustBeGlobal · unsupported: unresolved macro-scoped identifier: MessageData._@.Lean.Attributes._hyg.3<br>Lean.Attributes:140 · throwAttrDeclInImportedModule · unsupported: unresolved macro-scoped identifier: MessageData._@.Lean.Attributes._hyg.3<br>Lean.Attributes:143 · throwAttrNotInAsyncCtx · unsupported: unresolved macro-scoped identifier: MessageData._@.Lean.Attributes._hyg.2 |
| 90 | olean | Mathlib.Tactic.convert | 4 | 4 | 0 | 0 | 3 | Mathlib.Combinatorics.Matroid.Closure:536 · Indep.inter_isBasis_iInter · unsupported: Mathlib.Tactic.convert<br>Mathlib.Analysis.Analytic.Composition:117 · applyComposition_single · unsupported: Mathlib.Tactic.convert<br>Mathlib.Basic.Finite.Prod:62 · Equiv.finite_right · unsupported: Mathlib.Tactic.convert |
| 91 | olean | runtime: simproc: Nat.reduceEqDiff | 4 | 4 | 0 | 0 | 3 | Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceEqDiff<br>Init.Data.Nat.Div.Lemmas:113 · div_add_div_le_add_div · unsupported: simproc: Nat.reduceEqDiff<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:119 · eq_zero_of_not_dvd · unsupported: simproc: Nat.reduceEqDiff |
| 92 | terms | intro rfl | 4 | 4 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:220 · mod_mod_eq_mod_mod_of_dvd · unsupported: intro rfl<br>Mathlib.Analysis.Analytic.Composition:1022 · sigma_composition_eq_iff · unsupported: intro rfl<br>Init.Data.Nat.Div.Lemmas:228 · mod_mod_eq_mod_mod_mod_of_dvd · unsupported: intro rfl |
| 93 | olean | Batteries.Tactic.Alias.aliasLR | 4 | 4 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · unsupported: Batteries.Tactic.Alias.aliasLR<br>Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · unsupported: Batteries.Tactic.Alias.aliasLR |
| 94 | olean | runtime: lean_string_intercalate | 4 | 4 | 0 | 0 | 2 | Lean.ResolveName:105 · Lean.ResolveName.backward.privateInPublic · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate<br>Lean.ResolveName:112 · Lean.ResolveName.backward.privateInPublic.warn · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate |
| 95 | match | eliminator argument type mismatch | 4 | 4 | 0 | 0 | 1 | Mathlib.Order.PropInstances:20 · Prop.instDistribLattice · error: 0: eliminator argument type mismatch |
| 96 | inductive | missing inherited field or unresolved default | 3 | 3 | 0 | 0 | 3 | Mathlib.Control.Basic:179 · Sum.instLawfulMonad_mathlib · unsupported: missing inherited field or unresolved default<br>Std.Time.Time.HourMarker:46 · Std.Time.instTransOrdHourMarker · unsupported: missing inherited field or unresolved default<br>Std.Time.Time.HourMarker:49 · Std.Time.instLawfulEqOrdHourMarker · unsupported: missing inherited field or unresolved default |
| 97 | olean | Batteries.Tactic.Alias.alias | 3 | 3 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:75 · padicValNat.self · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:48 · padicValNat_def' · unsupported: Batteries.Tactic.Alias.alias |
| 98 | terms | Lean.Parser.Term.binop_lazy | 3 | 3 | 0 | 0 | 3 | Mathlib.Control.Basic:141 · succeeds · unsupported: Lean.Parser.Term.binop_lazy<br>Mathlib.Control.Basic:145 · tryM · unsupported: Lean.Parser.Term.binop_lazy<br>Mathlib.Control.Basic:149 · try? · unsupported: Lean.Parser.Term.binop_lazy |
| 99 | terms | ext generator | 3 | 3 | 0 | 0 | 3 | Mathlib.Geometry.Convex.Cone.Pointed:123 · PointedCone.ext_iff · unsupported: ext generator<br>Std.Do.SPred.SPred:41 · Std.Do.SPred.ext_nil_iff · unsupported: ext generator<br>Std.Do.SPred.SPred:45 · Std.Do.SPred.ext_cons_iff · unsupported: ext generator |
| 100 | terms | obtain without a single inferred value | 3 | 3 | 0 | 0 | 2 | Mathlib.Analysis.Analytic.Composition:107 · applyComposition_ones · unsupported: obtain without a single inferred value<br>Mathlib.Topology.Algebra.Order.Field:97 · IsStrictOrderedRing.toContinuousInv₀ · unsupported: obtain without a single inferred value |
| 101 | conv | Lean.Parser.Tactic.Conv.conv | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:168 · add_div · unsupported: Lean.Parser.Tactic.Conv.conv |
| 102 | parser | Mathlib.Notation3.notation3 | 3 | 3 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:30 · _private.Mathlib.Geometry.Convex.Cone.Pointed.0.«termR≥0» · unsupported: Mathlib.Notation3.notation3 |
| 103 | tactics | Lean.Parser.Tactic.as_aux_lemma | 3 | 3 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:281 · subtypeEquiv_symm · unsupported: Lean.Parser.Tactic.as_aux_lemma |
| 104 | terms | Lean.modCast | 3 | 3 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast |
| 105 | terms | custom eliminator target order | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:256 · base_induction · unsupported: custom eliminator target order |
| 106 | terms | generalized field receiver type | 3 | 3 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal:40 · diagonal_comp_single · unsupported: generalized field receiver type |
| 107 | terms | rcases target type | 3 | 3 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:82 · mem_closure_of_nonempty_tangentConeAt · unsupported: rcases target type |
| 108 | commands | attribute mono | 2 | 2 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono |
| 109 | commands | depends on failed declaration (upstream not resolved) | 2 | 2 | 0 | 0 | 2 | Mathlib.Lean.Meta:79 · TacticM.runCore' · unsupported: depends on failed Lean.Elab.Tactic.TacticM.runCore<br>Mathlib.Tactic.DefEqAbuse:248 · findSynthSuccessApps · unsupported: depends on failed Lean.MessageData.visitTraceNodesM |
| 110 | commands | unknown identifier | 2 | 2 | 0 | 0 | 2 | Lean.Attributes:494 · isAttribute · error: 23114: unknown identifier: attributeExtension.getState<br>Lean.Attributes:497 · getAttributeNames · error: 23239: unknown identifier: attributeExtension.getState |
| 111 | commands | local Lean.Parser.Command.universe | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:95 · toNatTrans_congr · unsupported: local Lean.Parser.Command.universe |
| 112 | inductive | nested anonymous constructor with one field | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:94 · OmegaCompletePartialOrder.Chain.instInhabited · unsupported: nested anonymous constructor with one field |
| 113 | match | unmatched named argument | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:117 · toSetoid_injective · unsupported: unmatched named argument |
| 114 | olean | runtime: lean_string_isempty | 2 | 2 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:104 · Lean.Lsp.instToJsonCompletionIdentifier · unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| 115 | parser | unconsumed command syntax | 2 | 1 | 0 | 1 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:133 · _private.Mathlib.Tactic.CategoryTheory.ToApp.0.Mathlib.Tactic.CategoryTheory.ToApp.initFn._@.Mathlib.Tactic.CategoryTheory.ToApp.3382173775._hygCtx._hyg.2 · unsupported: unconsumed syntax at byte 6288 |
| 116 | terms | Lean.Parser.Term.panic | 2 | 2 | 0 | 0 | 1 | Std.Time.Date.Unit.Weekday:132 · ofNat! · unsupported: Lean.Parser.Term.panic |
| 117 | terms | Lean.Parser.Term.typeAscription | 2 | 2 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:680 · Lean.Lsp.instFromJsonSignatureHelpTriggerKind · unsupported: Lean.Parser.Term.typeAscription |
| 118 | terms | choice | 2 | 2 | 0 | 0 | 1 | Init.Data.Queue:35 · empty · unsupported: choice |
| 119 | terms | congr heterogeneous equality or implication | 2 | 2 | 0 | 0 | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap:77 · PositiveLinearMap.instFunLike · unsupported: congr heterogeneous equality or implication |
| 120 | terms | contradiction search for empty types and disequalities | 2 | 2 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:96 · div_pos · unsupported: contradiction search for empty types and disequalities |
| 121 | terms | unindexed syntax rule | 2 | 2 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:78 · ProbabilityTheory.«term__[\|_]» · unsupported: unindexed syntax rule |
| 122 | commands | attribute unification_hint._@.Init.Hints._hyg.2 | 1 | 1 | 0 | 0 | 1 | Init.Hints:14 · hint._@.Init.Hints.1215944719._hygCtx._hyg.3 · unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| 123 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 124 | olean | Mathlib.Tactic.casesM | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:176 · Sum.instLawfulFunctor_mathlib · unsupported: Mathlib.Tactic.casesM |
| 125 | olean | runtime: simproc: Int.reduceEq | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:167 · self · unsupported: simproc: Int.reduceEq |
| 126 | olean | runtime: simproc: Int.reduceNeg | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: simproc: Int.reduceNeg |
| 127 | simps | mk_iff generator | 1 | 1 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:92 · Matroid.isFlat_iff · unsupported: mk_iff generator |
| 128 | tactics | Lean.Parser.Tactic.guardTarget | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:457 · dvd_of_one_le_padicValNat · unsupported: Lean.Parser.Tactic.guardTarget |
| 129 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 130 | terms | field receiver has no type namespace | 1 | 1 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:544 · Indep.inter_isBasis_sInter · unsupported: field receiver has no type namespace |
| 131 | terms | indexed rcases | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 132 | terms | parser alias optAttrArg | 1 | 1 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:113 · Mathlib.Tactic.CategoryTheory.ToApp.to_app · unsupported: parser alias optAttrArg |
| 133 | terms | typed rcases pattern | 1 | 1 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:725 · Equiv.instNontrivialPerm · unsupported: typed rcases pattern |
| 134 | commands | meta section | 0 | 0 | 0 | 0 | 4 | Mathlib.Tactic.CategoryTheory.ToApp:32 · (unnamed command) · unsupported: meta section<br>Mathlib.Tactic.DefEqAbuse:53 · (unnamed command) · unsupported: meta section<br>Mathlib.Util.DelabNonCanonical:20 · (unnamed command) · unsupported: meta section |
| 135 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 136 | commands | set_option backward.isDefEq.respectTransparency | 0 | 0 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Orientation:213 · eq_or_eq_neg_of_isEmpty · unsupported: set_option backward.isDefEq.respectTransparency |
| 137 | terms | congr heterogeneous application | 0 | 0 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Orientation:185 · orientation_isEmpty · unsupported: congr heterogeneous application |
| 138 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 24 | mkRecallSuggestion | unsupported: Lean.Parser.Term.do | 4 |
| Mathlib.Tactic.DefEqAbuse | 53 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Order.OmegaCompletePartialOrder | 79 | OmegaCompletePartialOrder.Chain.instFunLikeNat | unsupported: Congr!.congr! | 11 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 45 | schroeder_bernstein_of_rel | unsupported: Mathlib.Tactic.setTactic | 9 |
| Lean.Compiler.LCNF.Renaming | 19 | Param.applyRenaming | unsupported: Lean.Parser.Term.do | 10 |
| Mathlib.SetTheory.Cardinal.Subfield | 33 | Operands | unsupported: non-Nat literal pattern | 20 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 75 | padicValNat.self | unsupported: Batteries.Tactic.Alias.alias | 1 |
| Std.Data.HashSet.RawDecidableEquiv | 22 | instDecidableEquiv | unsupported: ambiguous notation in a section | 2 |
| Init.Data.Queue | 35 | empty | unsupported: choice | 2 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 40 | diagonal_comp_single | unsupported: generalized field receiver type | 3 |
| Mathlib.Geometry.Convex.Cone.Pointed | 30 | _private.Mathlib.Geometry.Convex.Cone.Pointed.0.«termR≥0» | unsupported: Mathlib.Notation3.notation3 | 3 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 59 | CategoryTheory.ObjectProperty.instContainsZeroTopOfHasZeroObject | error: 1905: unsolved goals | 1 |
| Mathlib.Dynamics.FixedPoints.Defs | 42 | fixedPoints_id | error: 1107: unsolved metavariable | 1 |
| Mathlib.Tactic.CategoryTheory.ToApp | 32 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Analysis.Analytic.Composition | 107 | applyComposition_ones | unsupported: obtain without a single inferred value | 2 |
| Mathlib.Util.DelabNonCanonical | 20 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Util.Tactic | 17 | (unnamed command) | unsupported: meta section | 0 |
| Lean.Meta.Tactic.Grind.Arith.Linear | 30 | _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 | unsupported: Lean.Parser.Command.initialize | 1 |
| Mathlib.Logic.Equiv.Basic | 41 | piOptionEquivProd | error: 0: type mismatch | 6 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | — | — | no failing command observed | — |
| Mathlib.GroupTheory.Congruence.Defs | 60 | AddCon | unsupported: heartbeat limit | 284 |
| Init.Data.Iterators.Consumers.Monadic.Access | 18 | IterM.IsPlausibleNthOutputStep | unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep | 31 |
| Lean.Meta.Tactic.Grind.VarRename | 25 | collectMapVars | unsupported: Lean.Parser.Term.do | 2 |
| Lean.ResolveName | 26 | throwReservedNameNotAvailable | unsupported: Lean.Parser.Term.do | 2 |
| Std.Time.Date.Unit.Weekday | 47 | Ordinal | unsupported: deriving clause | 45 |
| Mathlib.Probability.ConditionalProbability | 70 | cond | unsupported: attribute wikidata | 33 |
| Mathlib.Lean.Meta | 23 | «let» | unsupported: Lean.Parser.Term.do | 1 |
| Mathlib.Basic.Nonempty | 37 | exists_const_iff | unsupported: invalid numeral | 4 |
| Mathlib.FieldTheory.Fixed | 62 | FixedBy.intermediateField | unsupported: parent subobject or unrecognized inherited field | 5 |
| Init.Data.Order.PackageFactories | 41 | beqOfDecidableLE | unsupported: instance priority or scope | 1 |
| Mathlib.Topology.Algebra.Order.Field | 36 | Filter.Tendsto.atTop_mul_pos | unsupported: Mathlib.Tactic.filterUpwards | 8 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 42 | MeasurePreserving | unsupported: auto parameter without declaration context | 50 |
| Mathlib.Data.Rat.BigOperators | 24 | cast_list_sum | unsupported: attribute norm_cast | 1 |
| Mathlib.MeasureTheory.Measure.OpenPos | 56 | _root_.IsOpen.measure_eq_zero_iff | error: 1897: type mismatch after simplification | 12 |
| Mathlib.Algebra.Group.WithOne.Map | 53 | map₂_bot_right | error: 0: type mismatch | 2 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 72 | esymm_zero | error: 1897: unsolved goals | 2 |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 31 | tangentConeAt_mono | unsupported: Mathlib.Tactic.GCongr.gcongr | 3 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 74 | size_updateBucket | unsupported: equation on a computed discriminant | 2 |
| Mathlib.Control.Basic | 28 | (unnamed command) | unsupported: attribute functor_norm | 0 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 34 | padicValNat_eq_emultiplicity_of_ne_one | error: 1026: rewrite pattern not found | 4 |
| Std.Data.TreeSet.Raw | — | — | no failing command observed | — |
| Init.Data.Nat.Div.Lemmas | 26 | mod_add_mod_lt | unsupported: Lean.Parser.Tactic.omega | 7 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 29 | go_Inv_of_Inv | unsupported: mixed mutual declarations | 5 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 39 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Init.Data.Range.Polymorphic.Stream | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Order | 16 | _private.Lean.Meta.Tactic.Grind.Order.0.Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.3007973156._hygCtx._hyg.2 | unsupported: Lean.Parser.Command.initialize | 1 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 27 | blastUmod | unsupported: nested proof capturing a local let | 8 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 21 | map_isUnit_iff | error: 0: could not assign tactic goal | 5 |
| Init.Hints | 14 | hint._@.Init.Hints.1215944719._hygCtx._hyg.3 | unsupported: attribute unification_hint._@.Init.Hints._hyg.2 | 1 |
| Init.Data.String.Hashable | — | — | complete match | — |
| Init.Grind.Homo.UInt8 | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 33 | blastExtract | unsupported: local where declarations | 16 |
| Init.Data.Nat.Control | 19 | forM | unsupported: Lean.Parser.Term.do | 9 |
| Lean.Data.Lsp.LanguageFeatures | 40 | Lean.Lsp.instFromJsonCompletionItemKind | unsupported: Lean.Parser.Term.do | 1 |
| Lean.Attributes | 20 | AttrM | unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed | 24 |
| Mathlib.RingTheory.Ideal.Lattice | 38 | Ideal.instIsTwoSidedBot | unsupported: rewrite relation | 1 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 33 | aux1 | unsupported: Lean.Parser.Tactic.omega | 16 |
| Init.Omega.LinearCombo | 28 | _private.Init.Omega.LinearCombo.0.Lean.Omega.instAppendString | unsupported: instance priority or scope | 1 |
| Mathlib.LinearAlgebra.Orientation | 66 | Orientation.map_apply | unsupported: heartbeat limit | 0 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 24 | IntermediateField.coe_isIntegral_iff | unsupported: heartbeat limit | 0 |
| Mathlib.Control.Traversable.Basic | 92 | ApplicativeTransformation.instCoeFunForallForall | unsupported: lambda in generated instance name | 1 |
| Std.Sat.AIG.CachedGates | 50 | mkXorCached | unsupported: nested proof capturing a local let | 3 |
| Mathlib.Combinatorics.Matroid.Closure | 92 | Matroid.isFlat_iff | unsupported: mk_iff generator | 1 |
| Std.Time.Time.HourMarker | 43 | Std.Time.instOrientedOrdHourMarker | error: 0: type mismatch | 1 |
| Init.Data.Array.MinMax | 81 | _root_.List.min_toArray | unsupported: unclosed inductive declaration | 5 |
| Std.Do.SPred.SPred | 41 | Std.Do.SPred.ext_nil_iff | unsupported: ext generator | 1 |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: Lean.Parser.Tactic.replace | 3 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 93 | GroupTopology.instTop | unsupported: nested proof capturing a local let | 6 |
| Mathlib.Basic.Finite.Prod | 42 | Prod.finite_iff | unsupported: stuck instance: Finite | 2 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 49 | PositiveLinearMap.ofClass | unsupported: inherited field type mismatch | 3 |
| Mathlib.Probability.UniformOn | 52 | uniformOn | unsupported: deriving clause | 36 |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | 20 | Prop.instDistribLattice | error: 0: eliminator argument type mismatch | 4 |
| Mathlib.Data.List.Forall2 | 33 | List.forall₂_iff | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 |
| Lean.Data.Iterators.Producers | — | — | no failing command observed | — |
| Mathlib.Logic.Function.CompTypeclasses | — | — | no failing command observed | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 19 | coeTypeSet? | unsupported: Lean.Parser.Term.do | 5 |

## Crashes, timeouts and measurement failures

0 crashes; 1 timeouts (120 s per file, including the reference check); 0 protocol errors; 1 oracle/harness errors. Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison contribute no matches; their built private-module constant counts stay in the denominator.

| Module | Outcome | Diagnostic / stage |
| --- | --- | --- |
| Mathlib.LinearAlgebra.Orientation | harness error | Lean oracle failed: /Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib/Mathlib/LinearAlgebra/Orientation.lean:349:63: error: unsolved goals case inl.inr R : Type u_1 inst✝⁶ : Field R inst✝⁵ : LinearOrder R inst✝⁴ : IsStrictOrderedRing R M : Type u_2 i |
| Mathlib.FieldTheory.IntermediateField.Algebraic | timeout | independent comparison |

## Complete files

Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Init.Data.String.Hashable, Init.Grind.Homo.UInt8

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 25 | Mathlib.Logic.Equiv.Basic: Equiv.ofFiberEquiv_map |
| commands | depends on failed declaration (upstream not resolved) | 598 | Mathlib.Tactic.DefEqAbuse: depends on failed Lean.MessageData.visitTraceNodesM |
| do | Lean.Parser.Term.do | 49 | Lean.Elab.Recall: Lean.Parser.Term.do |
| olean | runtime: registered term elaborator | 36 | Mathlib.NumberTheory.Padics.PadicVal.Basic: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| instances | stuck instance | 31 | Mathlib.Order.OmegaCompletePartialOrder: stuck instance: Membership |
| meta | alternate body: dependency outside reference set (oracle guard) | 30 | Mathlib.Geometry.Convex.Cone.Pointed: unavailable local dependency or sorry: PointedCone.ofConeComb.match_1 |
| instances | stuck coercion | 28 | Mathlib.Logic.Equiv.Basic: stuck coercion: nonconstant |
| meta | postponed elaboration | 27 | Mathlib.Order.OmegaCompletePartialOrder: postponed elaboration |
| match | type mismatch | 21 | Mathlib.Logic.Equiv.Basic: type mismatch |
| tactics | rewrite pattern not found | 16 | Mathlib.NumberTheory.Padics.PadicVal.Basic: rewrite pattern not found |
| tactics | unsolved goals | 16 | Mathlib.Analysis.Analytic.Composition: unsolved goals |
| olean | runtime: invalid module path component | 14 | Mathlib.NumberTheory.Padics.PadicVal.Basic: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component |
| match | type mismatch after simplification | 13 | Mathlib.NumberTheory.Padics.PadicVal.Basic: type mismatch after simplification |
| olean | runtime: Lean.Parser.Tactic.omega | 10 | Std.Data.DHashMap.Internal.Model: Lean.Parser.Tactic.omega |
| terms | no coercion to function or sort | 10 | Mathlib.Order.OmegaCompletePartialOrder: no coercion to function or sort |
| terms | unknown identifier | 10 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unknown identifier: push_cast |
| commands | attribute functor_norm | 8 | Mathlib.Control.Basic: attribute functor_norm |
| commands | declaration metadata differs | 8 | Std.Time.Date.Unit.Weekday: declaration metadata differs |
| match | equation on a computed discriminant | 8 | Std.Data.DHashMap.Internal.Model: equation on a computed discriminant |
| tactics | rewrite relation | 8 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: rewrite relation |
| terms | auto-bound implicit local | 8 | Mathlib.GroupTheory.Congruence.Defs: auto-bound implicit local |
| terms | unavailable field | 8 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unavailable field: Function.self |
| commands | attribute norm_cast | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| deriving | missing field FromJson instance | 7 | Lean.Data.Lsp.LanguageFeatures: missing field FromJson instance |
| terms | stuck term elaboration | 7 | Mathlib.GroupTheory.Congruence.Defs: stuck term  at 12419: nonconstant |
| commands | set_option backward.isDefEq.respectTransparency.types | 6 | Mathlib.FieldTheory.Fixed: set_option backward.isDefEq.respectTransparency.types |
| inductive | parent subobject or unrecognized inherited field | 6 | Mathlib.Order.OmegaCompletePartialOrder: parent subobject or unrecognized inherited field |
| tactics | simp made no progress | 6 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simp made no progress |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| commands | local where declarations | 5 | Mathlib.Tactic.DefEqAbuse: local where declarations |
| inductive | unclosed inductive declaration | 5 | Mathlib.Logic.Equiv.Basic: unclosed inductive declaration |
| match | nested conditional before matcher | 5 | Std.Data.DHashMap.Internal.Model: nested conditional before matcher |
| meta | Lean kernel rejected candidate value | 5 | Init.Data.Order.PackageFactories: Lean kernel rejected candidate value |
| olean | Mathlib.Tactic.convert | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| olean | Mathlib.Tactic.tacticSimp_rw___ | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.tacticSimp_rw___ |
| olean | runtime: simproc: Int.reduceNatCast | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceNatCast |
| olean | runtime: simproc: Nat.reduceEqDiff | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reduceEqDiff |
| tactics | simp unavailable definition body | 5 | Std.Data.DHashMap.Internal.Model: simp unavailable definition body |
| commands | set_option backward.isDefEq.respectTransparency | 4 | Mathlib.Analysis.Analytic.Composition: set_option backward.isDefEq.respectTransparency |
| inductive | explicit index constructor refinement | 4 | Mathlib.Data.List.Forall2: explicit index constructor refinement |
| meta | heartbeat limit | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: heartbeat limit |
| olean | Mathlib.Tactic.splitIfs | 4 | Mathlib.Logic.Equiv.Basic: Mathlib.Tactic.splitIfs |
| parser | unresolved macro-scoped identifier | 4 | Lean.Attributes: unresolved macro-scoped identifier: MessageData._@.Lean.Attributes._hyg.3 |
| tactics | Lean.Parser.Tactic.decide | 4 | Init.Data.Nat.Power2.Basic: Lean.Parser.Tactic.decide |
| terms | instance priority or scope | 4 | Init.Data.Order.PackageFactories: instance priority or scope |
| terms | intro rfl | 4 | Mathlib.Analysis.Analytic.Composition: intro rfl |
| commands | attribute export | 3 | Lean.ResolveName: attribute export |
| olean | runtime: simproc: ExistsAndEq.existsAndEq | 3 | Mathlib.SetTheory.Cardinal.SchroederBernstein: simproc: ExistsAndEq.existsAndEq |
| tactics | Lean.Parser.Tactic.replace | 3 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.replace |
| tactics | could not assign tactic goal | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: could not assign tactic goal |
| tactics | simp function argument | 3 | Mathlib.Analysis.Analytic.Composition: simp function argument |
| terms | Lean.Parser.Term.binop_lazy | 3 | Mathlib.Control.Basic: Lean.Parser.Term.binop_lazy |
| terms | ext generator | 3 | Mathlib.Geometry.Convex.Cone.Pointed: ext generator |
| terms | generalizing elimination target | 3 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: generalizing elimination target |
| terms | nested proof capturing a local let | 3 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod: nested proof capturing a local let |
| terms | rcases forward dependencies | 3 | Mathlib.Analysis.Analytic.Composition: rcases forward dependencies |
| terms | reflexivity through implicit lambdas | 3 | Mathlib.Analysis.Analytic.Composition: reflexivity through implicit lambdas |
| commands | attribute cbv_eval | 2 | Init.Data.Array.MinMax: attribute cbv_eval |
| commands | attribute mono | 2 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| commands | expected unhygienic identifier | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: expected unhygienic identifier |
| commands | unknown identifier | 2 | Lean.Attributes: unknown identifier: attributeExtension.getState |
| conv | Lean.Parser.Tactic.Conv.conv | 2 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.Conv.conv |
| deriving | JSON deriving for a non-record | 2 | Lean.Data.Lsp.LanguageFeatures: JSON deriving for a non-record |
| deriving | deriving clause | 2 | Std.Time.Date.Unit.Weekday: deriving clause |
| inductive | missing member of inductive block | 2 | Mathlib.Lean.Meta: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| meta | unsolved metavariable | 2 | Mathlib.Dynamics.FixedPoints.Defs: unsolved metavariable |
| olean | Mathlib.Tactic.GCongr.gcongr | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GCongr.gcongr |
| olean | Mathlib.Tactic.setTactic | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: Mathlib.Tactic.setTactic |
| olean | runtime: Lean.Parser.Tactic.grind | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| olean | runtime: simproc: Nat.reducePow | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reducePow |
| parser | ambiguous notation in a section | 2 | Std.Data.HashSet.RawDecidableEquiv: ambiguous notation in a section |
| tactics | Lean.Parser.Tactic.as_aux_lemma | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.as_aux_lemma |
| tactics | Lean.Parser.Tactic.guardTarget | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.guardTarget |
| terms | instance synthesis failed | 2 | Mathlib.Basic.Finite.Prod: instance synthesis failed |
| terms | missing case requiring contradiction search | 2 | Mathlib.Data.List.Forall2: missing case requiring contradiction search |
| terms | neither side of equality occurs in the type | 2 | Mathlib.Data.List.Forall2: neither side of equality occurs in the type |
| terms | obtain without a single inferred value | 2 | Mathlib.Analysis.Analytic.Composition: obtain without a single inferred value |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute fun_prop | 1 | Mathlib.Order.OmegaCompletePartialOrder: attribute fun_prop |
| commands | attribute wikidata | 1 | Mathlib.Probability.ConditionalProbability: attribute wikidata |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| commands | set_option backward.defeqAttrib.useBackward | 1 | Mathlib.Analysis.Analytic.Composition: set_option backward.defeqAttrib.useBackward |
| inductive | inductive elimination target expected | 1 | Mathlib.Logic.Equiv.Basic: inductive elimination target expected |
| inductive | inherited field type mismatch | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: inherited field type mismatch |
| inductive | nonmatching index constructor | 1 | Mathlib.Data.List.Forall2: nonmatching index constructor |
| inductive | structure field type inference | 1 | Lean.Attributes: structure field type inference |
| inductive | unknown or repeated structure field | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: unknown or repeated structure field |
| match | discriminant type reduction | 1 | Mathlib.Logic.Equiv.Basic: discriminant type reduction |
| match | eliminator argument type mismatch | 1 | Mathlib.Order.PropInstances: eliminator argument type mismatch |
| meta | context change with unassigned metavariables | 1 | Init.Omega.LinearCombo: context change with unassigned metavariables |
| olean | Aesop.Frontend.Parser.aesopTactic | 1 | Mathlib.Order.OmegaCompletePartialOrder: Aesop.Frontend.Parser.aesopTactic |
| olean | Batteries.Tactic.tacticTrans___ | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Batteries.Tactic.tacticTrans___ |
| olean | Mathlib.Tactic.Contrapose.contrapose | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.Contrapose.contrapose |
| olean | Mathlib.Tactic.filterUpwards | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.filterUpwards |
| olean | Mathlib.Tactic.lift | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.lift |
| olean | runtime: simproc: Int.reduceEq | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceEq |
| olean | runtime: simproc: Int.reduceNeg | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceNeg |
| simps | mk_iff generator | 1 | Mathlib.Combinatorics.Matroid.Closure: mk_iff generator |
| tactics | Lean.Parser.Tactic.lia | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.lia |
| tactics | Lean.Parser.Tactic.simpaUsingBang | 1 | Mathlib.Topology.Algebra.Order.Field: Lean.Parser.Tactic.simpaUsingBang |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | Nat.casesAuxOn | 1 | Mathlib.Logic.Equiv.Basic: Nat.casesAuxOn |
| tactics | simp configuration | 1 | Init.Data.Nat.Power2.Basic: simp configuration: arith |
| tactics | unavailable kernel dependency | 1 | Mathlib.Analysis.Analytic.Composition: unavailable kernel dependency: _private.Mathlib.Analysis.Normed.Operator.Basic.0.ContinuousLinearMap.uniformity_eq_seminorm._simp_1_8 |
| terms | Lean.Parser.Term.panic | 1 | Std.Time.Date.Unit.Weekday: Lean.Parser.Term.panic |
| terms | Lean.Parser.Term.unreachable | 1 | Lean.ResolveName: Lean.Parser.Term.unreachable |
| terms | Lean.modCast | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| terms | Mathlib.Meta.FunProp.funPropTacStx | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Meta.FunProp.funPropTacStx |
| terms | auto parameter without declaration context | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving: auto parameter without declaration context |
| terms | choice | 1 | Init.Data.Queue: choice |
| terms | contradiction search for empty types and disequalities | 1 | Init.Data.Nat.Div.Lemmas: contradiction search for empty types and disequalities |
| terms | custom eliminator target order | 1 | Init.Data.Nat.Div.Lemmas: custom eliminator target order |
| terms | equation proof requires cases | 1 | Std.Do.SPred.SPred: equation proof requires cases |
| terms | generalized field receiver type | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal: generalized field receiver type |
| terms | indexed rcases | 1 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | invalid numeral | 1 | Mathlib.Basic.Nonempty: invalid numeral |
| terms | non-Nat literal pattern | 1 | Mathlib.SetTheory.Cardinal.Subfield: non-Nat literal pattern |
| terms | overloaded candidate pending synthesis | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal: overloaded candidate pending synthesis |
| terms | rcases target type | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: rcases target type |
| terms | typed leading calc hole | 1 | Mathlib.MeasureTheory.Measure.Continuity: typed leading calc hole |

3,446 reference declarations were not reached; 107 were unverified because a comparison did not finish. 67 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 0 / 11 | no | ok | unsupported: command at byte 892; furthest token at byte 1024 |
| Mathlib.Tactic.DefEqAbuse | 27 / 72 | no | ok | unsupported: meta section |
| Mathlib.Order.OmegaCompletePartialOrder | 15 / 263 | no | ok | unsupported: Congr!.congr! |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 1 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 1 / 12 | no | ok | unsupported: mutual declaration modifiers |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: depends on failed Subfield.rangeOfWType |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 13 / 114 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.HashSet.RawDecidableEquiv | 0 / 2 | no | ok | — |
| Init.Data.Queue | 26 / 30 | no | ok | unsupported: depends on failed Std.Queue.empty |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 0 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 28 / 142 | no | ok | unsupported: Mathlib.Notation3.notation3 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 21 / 22 | no | ok | error: 1905: unsolved goals |
| Mathlib.Dynamics.FixedPoints.Defs | 6 / 9 | no | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 0 / 22 | no | ok | unsupported: meta section |
| Mathlib.Analysis.Analytic.Composition | 2 / 150 | no | ok | unexpected declaration |
| Mathlib.Util.DelabNonCanonical | 0 / 9 | no | ok | unsupported: meta section |
| Mathlib.Util.Tactic | 1 / 5 | no | ok | unsupported: meta section |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0 / 15 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Mathlib.Logic.Equiv.Basic | 43 / 357 | no | ok | unsupported: postponed elaboration |
| Init.Data.Nat.Power2.Basic | 1 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 21 / 22 | no | ok | — |
| Mathlib.GroupTheory.Congruence.Defs | 36 / 434 | no | ok | unsupported: depends on failed AddCon |
| Init.Data.Iterators.Consumers.Monadic.Access | 0 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 22 / 26 | no | ok | unsupported: lambda in generated instance name |
| Lean.ResolveName | 22 / 122 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Time.Date.Unit.Weekday | 45 / 96 | no | ok | unsupported: depends on failed Std.Time.Weekday.Ordinal |
| Mathlib.Probability.ConditionalProbability | 0 / 52 | no | ok | unsupported: unindexed syntax rule |
| Mathlib.Lean.Meta | 0 / 15 | no | ok | — |
| Mathlib.Basic.Nonempty | 54 / 69 | no | ok | — |
| Mathlib.FieldTheory.Fixed | 15 / 80 | no | ok | unsupported: depends on failed FixedPoints.subfield |
| Init.Data.Order.PackageFactories | 71 / 280 | no | ok | unexpected declaration |
| Mathlib.Topology.Algebra.Order.Field | 0 / 50 | no | ok | error: 2380: unsolved goals |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 0 / 50 | no | ok | unsupported: depends on failed MeasureTheory.MeasurePreserving |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 22 / 53 | no | ok | unsupported: runtime macro Mathlib.Tactic.Contrapose._aux_Mathlib_Tactic_Contrapose___macroRules_Mathlib_Tactic_Contrapose_contrapose!_1: invalid module path component |
| Mathlib.Algebra.Group.WithOne.Map | 16 / 26 | no | ok | error: 0: type mismatch |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 2 / 98 | no | ok | error: 1897: unsolved goals |
| Std.WP.Assertion | 0 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 3 / 56 | no | ok | unsupported: Batteries.Tactic.Alias.aliasLR |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 29 / 251 | no | ok | unexpected declaration |
| Mathlib.Control.Basic | 22 / 62 | no | ok | unsupported: attribute functor_norm |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 0 / 10 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 8 / 68 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0 / 5 | no | ok | unsupported: mixed mutual declarations |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 1 / 14 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Range.Polymorphic.Stream | 9 / 9 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Order | 0 / 10 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 0 / 8 | no | ok | unsupported: depends on failed Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 0 / 10 | no | ok | — |
| Init.Hints | 0 / 1 | no | ok | unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| Init.Data.String.Hashable | 9 / 9 | yes | ok | — |
| Init.Grind.Homo.UInt8 | 3 / 3 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 17 / 34 | no | ok | unsupported: depends on failed Std.Tactic.BVDecide.BVExpr.bitblast.blastExtract |
| Init.Data.Nat.Control | 0 / 41 | no | ok | — |
| Lean.Data.Lsp.LanguageFeatures | 1128 / 1898 | no | ok | unexpected declaration |
| Lean.Attributes | 66 / 293 | no | ok | unsupported: depends on failed Lean.AttrM |
| Mathlib.RingTheory.Ideal.Lattice | 10 / 19 | no | ok | unsupported: rewrite relation |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 0 / 16 | no | ok | — |
| Init.Omega.LinearCombo | 1 / 81 | no | ok | unsupported: instance priority or scope |
| Mathlib.LinearAlgebra.Orientation | 0 / 72 | no | harness error | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 0 / 35 | no | timeout | — |
| Mathlib.Control.Traversable.Basic | 37 / 74 | no | ok | unsupported: lambda in generated instance name |
| Std.Sat.AIG.CachedGates | 4 / 10 | no | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 9 / 293 | no | ok | unsupported: runtime macro Matroid._aux_Mathlib_Combinatorics_Matroid_Basic___macroRules_Matroid_aesop_mat_1: invalid module path component |
| Std.Time.Time.HourMarker | 26 / 43 | no | ok | error: 0: type mismatch |
| Init.Data.Array.MinMax | 10 / 89 | no | ok | — |
| Std.Do.SPred.SPred | 57 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | unsupported: depends on failed MeasureTheory.measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 59 / 140 | no | ok | unsupported: nested proof capturing a local let |
| Mathlib.Basic.Finite.Prod | 9 / 42 | no | ok | unsupported: stuck instance: Finite |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 17 / 77 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Mathlib.Probability.UniformOn | 0 / 36 | no | ok | unsupported: depends on failed ProbabilityTheory.uniformOn |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 9 / 36 | no | ok | — |
| Mathlib.Data.List.Forall2 | 33 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 17 / 20 | no | ok | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | — |

## Reproduce

Frontend base: `64b6ec88637869bcb019ab6e8cf04f023a1e9224`. Lean: Lean (version 4.35.0, arm64-apple-darwin24.6.0, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `07cd96728a031ec7001659ef4f2c1838f1c3d5e4ba53e6e65bcd5274eea11f2c`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 64b6ec88637869bcb019ab6e8cf04f023a1e9224 --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
