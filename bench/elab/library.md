# Strict library survey

**2,313 / 6,979 declarations matched (33.1%); 5 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

**Median strict share per file: 14.8%** across 77 nonempty files. **Without the largest file: 1,185 / 5,081 (23.3%)** across the other 79 files. Largest by Lean declaration count: `Lean.Data.Lsp.LanguageFeatures` (1,898). Empty files have no per-file share; nonempty files with no verified matches count as zero.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 187 | 28.2% | 4 | 41 | 0 |
| Std | 12 | 593 | 182 | 30.7% | 1 | 2 | 0 |
| Lean | 10 | 2387 | 1266 | 53.0% | 0 | 5 | 5 |
| Mathlib | 45 | 3336 | 678 | 20.3% | 0 | 40 | 17 |
| Init + Std | 25 | 1256 | 369 | 29.4% | 5 | 43 | 0 |
| All | 80 | 6979 | 2313 | 33.1% | 5 | 88 | 22 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 1,358; same term, other binder names: 950; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 5; same type and the kernel accepts the value: 87; different type: 88; unsupported: 941; error: 172; not reached: 3,271.

Previous frozen run (64b6ec8): 2,105 matches, 60 structural type differences and 3,446 not reached. Change on 90d6d05: +208 matches, +28 structural type differences, -175 not reached.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 22 |
| b: definitionally equal type | 61 |
| c: depends on failed declaration | 0 |
| unchecked type comparison | 5 |

Alarm outcomes: ill-typed: 2; unequal: 20. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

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
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.instDecidableEqCompletionItemTag._proof_1 | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.ResolvableCompletionItemData.mk.sizeOf_spec | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SemanticTokensOptions.mk.sizeOf_spec | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | _private.Lean.Data.Lsp.LanguageFeatures.0.Lean.Lsp.instBEqInsertReplaceEdit.beq.match_1 | unequal | — |
| Lean.Data.Lsp.LanguageFeatures | _private.Lean.Data.Lsp.LanguageFeatures.0.Lean.Lsp.instBEqResolvableCompletionItemData.beq.match_1 | unequal | — |
| Mathlib.Order.PropInstances | Prop.instDistribLattice._proof_1 | unequal | — |
| Mathlib.Order.PropInstances | Prop.instDistribLattice._proof_2 | unequal | — |
| Mathlib.Order.PropInstances | Prop.instDistribLattice._proof_3 | unequal | — |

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
| Mathlib.Logic.Equiv.Basic | Equiv.uniqueCongr._proof_1 | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.uniqueCongr._proof_2 | equal | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | CategoryTheory.Bundled._sizeOf_inst | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_3 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_4 | equal | — |
| Mathlib.FieldTheory.Fixed | FixedBy.subfield._proof_5 | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.casesOn | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.max_eq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.min_eq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.mk | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.rec | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.recOn | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.casesOn | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.isGE_compare | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.isLE_compare | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.mk | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.rec | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.recOn | equal | — |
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
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.le_refl._inherited_default | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.mk.inj | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.mk.injEq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.mk.noConfusion | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearOrderOfLEArgs.mk.sizeOf_spec | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.le_refl._default | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.mk.inj | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.mk.injEq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.mk.noConfusion | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.LinearPreorderOfLEArgs.mk.sizeOf_spec | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PartialOrderOfLEArgs.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.inj | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.injEq | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.noConfusion | equal | — |
| Init.Data.Order.PackageFactories | Std.Packages.PreorderOfLEArgs.mk.sizeOf_spec | equal | — |
| Mathlib.MeasureTheory.Measure.OpenPos | MeasureTheory.Measure.isOpenPosMeasure_smul | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.insertListₘ.match_1 | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.Raw₀.Const.insertListₘ.match_1 | equal | — |
| Mathlib.Control.Traversable.Basic | ApplicativeTransformation._sizeOf_inst | equal | — |
| Mathlib.Control.Traversable.Basic | ApplicativeTransformation.idTransformation._proof_1 | equal | — |
| Mathlib.Control.Traversable.Basic | ApplicativeTransformation.idTransformation._proof_2 | equal | — |

**unchecked type comparison**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | MeasureTheory.MeasurePreserving | unknown constant | (kernel) unknown constant 'MeasureTheory.MeasurePreserving._auto_2' |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | MeasureTheory.MeasurePreserving.map_eq | unknown constant | (kernel) unknown constant 'MeasureTheory.MeasurePreserving._auto_2' |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | MeasureTheory.MeasurePreserving.measurable | unknown constant | (kernel) unknown constant 'MeasureTheory.MeasurePreserving._auto_2' |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | MeasureTheory.MeasurePreserving.mk | unknown constant | (kernel) unknown constant 'MeasureTheory.MeasurePreserving._auto_2' |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | MeasureTheory.MeasurePreserving.mk._flat_ctor | unknown constant | (kernel) unknown constant 'MeasureTheory.MeasurePreserving._auto_2' |

For category (c) the strict driver must have reported an earlier failed declaration, and its reference constant must be absent from the candidate type and replaced by a same-named implicit binder. Generated siblings inherit that witness only across explicit type or inductive-family links in the same source command. A generated name or an earlier error by itself does not suppress an alarm. A `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.

## Cross-library root priorities

**4,186 unique declarations attributed to 643 observed roots.** 3,964 come from failed commands, 125 from dependent kernel terms, and 97 from source left unvisited after a terminal stop. 286 other nonmatching declarations lack a traced root; 107 were not verified.

An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | deriving | missing field FromJson instance | 578 | 578 | 0 | 0 | 7 | Lean.Data.Lsp.LanguageFeatures:399 · CallHierarchyItem · unsupported: missing field FromJson instance<br>Lean.Data.Lsp.LanguageFeatures:657 · ParameterInformation · unsupported: missing field FromJson instance<br>Lean.Data.Lsp.LanguageFeatures:348 · DocumentSymbolAux · unsupported: missing field FromJson instance |
| 2 | olean | runtime: registered term elaborator | 412 | 412 | 0 | 0 | 41 | Mathlib.Combinatorics.Matroid.Closure:133 · closure · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderSetOf<br>Mathlib.GroupTheory.Congruence.Defs:613 · monoid · unsupported: registered term elaborator: Mathlib.Elab.FastInstance.elabFastInstance<br>Mathlib.Analysis.Analytic.Composition:575 · compPartialSumTargetSet · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| 3 | terms | no coercion to function or sort | 339 | 266 | 73 | 0 | 41 | Mathlib.Order.OmegaCompletePartialOrder:170 · OmegaCompletePartialOrder · error: 5920: no coercion to function or sort<br>Mathlib.GroupTheory.Congruence.Defs:171 · ext' · error: 7099: no coercion to function or sort<br>Mathlib.Control.Traversable.Basic:215 · LawfulTraversable · error: 9240: no coercion to function or sort |
| 4 | inductive | missing member of inductive block | 193 | 192 | 1 | 0 | 3 | Lean.Attributes:20 · AttrM · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed<br>Mathlib.Tactic.CategoryTheory.ToApp:38 · catAppSimp · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed<br>Mathlib.Lean.Meta:75 · TacticM.runCore · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| 5 | do | Lean.Parser.Term.do | 175 | 173 | 2 | 0 | 42 | Mathlib.Tactic.DefEqAbuse:120 · visitWithM · unsupported: Lean.Parser.Term.do<br>Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: Lean.Parser.Term.do<br>Lean.Compiler.LCNF.Renaming:19 · Param.applyRenaming · unsupported: Lean.Parser.Term.do |
| 6 | deriving | JSON deriving for a non-record | 143 | 143 | 0 | 0 | 2 | Lean.Data.Lsp.LanguageFeatures:428 · SemanticTokenType · unsupported: JSON deriving for a non-record<br>Lean.Data.Lsp.LanguageFeatures:474 · SemanticTokenModifier · unsupported: JSON deriving for a non-record |
| 7 | tactics | rewrite relation | 141 | 141 | 0 | 0 | 19 | Std.Data.DHashMap.Internal.Model:246 · updateBucket · unsupported: rewrite relation<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:114 · symmetricSubalgebra · unsupported: rewrite relation<br>Init.Data.Array.MinMax:108 · _root_.List.min?_toArray · unsupported: rewrite relation |
| 8 | match | type mismatch | 127 | 127 | 0 | 0 | 31 | Mathlib.Data.List.Forall2:67 · forall₂_nil_left_iff · error: 0: type mismatch<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:101 · comp · error: 3902: type mismatch<br>Mathlib.Logic.Equiv.Basic:401 · piEquivSubtypeSigma · error: 0: type mismatch |
| 9 | instances | stuck instance | 114 | 114 | 0 | 0 | 48 | Mathlib.FieldTheory.Fixed:81 · IsInvariantSubfield.toMulSemiringAction · unsupported: stuck instance: MulDistribMulAction<br>Mathlib.GroupTheory.Congruence.Defs:607 · commSemigroup · unsupported: stuck instance: Mul<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:41 · continuous_iff · unsupported: stuck instance: TopologicalSpace |
| 10 | olean | runtime: invalid module path component | 112 | 112 | 0 | 0 | 16 | Mathlib.Analysis.Analytic.Composition:227 · comp · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:200 · esymm · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: runtime macro Matroid._aux_Mathlib_Combinatorics_Matroid_Basic___macroRules_Matroid_aesop_mat_1: invalid module path component |
| 11 | parser | could not parse command | 104 | 8 | 0 | 96 | 5 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: command at byte 7981; furthest token at byte 8311<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: command at byte 3359; furthest token at byte 3526<br>Mathlib.Order.OmegaCompletePartialOrder:493 · OmegaCompletePartialOrder.instFunLikeContinuousHom · unsupported: command at byte 18321; furthest token at byte 18360 |
| 12 | terms | stuck term elaboration | 91 | 91 | 0 | 0 | 5 | Init.Data.Order.PackageFactories:531 · Packages.LinearPreorderOfOrdArgs · unsupported: stuck term term_=_ at 23369: nonconstant<br>Mathlib.GroupTheory.Congruence.Defs:157 · rel_mk · unsupported: stuck term  at 6364: nonconstant<br>Lean.Data.Lsp.LanguageFeatures:111 · of · unsupported: stuck term Lean.Parser.Term.let at 3555: Except |
| 13 | tactics | unsolved goals | 87 | 87 | 0 | 0 | 13 | Mathlib.Logic.Equiv.Basic:66 · Perm.subtypeCongr.apply · error: 2397: unsolved goals<br>Mathlib.Dynamics.Ergodic.MeasurePreserving:168 · aeconst_comp · error: 7527: unsolved goals<br>Init.Data.Array.MinMax:187 · isSome_min?_iff · error: 5747: unsolved goals |
| 14 | deriving | deriving clause | 81 | 81 | 0 | 0 | 2 | Std.Time.Date.Unit.Weekday:47 · Ordinal · unsupported: deriving clause<br>Mathlib.Probability.UniformOn:52 · uniformOn · unsupported: deriving clause |
| 15 | terms | unknown identifier | 79 | 79 | 0 | 0 | 10 | Lean.ResolveName:48 · isReservedName · error: 2041: unknown identifier: reservedNamePredicatesExt.getState<br>Mathlib.GroupTheory.Congruence.Defs:120 · toSetoid_inj · error: 4984: unknown identifier: toSetoid_injective.eq_iff<br>Mathlib.Topology.Algebra.Order.Field:206 · tendsto_inv_atBot_nhdsLT_zero · error: 10589: unknown identifier: inv_atBot₀.le |
| 16 | meta | context change with unassigned metavariables | 78 | 78 | 0 | 0 | 2 | Init.Omega.LinearCombo:39 · LinearCombo · unsupported: context change with unassigned metavariables<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:204 · mk₀ · unsupported: context change with unassigned metavariables |
| 17 | olean | runtime: Lean.Parser.Tactic.omega | 76 | 76 | 0 | 0 | 9 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:33 · aux1 · unsupported: Lean.Parser.Tactic.omega<br>Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Div.Lemmas:59 · div_le_iff_le_mul · unsupported: Lean.Parser.Tactic.omega |
| 18 | olean | Mathlib.Tactic.splitIfs | 61 | 61 | 0 | 0 | 5 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.LinearAlgebra.Orientation:312 · det_adjustToOrientation · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Logic.Equiv.Basic:108 · subtypePreimage · unsupported: Mathlib.Tactic.splitIfs |
| 19 | terms | rcases forward dependencies | 49 | 49 | 0 | 0 | 4 | Mathlib.Logic.Equiv.Basic:320 · subtypeSubtypeEquivSubtypeExists · unsupported: rcases forward dependencies<br>Mathlib.Analysis.Analytic.Composition:548 · compChangeOfVariables · unsupported: rcases forward dependencies<br>Mathlib.GroupTheory.Congruence.Defs:123 · Con.instFunLikeForallProp · unsupported: rcases forward dependencies |
| 20 | meta | postponed elaboration | 46 | 46 | 0 | 0 | 18 | Std.WP.Assertion:53 · NondetFun · unsupported: postponed elaboration<br>Mathlib.GroupTheory.Congruence.Defs:290 · coe_mul · unsupported: postponed elaboration<br>Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: postponed elaboration |
| 21 | terms | unavailable field | 46 | 46 | 0 | 0 | 5 | Init.Data.Iterators.Consumers.Monadic.Access:18 · IterM.IsPlausibleNthOutputStep · unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:182 · padicValNat_self · unsupported: unavailable field: Function.self<br>Mathlib.Data.List.Forall2:38 · Forall₂.mp · unsupported: unavailable field: Function.mp |
| 22 | commands | set_option backward.isDefEq.respectTransparency.types | 42 | 42 | 0 | 0 | 1 | Mathlib.FieldTheory.Fixed:100 · subfield · unsupported: set_option backward.isDefEq.respectTransparency.types |
| 23 | tactics | simp unavailable definition body | 34 | 34 | 0 | 0 | 5 | Std.Data.DHashMap.Internal.Model:657 · insertMany_eq_insertListₘ · unsupported: simp unavailable definition body<br>Std.Data.DHashMap.Internal.Model:670 · eraseManyEntries_eq_eraseListₘ · unsupported: simp unavailable definition body<br>Std.Data.DHashMap.Internal.Model:736 · Const.insertMany_eq_insertListₘ · unsupported: simp unavailable definition body |
| 24 | commands | attribute wikidata | 33 | 4 | 29 | 0 | 1 | Mathlib.Probability.ConditionalProbability:70 · cond · unsupported: attribute wikidata |
| 25 | commands | Lean.Parser.Command.initialize | 32 | 32 | 0 | 0 | 28 | Lean.ResolveName:34 · Lean.reservedNamePredicatesRef · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Arith.Linear:30 · _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Order:16 · _private.Lean.Meta.Tactic.Grind.Order.0.Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.3007973156._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize |
| 26 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 31 | 31 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq<br>Mathlib.SetTheory.Cardinal.SchroederBernstein:112 · min_injective · unsupported: simproc: ExistsAndEq.existsAndEq |
| 27 | terms | reflexivity through implicit lambdas | 29 | 29 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:1062 · gather · unsupported: reflexivity through implicit lambdas<br>Init.Data.Nat.Div.Lemmas:235 · mod_eq_mod_iff · unsupported: reflexivity through implicit lambdas<br>Mathlib.RingTheory.Ideal.Lattice:104 · eq_bot_or_top · unsupported: reflexivity through implicit lambdas |
| 28 | inductive | parent subobject or unrecognized inherited field | 29 | 29 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:357 · Con.instCompleteLattice · unsupported: parent subobject or unrecognized inherited field<br>Mathlib.FieldTheory.Fixed:62 · FixedBy.intermediateField · unsupported: parent subobject or unrecognized inherited field |
| 29 | match | equation on a computed discriminant | 28 | 28 | 0 | 0 | 7 | Std.Data.DHashMap.Internal.Model:506 · getD_eq_getDₘ · unsupported: equation on a computed discriminant<br>Std.Data.DHashMap.Internal.Model:510 · get!_eq_get!ₘ · unsupported: equation on a computed discriminant<br>Std.Data.DHashMap.Internal.Model:520 · getKeyD_eq_getKeyDₘ · unsupported: equation on a computed discriminant |
| 30 | terms | non-Nat literal pattern | 28 | 28 | 0 | 0 | 4 | Mathlib.SetTheory.Cardinal.Subfield:33 · Operands · unsupported: non-Nat literal pattern<br>Lean.Data.Lsp.LanguageFeatures:289 · \| · unsupported: non-Nat literal pattern<br>Lean.Data.Lsp.LanguageFeatures:379 · Lean.Lsp.instFromJsonSymbolTag · unsupported: non-Nat literal pattern |
| 31 | olean | runtime: Lean.Parser.Tactic.grind | 28 | 28 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:96 · Perm.subtypeCongr.trans · unsupported: Lean.Parser.Tactic.grind |
| 32 | commands | local where declarations | 27 | 27 | 0 | 0 | 3 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:33 · blastExtract · unsupported: local where declarations<br>Mathlib.Tactic.DefEqAbuse:75 · visitTraceNodesM · unsupported: local where declarations<br>Mathlib.Lean.Meta:39 · intros! · unsupported: local where declarations |
| 33 | commands | attribute fun_prop | 25 | 25 | 0 | 0 | 8 | Mathlib.Order.OmegaCompletePartialOrder:256 · ωScottContinuous · unsupported: attribute fun_prop<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:46 · continuous_weights_apply · unsupported: attribute fun_prop<br>Mathlib.Order.OmegaCompletePartialOrder:274 · ωScottContinuous.id · unsupported: attribute fun_prop |
| 34 | tactics | simp function argument | 24 | 24 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: simp function argument<br>Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: simp function argument<br>Mathlib.Analysis.Analytic.Composition:162 · compContinuousLinearMap_applyComposition · unsupported: simp function argument |
| 35 | commands | attribute cbv_eval | 24 | 24 | 0 | 0 | 2 | Init.Data.Array.MinMax:116 · min?_toList · unsupported: attribute cbv_eval<br>Init.Data.Array.MinMax:156 · max?_toList · unsupported: attribute cbv_eval |
| 36 | terms | explicit mode for non-identifier | 24 | 24 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:505 · comap · unsupported: explicit mode for non-identifier |
| 37 | parser | unresolved macro-scoped identifier | 23 | 12 | 11 | 0 | 5 | Mathlib.Geometry.Convex.Cone.Pointed:182 · hull · unsupported: unresolved macro-scoped identifier: R._@.Mathlib.Geometry.Convex.Cone.Pointed._hyg.2<br>Lean.Attributes:137 · throwAttrMustBeGlobal · unsupported: unresolved macro-scoped identifier: MessageData._@.Lean.Attributes._hyg.3<br>Lean.Attributes:140 · throwAttrDeclInImportedModule · unsupported: unresolved macro-scoped identifier: MessageData._@.Lean.Attributes._hyg.3 |
| 38 | inductive | inherited field type mismatch | 23 | 23 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · unsupported: inherited field type mismatch<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:49 · PositiveLinearMap.ofClass · unsupported: inherited field type mismatch |
| 39 | terms | nested proof capturing a local let | 20 | 20 | 0 | 0 | 4 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:27 · blastUmod · unsupported: nested proof capturing a local let<br>Mathlib.Topology.Algebra.Group.GroupTopology:93 · GroupTopology.instTop · unsupported: nested proof capturing a local let<br>Std.Sat.AIG.CachedGates:50 · mkXorCached · unsupported: nested proof capturing a local let |
| 40 | tactics | simp made no progress | 16 | 16 | 0 | 0 | 5 | Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: simp made no progress<br>Mathlib.Order.PropInstances:95 · eq_top_iff_refl_of_subsingleton · error: 2687: simp made no progress<br>Mathlib.MeasureTheory.Measure.OpenPos:77 · _root_.IsOpen.measure_zero_iff_eq_empty · error: 2933: simp made no progress |
| 41 | tactics | Lean.Parser.Tactic.decide | 16 | 16 | 0 | 0 | 4 | Std.Time.Time.HourMarker:71 · toRelative · unsupported: Lean.Parser.Tactic.decide<br>Init.Data.Nat.Power2.Basic:49 · isPowerOfTwo_one · unsupported: Lean.Parser.Tactic.decide<br>Std.Time.Time.HourMarker:63 · toAbsolute · unsupported: Lean.Parser.Tactic.decide |
| 42 | inductive | blocked inherited field assignment | 16 | 16 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:573 · mulOneClass · unsupported: blocked inherited field assignment<br>Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · unsupported: blocked inherited field assignment |
| 43 | olean | Mathlib.Tactic.GCongr.gcongr | 16 | 16 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:63 · tangentConeAt_mono_nhds · unsupported: Mathlib.Tactic.GCongr.gcongr<br>Mathlib.Analysis.Calculus.TangentCone.Basic:31 · tangentConeAt_mono · unsupported: Mathlib.Tactic.GCongr.gcongr |
| 44 | olean | Mathlib.Tactic.tacticSimp_rw___ | 15 | 15 | 0 | 0 | 5 | Mathlib.Geometry.Convex.Cone.Pointed:136 · _root_.ConvexCone.toPointedCone · unsupported: Mathlib.Tactic.tacticSimp_rw___<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:157 · rename · unsupported: Mathlib.Tactic.tacticSimp_rw___<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:722 · padicValInt.mul · unsupported: Mathlib.Tactic.tacticSimp_rw___ |
| 45 | terms | Congr!.congr! | 15 | 6 | 9 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:79 · OmegaCompletePartialOrder.Chain.instFunLikeNat · unsupported: Congr!.congr!<br>Mathlib.GroupTheory.Congruence.Defs:117 · toSetoid_injective · unsupported: Congr!.congr! |
| 46 | inductive | dependent parent structure assignment | 15 | 15 | 0 | 0 | 1 | Init.Data.Order.PackageFactories:131 · PreorderPackage.ofLE · unsupported: dependent parent structure assignment |
| 47 | commands | attribute functor_norm | 13 | 13 | 0 | 0 | 8 | Mathlib.Control.Basic:53 · seq_map_assoc · unsupported: attribute functor_norm<br>Mathlib.Control.Traversable.Basic:128 · preserves_pure · unsupported: attribute functor_norm<br>Mathlib.Control.Basic:61 · map_seq · unsupported: attribute functor_norm |
| 48 | inductive | unclosed inductive declaration | 13 | 13 | 0 | 0 | 5 | Init.Data.Array.MinMax:81 · _root_.List.min_toArray · unsupported: unclosed inductive declaration<br>Mathlib.Logic.Equiv.Basic:387 · sigmaOptionEquivOfSome · unsupported: unclosed inductive declaration<br>Init.Data.Array.MinMax:121 · _root_.List.max_toArray · unsupported: unclosed inductive declaration |
| 49 | commands | attribute to_fun | 13 | 13 | 0 | 0 | 4 | Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:863 · AnalyticAt.comp_of_eq · unsupported: attribute to_fun |
| 50 | tactics | simp configuration | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith |
| 51 | olean | runtime: simproc: Nat.reduceEqDiff | 12 | 12 | 0 | 0 | 5 | Init.Data.Nat.Div.Lemmas:119 · succ_div_of_dvd · unsupported: simproc: Nat.reduceEqDiff<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceEqDiff<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:119 · eq_zero_of_not_dvd · unsupported: simproc: Nat.reduceEqDiff |
| 52 | olean | Aesop.Frontend.Parser.aesopTactic | 12 | 12 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: Aesop.Frontend.Parser.aesopTactic |
| 53 | tactics | unavailable kernel dependency | 12 | 12 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:339 · id · unsupported: unavailable kernel dependency: _private.Mathlib.Analysis.Normed.Operator.Basic.0.ContinuousLinearMap.uniformity_eq_seminorm._simp_1_8 |
| 54 | terms | typed leading calc hole | 12 | 12 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:119 · _root_.Monotone.measure_iInter · unsupported: typed leading calc hole |
| 55 | commands | attribute norm_cast | 11 | 11 | 0 | 0 | 8 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast<br>Mathlib.Geometry.Convex.Cone.Pointed:156 · _root_.ConvexCone.coe_toPointedCone · unsupported: attribute norm_cast |
| 56 | olean | Mathlib.Tactic.convert | 11 | 11 | 0 | 0 | 7 | Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · unsupported: Mathlib.Tactic.convert<br>Mathlib.Combinatorics.Matroid.Closure:536 · Indep.inter_isBasis_iInter · unsupported: Mathlib.Tactic.convert<br>Mathlib.Analysis.Analytic.Composition:117 · applyComposition_single · unsupported: Mathlib.Tactic.convert |
| 57 | inductive | inductive elimination target expected | 11 | 11 | 0 | 0 | 3 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · error: 25243: inductive elimination target expected<br>Mathlib.LinearAlgebra.Orientation:115 · Orientation.map_of_isEmpty · error: 3984: inductive elimination target expected<br>Mathlib.LinearAlgebra.Orientation:247 · orientation_eq_or_eq_neg · error: 9393: inductive elimination target expected |
| 58 | commands | Lean.Parser.Command.classAbbrev | 11 | 11 | 0 | 0 | 1 | Std.WP.Assertion:33 · abbrev · unsupported: Lean.Parser.Command.classAbbrev |
| 59 | instances | stuck coercion | 10 | 10 | 0 | 0 | 10 | Std.Data.DHashMap.Internal.Model:488 · get?_eq_get?ₘ · unsupported: stuck coercion: Eq<br>Std.Data.DHashMap.Internal.Model:497 · getEntry?_eq_getEntry?ₘ · unsupported: stuck coercion: Eq<br>Std.Data.DHashMap.Internal.Model:500 · getEntryD_eq_getEntryDₘ · unsupported: stuck coercion: Eq |
| 60 | tactics | could not assign tactic goal | 10 | 10 | 0 | 0 | 2 | Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · error: 0: could not assign tactic goal<br>Mathlib.GroupTheory.MonoidLocalization.Divisibility:30 · map_dvd_map · error: 0: could not assign tactic goal |
| 61 | terms | Lean.modCast | 10 | 10 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast |
| 62 | match | type mismatch after simplification | 9 | 9 | 0 | 0 | 5 | Std.Data.DHashMap.Internal.Model:97 · bucket_updateBucket · error: 3588: type mismatch after simplification<br>Init.Data.Array.MinMax:99 · min_toList · error: 2687: type mismatch after simplification<br>Init.Data.Array.MinMax:104 · min_eq_min_toList · error: 2852: type mismatch after simplification |
| 63 | meta | unsolved metavariable | 9 | 9 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:161 · tangentConeAt_subset_zero · error: 6907: unsolved metavariable<br>Mathlib.Dynamics.FixedPoints.Defs:42 · fixedPoints_id · error: 1107: unsolved metavariable |
| 64 | terms | neither side of equality occurs in the type | 9 | 9 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:116 · left_unique_forall₂' · error: 4427: neither side of equality occurs in the type<br>Mathlib.Data.List.Forall2:124 · right_unique_forall₂' · error: 4861: neither side of equality occurs in the type |
| 65 | olean | Mathlib.Tactic.setTactic | 9 | 9 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: Mathlib.Tactic.setTactic |
| 66 | meta | heartbeat limit | 8 | 8 | 0 | 0 | 19 | Mathlib.Order.PropInstances:81 · codisjoint_iff · unsupported: heartbeat limit<br>Mathlib.Topology.Algebra.Order.Field:187 · inv_atBot₀ · unsupported: heartbeat limit<br>Mathlib.FieldTheory.IntermediateField.Algebraic:24 · IntermediateField.coe_isIntegral_iff · unsupported: heartbeat limit |
| 67 | terms | instance priority or scope | 8 | 8 | 0 | 0 | 8 | Init.Omega.LinearCombo:31 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instToStringInt · unsupported: instance priority or scope<br>Init.Data.Order.PackageFactories:41 · beqOfDecidableLE · unsupported: instance priority or scope<br>Mathlib.LinearAlgebra.Orientation:196 · (unnamed command) · unsupported: instance priority or scope |
| 68 | commands | expected unhygienic identifier | 8 | 8 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:113 · UniqueDiffWithinAt.closure · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Calculus.TangentCone.Basic:106 · UniqueDiffWithinAt.mono · unsupported: expected unhygienic identifier |
| 69 | match | nested conditional before matcher | 8 | 8 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:31 · mod_add_mod_eq · unsupported: nested conditional before matcher<br>Std.Data.DHashMap.Internal.Model:236 · uset · unsupported: nested conditional before matcher |
| 70 | terms | Mathlib.Meta.FunProp.funPropTacStx | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: Mathlib.Meta.FunProp.funPropTacStx |
| 71 | commands | scoped or local attribute | 7 | 7 | 0 | 0 | 9 | Mathlib.Logic.Equiv.Basic:444 · Equiv.sigmaAssoc.eq_1 · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute |
| 72 | terms | missing case requiring contradiction search | 7 | 7 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:159 · forall₂_zip · unsupported: missing case requiring contradiction search<br>Mathlib.Data.List.Forall2:146 · forall₂_of_length_eq_of_get · unsupported: missing case requiring contradiction search |
| 73 | terms | equation proof requires cases | 7 | 7 | 0 | 0 | 1 | Std.Do.SPred.SPred:156 · conjunction_apply · unsupported: equation proof requires cases |
| 74 | tactics | Lean.Parser.Tactic.lia | 6 | 6 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:555 · range_pow_padicValNat_subset_divisors · unsupported: Lean.Parser.Tactic.lia<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:527 · nat_log_eq_padicValNat_iff · unsupported: Lean.Parser.Tactic.lia |
| 75 | terms | generalizing elimination target | 6 | 6 | 0 | 0 | 2 | Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · unsupported: generalizing elimination target<br>Mathlib.LinearAlgebra.Orientation:147 · map_orientation_eq_det_inv_smul · unsupported: generalizing elimination target |
| 76 | inductive | unknown or repeated structure field | 6 | 6 | 0 | 0 | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap:93 · id · error: 3537: unknown or repeated structure field |
| 77 | terms | lambda in generated instance name | 5 | 5 | 0 | 0 | 5 | Lean.Meta.Tactic.Grind.VarRename:37 · Lean.Meta.Grind.instCoeFunVarRenameForallVar · unsupported: lambda in generated instance name<br>Mathlib.Control.Traversable.Basic:92 · ApplicativeTransformation.instCoeFunForallForall · unsupported: lambda in generated instance name<br>Mathlib.Logic.Equiv.Basic:1000 · Equiv.instAssociativeCoeForallForallArrowCongr · unsupported: lambda in generated instance name |
| 78 | olean | runtime: simproc: Int.reduceNatCast | 5 | 5 | 0 | 0 | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic:150 · of_int · unsupported: simproc: Int.reduceNatCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:108 · of_nat · unsupported: simproc: Int.reduceNatCast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:163 · of_nat · unsupported: simproc: Int.reduceNatCast |
| 79 | olean | runtime: simproc: Nat.reducePow | 5 | 5 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:563 · range_pow_padicValNat_subset_divisors' · unsupported: simproc: Nat.reducePow<br>Init.Data.Nat.Power2.Basic:53 · isPowerOfTwo_mul_two_of_isPowerOfTwo · unsupported: simproc: Nat.reducePow |
| 80 | parser | non-application notation choice: | 5 | 5 | 0 | 0 | 2 | Lean.Attributes:263 · registerParametricAttributeExt · unsupported: non-application notation choice: <br>Init.Data.Queue:35 · empty · unsupported: non-application notation choice:  |
| 81 | tactics | Nat.casesAuxOn | 5 | 5 | 0 | 0 | 2 | Mathlib.Logic.Equiv.Basic:206 · sigmaNatSucc · unsupported: Nat.casesAuxOn<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:504 · padicValNat_le_nat_log · unsupported: Nat.casesAuxOn |
| 82 | terms | instance synthesis failed | 5 | 5 | 0 | 0 | 2 | Mathlib.Basic.Finite.Prod:183 · Finite.image2 · error: 6282: instance synthesis failed<br>Mathlib.Basic.Finite.Prod:97 · fintypeImage2 · error: 3274: instance synthesis failed |
| 83 | terms | invalid numeral | 5 | 5 | 0 | 0 | 2 | Mathlib.Basic.Nonempty:37 · exists_const_iff · unsupported: invalid numeral<br>Mathlib.RingTheory.Ideal.Lattice:41 · Ideal.instIsTwoSidedTop · unsupported: invalid numeral |
| 84 | commands | local Lean.Parser.Command.attribute | 5 | 5 | 0 | 0 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:80 · topologicalSpace · unsupported: local Lean.Parser.Command.attribute |
| 85 | terms | mixed mutual declarations | 5 | 5 | 0 | 0 | 1 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas:29 · go_Inv_of_Inv · unsupported: mixed mutual declarations |
| 86 | terms | nested trailing rcases alternatives | 5 | 5 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:275 · tendsto_const_mul_pow_nhds_iff' · unsupported: nested trailing rcases alternatives |
| 87 | inductive | ordered simp recursor or projection | 4 | 4 | 0 | 0 | 4 | Mathlib.Topology.Algebra.Order.Field:47 · Filter.Tendsto.pos_mul_atTop · unsupported: ordered simp recursor or projection<br>Mathlib.Topology.Algebra.Order.Field:155 · Filter.Tendsto.neg_mul_atTop · unsupported: ordered simp recursor or projection<br>Mathlib.Topology.Algebra.Order.Field:175 · Filter.Tendsto.pos_mul_atBot · unsupported: ordered simp recursor or projection |
| 88 | olean | unavailable resolved constant | 4 | 4 | 0 | 0 | 3 | Mathlib.Combinatorics.Matroid.Closure:413 · Indep.insert_sdiff_indep_iff · unsupported: unavailable resolved constant<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:95 · esymm_pair_one · unsupported: unavailable resolved constant<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:99 · esymm_pair_two · unsupported: unavailable resolved constant |
| 89 | terms | intro rfl | 4 | 4 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:220 · mod_mod_eq_mod_mod_of_dvd · unsupported: intro rfl<br>Mathlib.Analysis.Analytic.Composition:1022 · sigma_composition_eq_iff · unsupported: intro rfl<br>Init.Data.Nat.Div.Lemmas:228 · mod_mod_eq_mod_mod_mod_of_dvd · unsupported: intro rfl |
| 90 | olean | Batteries.Tactic.Alias.aliasLR | 4 | 4 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · unsupported: Batteries.Tactic.Alias.aliasLR<br>Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · unsupported: Batteries.Tactic.Alias.aliasLR |
| 91 | olean | runtime: lean_string_intercalate | 4 | 4 | 0 | 0 | 2 | Lean.ResolveName:105 · Lean.ResolveName.backward.privateInPublic · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate<br>Lean.ResolveName:112 · Lean.ResolveName.backward.privateInPublic.warn · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate |
| 92 | tactics | rewrite pattern not found | 4 | 4 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:51 · lt_div_iff_mul_lt · error: 1409: rewrite pattern not found<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:588 · padicValNat_factorial_mul_add · error: 26136: rewrite pattern not found |
| 93 | inductive | nested inductive predicate recursive call | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:262 · rel_filterMap · unsupported: nested inductive predicate recursive call |
| 94 | olean | Mathlib.Tactic.filterUpwards | 4 | 4 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:36 · Filter.Tendsto.atTop_mul_pos · unsupported: Mathlib.Tactic.filterUpwards |
| 95 | terms | in-place definitional hypothesis change | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:249 · rel_filter · unsupported: in-place definitional hypothesis change |
| 96 | inductive | missing inherited field or unresolved default | 3 | 3 | 0 | 0 | 3 | Mathlib.Control.Basic:179 · Sum.instLawfulMonad_mathlib · unsupported: missing inherited field or unresolved default<br>Std.Time.Time.HourMarker:46 · Std.Time.instTransOrdHourMarker · unsupported: missing inherited field or unresolved default<br>Std.Time.Time.HourMarker:49 · Std.Time.instLawfulEqOrdHourMarker · unsupported: missing inherited field or unresolved default |
| 97 | olean | Batteries.Tactic.Alias.alias | 3 | 3 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:75 · padicValNat.self · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:48 · padicValNat_def' · unsupported: Batteries.Tactic.Alias.alias |
| 98 | terms | ext generator | 3 | 3 | 0 | 0 | 3 | Mathlib.Geometry.Convex.Cone.Pointed:123 · PointedCone.ext_iff · unsupported: ext generator<br>Std.Do.SPred.SPred:41 · Std.Do.SPred.ext_nil_iff · unsupported: ext generator<br>Std.Do.SPred.SPred:45 · Std.Do.SPred.ext_cons_iff · unsupported: ext generator |
| 99 | terms | obtain without a single inferred value | 3 | 3 | 0 | 0 | 2 | Mathlib.Analysis.Analytic.Composition:107 · applyComposition_ones · unsupported: obtain without a single inferred value<br>Mathlib.Topology.Algebra.Order.Field:97 · IsStrictOrderedRing.toContinuousInv₀ · unsupported: obtain without a single inferred value |
| 100 | conv | Lean.Parser.Tactic.Conv.conv | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:168 · add_div · unsupported: Lean.Parser.Tactic.Conv.conv |
| 101 | tactics | Lean.Parser.Tactic.as_aux_lemma | 3 | 3 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:281 · subtypeEquiv_symm · unsupported: Lean.Parser.Tactic.as_aux_lemma |
| 102 | tactics | Lean.Parser.Tactic.simpaUsingBang | 3 | 3 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:84 · tendsto_pow_neg_atTop · unsupported: Lean.Parser.Tactic.simpaUsingBang |
| 103 | terms | custom eliminator target order | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:256 · base_induction · unsupported: custom eliminator target order |
| 104 | terms | generalized field receiver type | 3 | 3 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal:40 · diagonal_comp_single · unsupported: generalized field receiver type |
| 105 | terms | rcases target type | 3 | 3 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:82 · mem_closure_of_nonempty_tangentConeAt · unsupported: rcases target type |
| 106 | commands | attribute mono | 2 | 2 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono |
| 107 | commands | depends on failed declaration (upstream not resolved) | 2 | 2 | 0 | 0 | 2 | Mathlib.Lean.Meta:79 · TacticM.runCore' · unsupported: depends on failed Lean.Elab.Tactic.TacticM.runCore<br>Mathlib.Tactic.DefEqAbuse:248 · findSynthSuccessApps · unsupported: depends on failed Lean.MessageData.visitTraceNodesM |
| 108 | commands | unknown identifier | 2 | 2 | 0 | 0 | 2 | Lean.Attributes:494 · isAttribute · error: 23114: unknown identifier: attributeExtension.getState<br>Lean.Attributes:497 · getAttributeNames · error: 23239: unknown identifier: attributeExtension.getState |
| 109 | commands | local Lean.Parser.Command.universe | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:95 · toNatTrans_congr · unsupported: local Lean.Parser.Command.universe |
| 110 | inductive | nested anonymous constructor with one field | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:94 · OmegaCompletePartialOrder.Chain.instInhabited · unsupported: nested anonymous constructor with one field |
| 111 | olean | runtime: lean_string_isempty | 2 | 2 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:104 · Lean.Lsp.instToJsonCompletionIdentifier · unsupported: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| 112 | parser | unconsumed command syntax | 2 | 1 | 0 | 1 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:133 · _private.Mathlib.Tactic.CategoryTheory.ToApp.0.Mathlib.Tactic.CategoryTheory.ToApp.initFn._@.Mathlib.Tactic.CategoryTheory.ToApp.3382173775._hygCtx._hyg.2 · unsupported: unconsumed syntax at byte 6288 |
| 113 | terms | Lean.Parser.Term.typeAscription | 2 | 2 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:680 · Lean.Lsp.instFromJsonSignatureHelpTriggerKind · unsupported: Lean.Parser.Term.typeAscription |
| 114 | terms | congr heterogeneous equality or implication | 2 | 2 | 0 | 0 | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap:77 · PositiveLinearMap.instFunLike · unsupported: congr heterogeneous equality or implication |
| 115 | terms | contradiction search for empty types and disequalities | 2 | 2 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:96 · div_pos · unsupported: contradiction search for empty types and disequalities |
| 116 | terms | unindexed syntax rule | 2 | 2 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:78 · ProbabilityTheory.«term__[\|_]» · unsupported: unindexed syntax rule |
| 117 | commands | attribute unification_hint._@.Init.Hints._hyg.2 | 1 | 1 | 0 | 0 | 1 | Init.Hints:14 · hint._@.Init.Hints.1215944719._hygCtx._hyg.3 · unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| 118 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 119 | olean | Mathlib.Tactic.casesM | 1 | 1 | 0 | 0 | 1 | Mathlib.Control.Basic:176 · Sum.instLawfulFunctor_mathlib · unsupported: Mathlib.Tactic.casesM |
| 120 | olean | runtime: simproc: Int.reduceEq | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:167 · self · unsupported: simproc: Int.reduceEq |
| 121 | olean | runtime: simproc: Int.reduceNeg | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: simproc: Int.reduceNeg |
| 122 | simps | mk_iff generator | 1 | 1 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:92 · Matroid.isFlat_iff · unsupported: mk_iff generator |
| 123 | tactics | Lean.Parser.Tactic.guardTarget | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:457 · dvd_of_one_le_padicValNat · unsupported: Lean.Parser.Tactic.guardTarget |
| 124 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 125 | terms | ambiguous or unavailable refl lemma | 1 | 1 | 0 | 0 | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving:107 · of_semiconj · unsupported: ambiguous or unavailable refl lemma |
| 126 | terms | field receiver has no type namespace | 1 | 1 | 0 | 0 | 1 | Mathlib.Combinatorics.Matroid.Closure:544 · Indep.inter_isBasis_sInter · unsupported: field receiver has no type namespace |
| 127 | terms | indexed rcases | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 128 | terms | overloaded candidate pending synthesis | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:485 · padicValNat_primes · unsupported: overloaded candidate pending synthesis |
| 129 | terms | parser alias optAttrArg | 1 | 1 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:113 · Mathlib.Tactic.CategoryTheory.ToApp.to_app · unsupported: parser alias optAttrArg |
| 130 | terms | typed rcases pattern | 1 | 1 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:725 · Equiv.instNontrivialPerm · unsupported: typed rcases pattern |
| 131 | commands | meta section | 0 | 0 | 0 | 0 | 4 | Mathlib.Tactic.CategoryTheory.ToApp:32 · (unnamed command) · unsupported: meta section<br>Mathlib.Tactic.DefEqAbuse:53 · (unnamed command) · unsupported: meta section<br>Mathlib.Util.DelabNonCanonical:20 · (unnamed command) · unsupported: meta section |
| 132 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 133 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 2 | Mathlib.GroupTheory.Congruence.Defs:733 · (unnamed command) · error: 34343: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target |
| 134 | commands | set_option backward.isDefEq.respectTransparency | 0 | 0 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Orientation:213 · eq_or_eq_neg_of_isEmpty · unsupported: set_option backward.isDefEq.respectTransparency |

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
| Std.Data.HashSet.RawDecidableEquiv | — | — | complete match | — |
| Init.Data.Queue | 35 | empty | unsupported: non-application notation choice:  | 2 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 40 | diagonal_comp_single | unsupported: generalized field receiver type | 3 |
| Mathlib.Geometry.Convex.Cone.Pointed | 114 | toConvexCone_injective | unsupported: registered term elaborator: Lean.Elab.Term.CoeImpl._aux_Mathlib_Tactic_Coe___elabRules_Lean_Elab_Term_CoeImpl_term(↑)_1 | 3 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | — | — | no failing command observed | — |
| Mathlib.Dynamics.FixedPoints.Defs | 42 | fixedPoints_id | error: 1107: unsolved metavariable | 1 |
| Mathlib.Tactic.CategoryTheory.ToApp | 32 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Analysis.Analytic.Composition | 107 | applyComposition_ones | unsupported: obtain without a single inferred value | 2 |
| Mathlib.Util.DelabNonCanonical | 20 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Util.Tactic | 17 | (unnamed command) | unsupported: meta section | 0 |
| Lean.Meta.Tactic.Grind.Arith.Linear | 30 | _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 | unsupported: Lean.Parser.Command.initialize | 1 |
| Mathlib.Logic.Equiv.Basic | 41 | piOptionEquivProd | error: 0: type mismatch | 6 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | — | — | no failing command observed | — |
| Mathlib.GroupTheory.Congruence.Defs | 117 | toSetoid_injective | unsupported: Congr!.congr! | 4 |
| Init.Data.Iterators.Consumers.Monadic.Access | 18 | IterM.IsPlausibleNthOutputStep | unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep | 31 |
| Lean.Meta.Tactic.Grind.VarRename | 25 | collectMapVars | unsupported: Lean.Parser.Term.do | 2 |
| Lean.ResolveName | 26 | throwReservedNameNotAvailable | unsupported: Lean.Parser.Term.do | 2 |
| Std.Time.Date.Unit.Weekday | 47 | Ordinal | unsupported: deriving clause | 45 |
| Mathlib.Probability.ConditionalProbability | 70 | cond | unsupported: attribute wikidata | 33 |
| Mathlib.Lean.Meta | 23 | «let» | unsupported: Lean.Parser.Term.do | 1 |
| Mathlib.Basic.Nonempty | 37 | exists_const_iff | unsupported: invalid numeral | 4 |
| Mathlib.FieldTheory.Fixed | 62 | FixedBy.intermediateField | unsupported: parent subobject or unrecognized inherited field | 5 |
| Init.Data.Order.PackageFactories | 41 | beqOfDecidableLE | unsupported: instance priority or scope | 1 |
| Mathlib.Topology.Algebra.Order.Field | 36 | Filter.Tendsto.atTop_mul_pos | unsupported: Mathlib.Tactic.filterUpwards | 4 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 61 | congr | unsupported: registered term elaborator: Filter.elabEventuallyEq | 1 |
| Mathlib.Data.Rat.BigOperators | 24 | cast_list_sum | unsupported: attribute norm_cast | 1 |
| Mathlib.MeasureTheory.Measure.OpenPos | 77 | _root_.IsOpen.measure_zero_iff_eq_empty | error: 2933: simp made no progress | 1 |
| Mathlib.Algebra.Group.WithOne.Map | 53 | map₂_bot_right | error: 0: type mismatch | 2 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 85 | pow_smul_esymm | unsupported: rewrite relation | 1 |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 31 | tangentConeAt_mono | unsupported: Mathlib.Tactic.GCongr.gcongr | 3 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 74 | size_updateBucket | unsupported: equation on a computed discriminant | 2 |
| Mathlib.Control.Basic | 28 | (unnamed command) | unsupported: attribute functor_norm | 0 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 48 | padicValNat_def' | unsupported: Batteries.Tactic.Alias.alias | 1 |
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
| Lean.Attributes | 20 | AttrM | unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed | 189 |
| Mathlib.RingTheory.Ideal.Lattice | 38 | Ideal.instIsTwoSidedBot | unsupported: rewrite relation | 1 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 33 | aux1 | unsupported: Lean.Parser.Tactic.omega | 16 |
| Init.Omega.LinearCombo | 28 | _private.Init.Omega.LinearCombo.0.Lean.Omega.instAppendString | unsupported: instance priority or scope | 1 |
| Mathlib.LinearAlgebra.Orientation | 72 | Orientation.map_refl | unsupported: rewrite relation | 0 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 24 | IntermediateField.coe_isIntegral_iff | unsupported: heartbeat limit | 0 |
| Mathlib.Control.Traversable.Basic | 92 | ApplicativeTransformation.instCoeFunForallForall | unsupported: lambda in generated instance name | 1 |
| Std.Sat.AIG.CachedGates | 50 | mkXorCached | unsupported: nested proof capturing a local let | 3 |
| Mathlib.Combinatorics.Matroid.Closure | 92 | Matroid.isFlat_iff | unsupported: mk_iff generator | 1 |
| Std.Time.Time.HourMarker | 43 | Std.Time.instOrientedOrdHourMarker | error: 0: type mismatch | 1 |
| Init.Data.Array.MinMax | 81 | _root_.List.min_toArray | unsupported: unclosed inductive declaration | 5 |
| Std.Do.SPred.SPred | 41 | Std.Do.SPred.ext_nil_iff | unsupported: ext generator | 1 |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: postponed elaboration | 3 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 93 | GroupTopology.instTop | unsupported: nested proof capturing a local let | 6 |
| Mathlib.Basic.Finite.Prod | 42 | Prod.finite_iff | unsupported: stuck instance: Finite | 2 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 49 | PositiveLinearMap.ofClass | unsupported: inherited field type mismatch | 3 |
| Mathlib.Probability.UniformOn | 52 | uniformOn | unsupported: deriving clause | 36 |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | 81 | codisjoint_iff | unsupported: heartbeat limit | 6 |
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

Std.Data.HashSet.RawDecidableEquiv, Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Init.Data.String.Hashable, Init.Grind.Homo.UInt8

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 22 | Mathlib.Logic.Equiv.Basic: Equiv.ofFiberEquiv_map |
| commands | depends on failed declaration (upstream not resolved) | 508 | Mathlib.Tactic.DefEqAbuse: depends on failed Lean.MessageData.visitTraceNodesM |
| do | Lean.Parser.Term.do | 51 | Lean.Elab.Recall: Lean.Parser.Term.do |
| olean | runtime: registered term elaborator | 44 | Mathlib.NumberTheory.Padics.PadicVal.Basic: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| terms | no coercion to function or sort | 43 | Mathlib.Order.OmegaCompletePartialOrder: no coercion to function or sort |
| meta | alternate body: dependency outside reference set (oracle guard) | 37 | Mathlib.Geometry.Convex.Cone.Pointed: unavailable local dependency or sorry: PointedCone.ofConeComb.match_1 |
| instances | stuck instance | 36 | Mathlib.Order.OmegaCompletePartialOrder: stuck instance: Membership |
| match | type mismatch | 27 | Mathlib.Logic.Equiv.Basic: type mismatch |
| instances | stuck coercion | 26 | Mathlib.Logic.Equiv.Basic: stuck coercion: nonconstant |
| meta | postponed elaboration | 16 | Mathlib.Order.OmegaCompletePartialOrder: postponed elaboration |
| tactics | unsolved goals | 16 | Mathlib.Logic.Equiv.Basic: unsolved goals |
| olean | runtime: invalid module path component | 15 | Mathlib.NumberTheory.Padics.PadicVal.Basic: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component |
| tactics | rewrite relation | 13 | Mathlib.Topology.Algebra.Order.Field: rewrite relation |
| olean | runtime: Lean.Parser.Tactic.omega | 10 | Std.Data.DHashMap.Internal.Model: Lean.Parser.Tactic.omega |
| terms | unknown identifier | 9 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unknown identifier: push_cast |
| commands | attribute functor_norm | 8 | Mathlib.Control.Basic: attribute functor_norm |
| commands | declaration metadata differs | 8 | Std.Time.Date.Unit.Weekday: declaration metadata differs |
| match | type mismatch after simplification | 8 | Std.Data.DHashMap.Internal.Model: type mismatch after simplification |
| olean | Mathlib.Tactic.convert | 8 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| terms | unavailable field | 8 | Mathlib.NumberTheory.Padics.PadicVal.Basic: unavailable field: Function.self |
| commands | attribute norm_cast | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| deriving | missing field FromJson instance | 7 | Lean.Data.Lsp.LanguageFeatures: missing field FromJson instance |
| match | equation on a computed discriminant | 7 | Std.Data.DHashMap.Internal.Model: equation on a computed discriminant |
| olean | runtime: simproc: Nat.reduceEqDiff | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reduceEqDiff |
| commands | set_option backward.isDefEq.respectTransparency.types | 6 | Mathlib.FieldTheory.Fixed: set_option backward.isDefEq.respectTransparency.types |
| tactics | simp made no progress | 6 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simp made no progress |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| commands | local where declarations | 5 | Mathlib.Tactic.DefEqAbuse: local where declarations |
| inductive | unclosed inductive declaration | 5 | Mathlib.Logic.Equiv.Basic: unclosed inductive declaration |
| olean | Mathlib.Tactic.tacticSimp_rw___ | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.tacticSimp_rw___ |
| parser | unresolved macro-scoped identifier | 5 | Mathlib.Geometry.Convex.Cone.Pointed: unresolved macro-scoped identifier: R._@.Mathlib.Geometry.Convex.Cone.Pointed._hyg.2 |
| tactics | simp unavailable definition body | 5 | Std.Data.DHashMap.Internal.Model: simp unavailable definition body |
| commands | set_option backward.isDefEq.respectTransparency | 4 | Mathlib.Analysis.Analytic.Composition: set_option backward.isDefEq.respectTransparency |
| inductive | ordered simp recursor or projection | 4 | Mathlib.Topology.Algebra.Order.Field: ordered simp recursor or projection |
| olean | Mathlib.Tactic.splitIfs | 4 | Mathlib.Logic.Equiv.Basic: Mathlib.Tactic.splitIfs |
| olean | runtime: simproc: Int.reduceNatCast | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Int.reduceNatCast |
| tactics | Lean.Parser.Tactic.decide | 4 | Init.Data.Nat.Power2.Basic: Lean.Parser.Tactic.decide |
| terms | instance priority or scope | 4 | Init.Data.Order.PackageFactories: instance priority or scope |
| terms | intro rfl | 4 | Mathlib.Analysis.Analytic.Composition: intro rfl |
| terms | stuck term elaboration | 4 | Mathlib.GroupTheory.Congruence.Defs: stuck term  at 6364: nonconstant |
| match | nested conditional before matcher | 3 | Std.Data.DHashMap.Internal.Model: nested conditional before matcher |
| meta | Lean kernel rejected candidate value | 3 | Lean.Data.Lsp.LanguageFeatures: Lean kernel rejected candidate value |
| tactics | could not assign tactic goal | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: could not assign tactic goal |
| tactics | simp function argument | 3 | Mathlib.Analysis.Analytic.Composition: simp function argument |
| terms | ext generator | 3 | Mathlib.Geometry.Convex.Cone.Pointed: ext generator |
| terms | generalizing elimination target | 3 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: generalizing elimination target |
| terms | nested proof capturing a local let | 3 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod: nested proof capturing a local let |
| terms | overloaded candidate pending synthesis | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: overloaded candidate pending synthesis |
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
| meta | context change with unassigned metavariables | 2 | Init.Omega.LinearCombo: context change with unassigned metavariables |
| meta | unsolved metavariable | 2 | Mathlib.Dynamics.FixedPoints.Defs: unsolved metavariable |
| olean | Mathlib.Tactic.GCongr.gcongr | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GCongr.gcongr |
| olean | Mathlib.Tactic.setTactic | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: Mathlib.Tactic.setTactic |
| olean | runtime: Lean.Parser.Tactic.grind | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| olean | runtime: simproc: ExistsAndEq.existsAndEq | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: simproc: ExistsAndEq.existsAndEq |
| olean | runtime: simproc: Nat.reducePow | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reducePow |
| parser | non-application notation choice: | 2 | Init.Data.Queue: non-application notation choice: |
| tactics | Lean.Parser.Tactic.as_aux_lemma | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.as_aux_lemma |
| tactics | Lean.Parser.Tactic.guardTarget | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.guardTarget |
| tactics | rewrite pattern not found | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: rewrite pattern not found |
| terms | Lean.modCast | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| terms | instance synthesis failed | 2 | Mathlib.Basic.Finite.Prod: instance synthesis failed |
| terms | missing case requiring contradiction search | 2 | Mathlib.Data.List.Forall2: missing case requiring contradiction search |
| terms | neither side of equality occurs in the type | 2 | Mathlib.Data.List.Forall2: neither side of equality occurs in the type |
| terms | obtain without a single inferred value | 2 | Mathlib.Analysis.Analytic.Composition: obtain without a single inferred value |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute fun_prop | 1 | Mathlib.Order.OmegaCompletePartialOrder: attribute fun_prop |
| commands | attribute wikidata | 1 | Mathlib.Probability.ConditionalProbability: attribute wikidata |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| commands | set_option backward.defeqAttrib.useBackward | 1 | Mathlib.Analysis.Analytic.Composition: set_option backward.defeqAttrib.useBackward |
| inductive | blocked inherited field assignment | 1 | Mathlib.GroupTheory.Congruence.Defs: blocked inherited field assignment |
| inductive | dependent parent structure assignment | 1 | Init.Data.Order.PackageFactories: dependent parent structure assignment |
| inductive | inductive elimination target expected | 1 | Mathlib.Logic.Equiv.Basic: inductive elimination target expected |
| inductive | inherited field type mismatch | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: inherited field type mismatch |
| inductive | nested inductive predicate recursive call | 1 | Mathlib.Data.List.Forall2: nested inductive predicate recursive call |
| inductive | parent subobject or unrecognized inherited field | 1 | Mathlib.FieldTheory.Fixed: parent subobject or unrecognized inherited field |
| inductive | unknown or repeated structure field | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: unknown or repeated structure field |
| match | discriminant type reduction | 1 | Mathlib.Logic.Equiv.Basic: discriminant type reduction |
| meta | heartbeat limit | 1 | Mathlib.Order.PropInstances: heartbeat limit |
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
| terms | Mathlib.Meta.FunProp.funPropTacStx | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Meta.FunProp.funPropTacStx |
| terms | ambiguous or unavailable refl lemma | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving: ambiguous or unavailable refl lemma |
| terms | contradiction search for empty types and disequalities | 1 | Init.Data.Nat.Div.Lemmas: contradiction search for empty types and disequalities |
| terms | custom eliminator target order | 1 | Init.Data.Nat.Div.Lemmas: custom eliminator target order |
| terms | equation proof requires cases | 1 | Std.Do.SPred.SPred: equation proof requires cases |
| terms | explicit mode for non-identifier | 1 | Mathlib.GroupTheory.Congruence.Defs: explicit mode for non-identifier |
| terms | generalized field receiver type | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal: generalized field receiver type |
| terms | in-place definitional hypothesis change | 1 | Mathlib.Data.List.Forall2: in-place definitional hypothesis change |
| terms | indexed rcases | 1 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | invalid numeral | 1 | Mathlib.Basic.Nonempty: invalid numeral |
| terms | nested trailing rcases alternatives | 1 | Mathlib.Topology.Algebra.Order.Field: nested trailing rcases alternatives |
| terms | non-Nat literal pattern | 1 | Mathlib.SetTheory.Cardinal.Subfield: non-Nat literal pattern |
| terms | rcases target type | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: rcases target type |
| terms | typed leading calc hole | 1 | Mathlib.MeasureTheory.Measure.Continuity: typed leading calc hole |

3,271 reference declarations were not reached; 107 were unverified because a comparison did not finish. 87 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 0 / 11 | no | ok | unsupported: command at byte 892; furthest token at byte 1024 |
| Mathlib.Tactic.DefEqAbuse | 27 / 72 | no | ok | unsupported: meta section |
| Mathlib.Order.OmegaCompletePartialOrder | 17 / 263 | no | ok | unsupported: Congr!.congr! |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 1 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 1 / 12 | no | ok | unsupported: mutual declaration modifiers |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: depends on failed Subfield.rangeOfWType |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 22 / 114 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.HashSet.RawDecidableEquiv | 2 / 2 | yes | ok | — |
| Init.Data.Queue | 26 / 30 | no | ok | unsupported: depends on failed Std.Queue.empty |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 0 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 30 / 142 | no | ok | unsupported: depends on failed ConvexCone.toPointedCone |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 21 / 22 | no | ok | — |
| Mathlib.Dynamics.FixedPoints.Defs | 6 / 9 | no | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 0 / 22 | no | ok | unsupported: meta section |
| Mathlib.Analysis.Analytic.Composition | 2 / 150 | no | ok | unexpected declaration |
| Mathlib.Util.DelabNonCanonical | 0 / 9 | no | ok | unsupported: meta section |
| Mathlib.Util.Tactic | 1 / 5 | no | ok | unsupported: meta section |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0 / 15 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Mathlib.Logic.Equiv.Basic | 53 / 357 | no | ok | unsupported: postponed elaboration |
| Init.Data.Nat.Power2.Basic | 1 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 21 / 22 | no | ok | — |
| Mathlib.GroupTheory.Congruence.Defs | 90 / 434 | no | ok | unsupported: Congr!.congr! |
| Init.Data.Iterators.Consumers.Monadic.Access | 0 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 22 / 26 | no | ok | unsupported: lambda in generated instance name |
| Lean.ResolveName | 27 / 122 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Time.Date.Unit.Weekday | 47 / 96 | no | ok | unsupported: depends on failed Std.Time.Weekday.Ordinal |
| Mathlib.Probability.ConditionalProbability | 0 / 52 | no | ok | unsupported: unindexed syntax rule |
| Mathlib.Lean.Meta | 0 / 15 | no | ok | — |
| Mathlib.Basic.Nonempty | 54 / 69 | no | ok | — |
| Mathlib.FieldTheory.Fixed | 15 / 80 | no | ok | unsupported: depends on failed FixedPoints.subfield |
| Init.Data.Order.PackageFactories | 119 / 280 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Topology.Algebra.Order.Field | 6 / 50 | no | ok | unsupported: heartbeat limit |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 30 / 50 | no | ok | unexpected declaration |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 28 / 53 | no | ok | unsupported: runtime macro Mathlib.Tactic.Contrapose._aux_Mathlib_Tactic_Contrapose___macroRules_Mathlib_Tactic_Contrapose_contrapose!_1: invalid module path component |
| Mathlib.Algebra.Group.WithOne.Map | 16 / 26 | no | ok | error: 0: type mismatch |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 2 / 98 | no | ok | unsupported: rewrite relation |
| Std.WP.Assertion | 0 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 3 / 56 | no | ok | unsupported: Batteries.Tactic.Alias.aliasLR |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 29 / 251 | no | ok | unexpected declaration |
| Mathlib.Control.Basic | 25 / 62 | no | ok | unsupported: attribute functor_norm |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 1 / 10 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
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
| Lean.Attributes | 88 / 293 | no | ok | unsupported: depends on failed Lean.AttrM |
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
| Mathlib.Order.PropInstances | 14 / 36 | no | ok | unexpected declaration |
| Mathlib.Data.List.Forall2 | 34 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 17 / 20 | no | ok | — |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | — |

## Reproduce

Frontend base: `90d6d0558f16518e65d24895c2b252ff6c7540cc`. Lean: Lean (version 4.35.0, arm64-apple-darwin24.6.0, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `552dffb2043034fc324281ba75808d6585f614688034193713df4a3f029e7241`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 90d6d0558f16518e65d24895c2b252ff6c7540cc --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
