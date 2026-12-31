# Strict library survey

**714 / 6,979 declarations matched (10.2%); 3 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

| Group | Files | Lean constants | Matched | Share | Complete files | Wrong types |
| --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 98 | 14.8% | 3 | 15 |
| Std | 12 | 593 | 133 | 22.4% | 0 | 8 |
| Lean | 10 | 2387 | 223 | 9.3% | 0 | 13 |
| Mathlib | 45 | 3336 | 260 | 7.8% | 0 | 56 |
| Init + Std | 25 | 1256 | 231 | 18.4% | 3 | 23 |
| All | 80 | 6979 | 714 | 10.2% | 3 | 92 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Named verdict totals: same term: 393; same term, other binder names: 319; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 2; same type and the kernel accepts the value: 31; different type: 92; unsupported: 1,168; error: 218; not reached: 4,684.

Previous frozen run (41fb32a): 473 / 6,979 (6.8%), 69 wrong types and 5,337 not reached. Change on 430cb8c: +241 matches, +23 wrong types, -653 not reached.

## Cross-library root priorities

**5,948 unique declarations attributed to 901 observed roots.** 5,747 come from failed commands, 35 from dependent kernel terms, and 166 from source left unvisited after a terminal stop. 214 other nonmatching declarations lack a traced root; 72 were not verified.

First, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | inductive | deriving Lean.FromJson | 853 | 853 | 0 | 0 | 29 | Lean.Data.Lsp.LanguageFeatures:657 · ParameterInformation · unsupported: deriving Lean.FromJson<br>Lean.Data.Lsp.LanguageFeatures:584 · InlayHintLabelPart · unsupported: deriving Lean.FromJson<br>Lean.Data.Lsp.LanguageFeatures:713 · Color · unsupported: deriving Lean.FromJson |
| 2 | inductive | deriving Hashable | 701 | 701 | 0 | 0 | 8 | Lean.Data.Lsp.LanguageFeatures:260 · SymbolKind · unsupported: deriving Hashable<br>Init.Data.String.Hashable:16 · Hashable · unsupported: deriving Hashable<br>Lean.Data.Lsp.LanguageFeatures:29 · CompletionItemKind · unsupported: deriving Hashable |
| 3 | instances | stuck instance | 487 | 487 | 0 | 0 | 83 | Std.Data.DHashMap.Internal.Model:47 · bucket · unsupported: stuck instance: LT<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:109 · IsSymmetric · unsupported: stuck instance: CommSemiring<br>Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:28 · ExtractTarget · unsupported: stuck instance: DecidableEq |
| 4 | terms | unavailable field | 437 | 437 | 0 | 0 | 174 | Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: unavailable field: Matroid.IsFlat<br>Init.Data.Iterators.Consumers.Monadic.Access:60 · IteratorAccess · unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep<br>Mathlib.Analysis.Analytic.Composition:1080 · length_gather · unsupported: unavailable field: Composition.gather |
| 5 | meta | unassigned declaration metavariable | 376 | 376 | 0 | 0 | 10 | Mathlib.GroupTheory.Congruence.Defs:60 · AddCon · unsupported: unassigned declaration metavariable<br>Mathlib.Control.Traversable.Basic:73 · ApplicativeTransformation · unsupported: unassigned declaration metavariable<br>Mathlib.MeasureTheory.Measure.OpenPos:38 · IsOpenPosMeasure · unsupported: unassigned declaration metavariable |
| 6 | meta | postponed elaboration | 237 | 237 | 0 | 0 | 82 | Mathlib.Order.OmegaCompletePartialOrder:170 · OmegaCompletePartialOrder · unsupported: postponed elaboration<br>Std.WP.Assertion:53 · NondetFun · unsupported: postponed elaboration<br>Mathlib.GroupTheory.Congruence.Defs:197 · toQuotient · unsupported: postponed elaboration |
| 7 | inductive | autoParam structure field | 224 | 224 | 0 | 0 | 4 | Init.Data.Order.PackageFactories:59 · Packages.PreorderOfLEArgs · unsupported: autoParam structure field<br>Lean.Attributes:25 · AttributeImplCore · unsupported: autoParam structure field<br>Mathlib.CategoryTheory.ConcreteCategory.Bundled:35 · Bundled · unsupported: autoParam structure field |
| 8 | inductive | deriving Lean.ToJson | 207 | 207 | 0 | 0 | 5 | Lean.Data.Lsp.LanguageFeatures:428 · SemanticTokenType · unsupported: deriving Lean.ToJson<br>Lean.Data.Lsp.LanguageFeatures:474 · SemanticTokenModifier · unsupported: deriving Lean.ToJson<br>Lean.Data.Lsp.LanguageFeatures:204 · Hover · unsupported: deriving Lean.ToJson |
| 9 | inductive | missing member of inductive block | 189 | 188 | 1 | 0 | 2 | Lean.Attributes:20 · AttrM · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed<br>Mathlib.Tactic.CategoryTheory.ToApp:38 · catAppSimp · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| 10 | parser | could not parse command | 179 | 17 | 2 | 160 | 6 | Mathlib.Geometry.Convex.Cone.Pointed:30 · _private.Mathlib.Geometry.Convex.Cone.Pointed.0.«termR≥0» · unsupported: command at byte 858; furthest token at byte 864<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: command at byte 3359; furthest token at byte 3504<br>Lean.Elab.Recall:33 · elabRecall? · unsupported: command at byte 892; furthest token at byte 1024 |
| 11 | commands | expected unhygienic identifier | 163 | 163 | 0 | 0 | 9 | Mathlib.Logic.Equiv.Basic:66 · Perm.subtypeCongr.apply · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: expected unhygienic identifier<br>Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:33 · aux1 · unsupported: expected unhygienic identifier |
| 12 | olean | runtime: lean_string_contains | 131 | 131 | 0 | 0 | 13 | Mathlib.Analysis.Analytic.Composition:536 · compPartialSumSource · unsupported: runtime macro _aux_Init_NotationExtra___macroRules_termΣ_,__1: lean_string_contains<br>Std.Data.DHashMap.Internal.Model:408 · insertListₘ · unsupported: runtime macro _aux_Init_NotationExtra___macroRules_term_×__1_1: lean_string_contains<br>Mathlib.Logic.Equiv.Basic:351 · subtypeSigmaEquiv · unsupported: runtime macro _aux_Init_NotationExtra___macroRules_termΣ_,__1: lean_string_contains |
| 13 | terms | Lean.Parser.Term.do | 119 | 116 | 3 | 0 | 23 | Mathlib.Tactic.DefEqAbuse:120 · visitWithM · unsupported: Lean.Parser.Term.do<br>Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: Lean.Parser.Term.do<br>Init.Data.Nat.Control:19 · forM · unsupported: Lean.Parser.Term.do |
| 14 | terms | auto-bound implicit local | 114 | 114 | 0 | 0 | 25 | Init.Data.Iterators.Consumers.Monadic.Access:18 · IterM.IsPlausibleNthOutputStep · unsupported: auto-bound implicit local<br>Mathlib.GroupTheory.Congruence.Defs:711 · liftOnUnits · unsupported: auto-bound implicit local<br>Mathlib.FieldTheory.Fixed:181 · minpoly · unsupported: auto-bound implicit local |
| 15 | olean | runtime: registered term elaborator | 92 | 92 | 0 | 0 | 27 | Mathlib.Combinatorics.Matroid.Closure:133 · closure · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderSetOf<br>Mathlib.MeasureTheory.Measure.OpenPos:113 · eqOn_open_of_ae_eq · unsupported: registered term elaborator: Filter.elabEventuallyEq<br>Mathlib.Topology.Algebra.Group.GroupTopology:180 · coinduced · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| 16 | inductive | deriving clause | 81 | 81 | 0 | 0 | 2 | Std.Time.Date.Unit.Weekday:47 · Ordinal · unsupported: deriving clause<br>Mathlib.Probability.UniformOn:52 · uniformOn · unsupported: deriving clause |
| 17 | meta | context change with unassigned metavariables | 76 | 76 | 0 | 0 | 1 | Init.Omega.LinearCombo:39 · LinearCombo · unsupported: context change with unassigned metavariables |
| 18 | olean | runtime: invalid module path component | 65 | 65 | 0 | 0 | 10 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:200 · esymm · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:607 · padicValNat_factorial · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.Analysis.Calculus.TangentCone.Basic:37 · tangentConeAt_mono_field · unsupported: runtime macro Mathlib.Tactic.GRewrite._aux_Mathlib_Tactic_GRewrite_Elab___macroRules_Mathlib_Tactic_GRewrite_grwSeq_1: invalid module path component |
| 19 | instances | stuck coercion | 61 | 61 | 0 | 0 | 28 | Mathlib.SetTheory.Cardinal.Subfield:33 · Operands · unsupported: stuck coercion: nonconstant<br>Mathlib.Order.OmegaCompletePartialOrder:92 · coe_toOrderHom · unsupported: stuck coercion: nonconstant<br>Mathlib.Logic.Equiv.Basic:683 · swap_eq_update · unsupported: stuck coercion: nonconstant |
| 20 | commands | attribute export | 53 | 53 | 0 | 0 | 3 | Lean.ResolveName:48 · isReservedName · unsupported: attribute export<br>Lean.Attributes:523 · updateEnvAttributesImpl · unsupported: attribute export<br>Lean.Attributes:535 · getNumBuiltinAttributesImpl · unsupported: attribute export |
| 21 | terms | auto parameter without declaration context | 50 | 50 | 0 | 0 | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving:42 · MeasurePreserving · unsupported: auto parameter without declaration context |
| 22 | olean | Mathlib.Tactic.splitIfs | 48 | 48 | 0 | 0 | 4 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Logic.Equiv.Basic:108 · subtypePreimage · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Logic.Equiv.Basic:631 · swapCore_comm · unsupported: Mathlib.Tactic.splitIfs |
| 23 | terms | unknown identifier | 47 | 47 | 0 | 0 | 31 | Mathlib.Topology.Algebra.Group.GroupTopology:128 · GroupTopology.instSemilatticeInf · error: 4355: unknown identifier: toTopologicalSpace_injective.semilatticeInf<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:265 · padicValRat_le_padicValRat_iff · error: 10522: unknown identifier: finite_int_prime_iff<br>Mathlib.Analysis.Calculus.TangentCone.Basic:286 · uniqueDiffWithinAt_of_mem_nhds · error: 11535: unknown identifier: uniqueDiffWithinAt_univ.inter |
| 24 | match | type mismatch | 40 | 40 | 0 | 0 | 8 | Mathlib.Data.List.Forall2:67 · forall₂_nil_left_iff · error: 0: type mismatch<br>Mathlib.Logic.Equiv.Basic:411 · subtypePiEquivPi · error: 0: type mismatch<br>Mathlib.Algebra.Group.WithOne.Map:53 · map₂_bot_right · error: 0: type mismatch |
| 25 | olean | runtime: Lean.Parser.Tactic.omega | 38 | 38 | 0 | 0 | 7 | Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Control:61 · foldM · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Div.Lemmas:26 · mod_add_mod_lt · unsupported: Lean.Parser.Tactic.omega |
| 26 | commands | attribute simps! | 36 | 36 | 0 | 0 | 6 | Mathlib.Algebra.Order.Module.PositiveLinearMap:101 · comp · unsupported: attribute simps!<br>Mathlib.Logic.Equiv.Basic:982 · piCongrSet · unsupported: attribute simps!<br>Mathlib.Order.OmegaCompletePartialOrder:525 · ofFun · unsupported: attribute simps! |
| 27 | inductive | structure field equations, where or private declaration | 35 | 35 | 0 | 0 | 14 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: structure field equations, where or private declaration<br>Lean.Data.Lsp.LanguageFeatures:573 · Lean.Lsp.instFromJsonInlayHintTooltip · unsupported: structure field equations, where or private declaration<br>Lean.Attributes:48 · Lean.instToStringAttributeKind · unsupported: structure field equations, where or private declaration |
| 28 | commands | attribute wikidata | 33 | 4 | 29 | 0 | 1 | Mathlib.Probability.ConditionalProbability:70 · cond · unsupported: attribute wikidata |
| 29 | commands | Lean.Parser.Command.initialize | 32 | 32 | 0 | 0 | 28 | Lean.ResolveName:34 · Lean.reservedNamePredicatesRef · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Arith.Linear:30 · _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Order:16 · _private.Lean.Meta.Tactic.Grind.Order.0.Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.3007973156._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize |
| 30 | terms | stuck term elaboration | 30 | 30 | 0 | 0 | 11 | Mathlib.GroupTheory.Congruence.Defs:189 · Quotient · unsupported: stuck term  at 7940: Setoid<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:68 · le_emultiplicity_iff_replicate_subperm_primeFactorsList · unsupported: stuck term term_≤_ at 2191: nonconstant<br>Init.Data.Order.PackageFactories:516 · _root_.Std.OrientedCmp.of_gt_iff_lt · unsupported: stuck term term_=_ at 21602: nonconstant |
| 31 | terms | Lean.Parser.Term.haveI | 26 | 26 | 0 | 0 | 4 | Init.Data.Array.MinMax:23 · min · unsupported: Lean.Parser.Term.haveI<br>Mathlib.Topology.Algebra.Group.GroupTopology:50 · continuous_mul' · unsupported: Lean.Parser.Term.haveI<br>Init.Data.Array.MinMax:52 · max · unsupported: Lean.Parser.Term.haveI |
| 32 | olean | runtime: Lean.Parser.Tactic.grind | 24 | 24 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:96 · Perm.subtypeCongr.trans · unsupported: Lean.Parser.Tactic.grind |
| 33 | parser | unresolved macro-scoped identifier | 23 | 23 | 0 | 0 | 16 | Mathlib.Order.OmegaCompletePartialOrder:634 · toMono · unsupported: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.3<br>Mathlib.Order.OmegaCompletePartialOrder:493 · OmegaCompletePartialOrder.instFunLikeContinuousHom · unsupported: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2<br>Mathlib.Order.OmegaCompletePartialOrder:501 · OmegaCompletePartialOrder.instPartialOrderContinuousHom · unsupported: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2 |
| 34 | tactics | rewrite pattern not found | 23 | 23 | 0 | 0 | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic:462 · padicValNat_dvd_iff_le_of_ne_one · error: 20022: rewrite pattern not found<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:34 · padicValNat_eq_emultiplicity_of_ne_one · error: 1026: rewrite pattern not found<br>Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · error: 12136: rewrite pattern not found |
| 35 | inductive | inherited field type mismatch | 23 | 23 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · unsupported: inherited field type mismatch<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:49 · PositiveLinearMap.ofClass · unsupported: inherited field type mismatch |
| 36 | meta | unsolved metavariable | 21 | 21 | 0 | 0 | 4 | Std.Time.Time.HourMarker:71 · toRelative · error: 1749: unsolved metavariable<br>Mathlib.Analysis.Analytic.Composition:107 · applyComposition_ones · error: 5386: unsolved metavariable<br>Mathlib.Tactic.DefEqAbuse:294 · isIdenticalSidesStr · error: 15368: unsolved metavariable |
| 37 | terms | set builder binder predicate | 20 | 20 | 0 | 0 | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein:108 · sets · unsupported: set builder binder predicate<br>Mathlib.Dynamics.FixedPoints.Defs:27 · fixedPoints · unsupported: set builder binder predicate |
| 38 | commands | attribute fun_prop | 19 | 19 | 0 | 0 | 8 | Mathlib.Order.OmegaCompletePartialOrder:314 · ωScottContinuous.const · unsupported: attribute fun_prop<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:46 · continuous_weights_apply · unsupported: attribute fun_prop<br>Mathlib.Order.OmegaCompletePartialOrder:274 · ωScottContinuous.id · unsupported: attribute fun_prop |
| 39 | tactics | too many alternative parameters | 18 | 18 | 0 | 0 | 5 | Mathlib.Analysis.Calculus.TangentCone.Basic:161 · tangentConeAt_subset_zero · error: 6755: too many alternative parameters<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:555 · range_pow_padicValNat_subset_divisors · error: 24547: too many alternative parameters<br>Mathlib.Order.OmegaCompletePartialOrder:79 · OmegaCompletePartialOrder.Chain.instFunLikeNat · error: 2432: too many alternative parameters |
| 40 | inductive | blocked inherited field assignment | 18 | 18 | 0 | 0 | 3 | Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: blocked inherited field assignment<br>Mathlib.Order.PropInstances:20 · Prop.instDistribLattice · unsupported: blocked inherited field assignment<br>Mathlib.Topology.Algebra.Group.GroupTopology:93 · GroupTopology.instTop · unsupported: blocked inherited field assignment |
| 41 | terms | field receiver has no type namespace | 17 | 17 | 0 | 0 | 12 | Init.Data.Nat.Div.Lemmas:63 · le_mul_iff_le_left · unsupported: field receiver has no type namespace<br>Mathlib.MeasureTheory.Measure.OpenPos:60 · measure_pos_of_nonempty_interior · unsupported: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:544 · Indep.inter_isBasis_sInter · unsupported: field receiver has no type namespace |
| 42 | inductive | parent subobject or unrecognized inherited field | 17 | 17 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:110 · map · unsupported: parent subobject or unrecognized inherited field<br>Mathlib.FieldTheory.IntermediateField.Algebraic:28 · Subalgebra.IsAlgebraic.toIntermediateField · unsupported: parent subobject or unrecognized inherited field |
| 43 | tactics | simp made no progress | 15 | 15 | 0 | 0 | 4 | Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: simp made no progress<br>Mathlib.Data.List.Forall2:249 · rel_filter · error: 11094: simp made no progress<br>Mathlib.Order.PropInstances:95 · eq_top_iff_refl_of_subsingleton · error: 2687: simp made no progress |
| 44 | terms | sparse catch-all with dependent columns | 15 | 15 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:215 · rel_append · unsupported: sparse catch-all with dependent columns |
| 45 | tactics | Lean.Parser.Tactic.replace | 14 | 14 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:119 · succ_div_of_dvd · unsupported: Lean.Parser.Tactic.replace<br>Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: Lean.Parser.Tactic.replace<br>Init.Data.Nat.Div.Lemmas:145 · succ_div_of_not_dvd · unsupported: Lean.Parser.Tactic.replace |
| 46 | commands | attribute cbv_eval | 14 | 14 | 0 | 0 | 2 | Init.Data.Array.MinMax:116 · min?_toList · unsupported: attribute cbv_eval<br>Init.Data.Array.MinMax:156 · max?_toList · unsupported: attribute cbv_eval |
| 47 | terms | rcases forward dependencies | 14 | 14 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:320 · subtypeSubtypeEquivSubtypeExists · unsupported: rcases forward dependencies |
| 48 | commands | attribute functor_norm | 13 | 13 | 0 | 0 | 8 | Mathlib.Control.Basic:53 · seq_map_assoc · unsupported: attribute functor_norm<br>Mathlib.Control.Traversable.Basic:128 · preserves_pure · unsupported: attribute functor_norm<br>Mathlib.Control.Basic:61 · map_seq · unsupported: attribute functor_norm |
| 49 | parser | macro-scoped case tag | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: macro-scoped case tag |
| 50 | match | equation generation requires the owner's exposure in module mode | 12 | 12 | 0 | 0 | 4 | Std.Do.SPred.SPred:156 · conjunction_apply · unsupported: equation generation requires the owner's exposure in module mode<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:95 · of_ne_one_ne_zero · unsupported: equation generation requires the owner's exposure in module mode<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:115 · eq_zero_iff · unsupported: equation generation requires the owner's exposure in module mode |
| 51 | tactics | rewrite relation | 12 | 12 | 0 | 0 | 3 | Std.Data.DHashMap.Internal.Model:544 · modify_eq_alter · unsupported: rewrite relation<br>Mathlib.RingTheory.Ideal.Lattice:38 · Ideal.instIsTwoSidedBot · unsupported: rewrite relation<br>Std.Data.DHashMap.Internal.Model:574 · modify_eq_alter · unsupported: rewrite relation |
| 52 | meta | unsolved universe constraints | 12 | 12 | 0 | 0 | 2 | Std.Data.DHashMap.Internal.Model:65 · updateAllBuckets · unsupported: unsolved universe constraints<br>Mathlib.Control.Basic:172 · Sum.instMonad_mathlib · unsupported: unsolved universe constraints |
| 53 | tactics | Lean.Parser.Tactic.congr | 12 | 12 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Group.GroupTopology:68 · toTopologicalSpace_injective · unsupported: Lean.Parser.Tactic.congr<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:77 · PositiveLinearMap.instFunLike · unsupported: Lean.Parser.Tactic.congr |
| 54 | parser | unconsumed command syntax | 11 | 5 | 0 | 6 | 2 | Mathlib.Lean.Meta:45 · intros! · unsupported: unconsumed syntax at byte 1436<br>Mathlib.Tactic.CategoryTheory.ToApp:133 · _private.Mathlib.Tactic.CategoryTheory.ToApp.0.Mathlib.Tactic.CategoryTheory.ToApp.initFn._@.Mathlib.Tactic.CategoryTheory.ToApp.3382173775._hygCtx._hyg.2 · unsupported: unconsumed syntax at byte 6288 |
| 55 | commands | Lean.Parser.Command.classAbbrev | 11 | 11 | 0 | 0 | 1 | Std.WP.Assertion:33 · abbrev · unsupported: Lean.Parser.Command.classAbbrev |
| 56 | inductive | inductive elimination target expected | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · error: 25243: inductive elimination target expected |
| 57 | tactics | simp expression | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:432 · sigmaSubtype · unsupported: simp expression |
| 58 | commands | attribute norm_cast | 10 | 10 | 0 | 0 | 7 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast<br>Mathlib.Data.Rat.BigOperators:50 · cast_prod · unsupported: attribute norm_cast |
| 59 | tactics | unsolved goals | 10 | 10 | 0 | 0 | 6 | Mathlib.Topology.Algebra.Order.Field:275 · tendsto_const_mul_pow_nhds_iff' · error: 14091: unsolved goals<br>Mathlib.Logic.Equiv.Basic:556 · Perm.extendDomain_apply_image · error: 23401: unsolved goals<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:76 · esymm_of_card_lt · error: 2006: unsolved goals |
| 60 | olean | Mathlib.Tactic.GCongr.gcongr | 10 | 10 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:63 · tangentConeAt_mono_nhds · unsupported: Mathlib.Tactic.GCongr.gcongr<br>Mathlib.Analysis.Calculus.TangentCone.Basic:31 · tangentConeAt_mono · unsupported: Mathlib.Tactic.GCongr.gcongr |
| 61 | tactics | conjunctive simp theorem preprocessing | 10 | 10 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:183 · forall₂_take · unsupported: conjunctive simp theorem preprocessing<br>Mathlib.Data.List.Forall2:188 · forall₂_drop · unsupported: conjunctive simp theorem preprocessing |
| 62 | tactics | could not assign tactic goal | 10 | 10 | 0 | 0 | 2 | Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · error: 0: could not assign tactic goal<br>Mathlib.GroupTheory.MonoidLocalization.Divisibility:30 · map_dvd_map · error: 0: could not assign tactic goal |
| 63 | terms | Lean.Parser.Term.unreachable | 10 | 10 | 0 | 0 | 1 | Lean.ResolveName:220 · resolveNamespaceUsingScope? · unsupported: Lean.Parser.Term.unreachable |
| 64 | parser | ambiguous notation in a section | 9 | 9 | 0 | 0 | 5 | Lean.Attributes:263 · registerParametricAttributeExt · unsupported: ambiguous notation in a section<br>Mathlib.Combinatorics.Matroid.Closure:413 · Indep.insert_sdiff_indep_iff · unsupported: ambiguous notation in a section<br>Std.Data.HashSet.RawDecidableEquiv:22 · instDecidableEquiv · unsupported: ambiguous notation in a section |
| 65 | terms | dependent congruence cast | 9 | 9 | 0 | 0 | 2 | Mathlib.Logic.Equiv.Basic:141 · piCongrRight · unsupported: dependent congruence cast<br>Mathlib.Logic.Equiv.Basic:998 · semiconj₂_conj · unsupported: dependent congruence cast |
| 66 | olean | Mathlib.Tactic.setTactic | 9 | 9 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: Mathlib.Tactic.setTactic |
| 67 | terms | instance priority or scope | 8 | 8 | 0 | 0 | 7 | Init.Omega.LinearCombo:31 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instToStringInt · unsupported: instance priority or scope<br>Init.Data.Order.PackageFactories:41 · beqOfDecidableLE · unsupported: instance priority or scope<br>Init.Data.Order.PackageFactories:269 · instOrdOfDecidableLE · unsupported: instance priority or scope |
| 68 | commands | attribute to_fun | 8 | 8 | 0 | 0 | 4 | Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:863 · AnalyticAt.comp_of_eq · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun |
| 69 | terms | neither side of equality occurs in the type | 8 | 8 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:116 · left_unique_forall₂' · error: 4427: neither side of equality occurs in the type<br>Mathlib.Data.List.Forall2:124 · right_unique_forall₂' · error: 4861: neither side of equality occurs in the type |
| 70 | commands | local where declarations | 7 | 7 | 0 | 0 | 1 | Mathlib.Tactic.DefEqAbuse:75 · visitTraceNodesM · unsupported: local where declarations |
| 71 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 7 | 7 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq |
| 72 | terms | elimination alternative syntax | 7 | 7 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:278 · sublistForall₂_iff · unsupported: elimination alternative syntax |
| 73 | match | match_pattern result type | 6 | 6 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:75 · forall₂_cons_left_iff · unsupported: match_pattern result type<br>Mathlib.Data.List.Forall2:85 · forall₂_cons_right_iff · unsupported: match_pattern result type |
| 74 | inductive | missing structure field or default | 6 | 6 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:41 · piOptionEquivProd · unsupported: missing structure field or default |
| 75 | terms | reflexivity through implicit lambdas | 5 | 5 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:1062 · gather · unsupported: reflexivity through implicit lambdas<br>Init.Data.Nat.Div.Lemmas:235 · mod_eq_mod_iff · unsupported: reflexivity through implicit lambdas<br>Mathlib.RingTheory.Ideal.Lattice:104 · eq_bot_or_top · unsupported: reflexivity through implicit lambdas |
| 76 | olean | runtime: simproc: Nat.reducePow | 5 | 5 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:563 · range_pow_padicValNat_subset_divisors' · unsupported: simproc: Nat.reducePow<br>Init.Data.Nat.Power2.Basic:53 · isPowerOfTwo_mul_two_of_isPowerOfTwo · unsupported: simproc: Nat.reducePow |
| 77 | terms | invalid numeral | 5 | 5 | 0 | 0 | 2 | Mathlib.Basic.Nonempty:37 · exists_const_iff · unsupported: invalid numeral<br>Mathlib.RingTheory.Ideal.Lattice:41 · Ideal.instIsTwoSidedTop · unsupported: invalid numeral |
| 78 | tactics | simp unavailable definition body | 5 | 5 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:751 · Const.insertManyIfNewUnit_eq_insertListIfNewUnitₘ · unsupported: simp unavailable definition body |
| 79 | meta | heartbeat limit | 4 | 4 | 0 | 0 | 4 | Mathlib.FieldTheory.IntermediateField.Algebraic:24 · IntermediateField.coe_isIntegral_iff · unsupported: heartbeat limit<br>Mathlib.FieldTheory.IntermediateField.Algebraic:146 · isAlgebraic_iff · unsupported: heartbeat limit<br>Mathlib.FieldTheory.IntermediateField.Algebraic:149 · isIntegral_iff · unsupported: heartbeat limit |
| 80 | terms | lambda in generated instance name | 4 | 4 | 0 | 0 | 4 | Lean.Meta.Tactic.Grind.VarRename:37 · Lean.Meta.Grind.instCoeFunVarRenameForallVar · unsupported: lambda in generated instance name<br>Mathlib.Logic.Equiv.Basic:1000 · Equiv.instAssociativeCoeForallForallArrowCongr · unsupported: lambda in generated instance name<br>Mathlib.RingTheory.Ideal.Lattice:43 · Ideal.instIsTwoSidedIInf · unsupported: lambda in generated instance name |
| 81 | terms | Lean.Parser.Term.unop | 4 | 4 | 0 | 0 | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: Lean.Parser.Term.unop<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:247 · inv · unsupported: Lean.Parser.Term.unop<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:339 · self_pow_inv · unsupported: Lean.Parser.Term.unop |
| 82 | olean | Batteries.Tactic.Alias.aliasLR | 4 | 4 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · unsupported: Batteries.Tactic.Alias.aliasLR<br>Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · unsupported: Batteries.Tactic.Alias.aliasLR |
| 83 | olean | runtime: lean_string_intercalate | 4 | 4 | 0 | 0 | 2 | Lean.ResolveName:105 · Lean.ResolveName.backward.privateInPublic · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate<br>Lean.ResolveName:112 · Lean.ResolveName.backward.privateInPublic.warn · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate |
| 84 | olean | runtime: simproc: Nat.reduceEqDiff | 4 | 4 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:119 · eq_zero_of_not_dvd · unsupported: simproc: Nat.reduceEqDiff<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceEqDiff |
| 85 | inductive | nested inductive predicate recursive call | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:262 · rel_filterMap · unsupported: nested inductive predicate recursive call |
| 86 | terms | instance synthesis failed | 4 | 4 | 0 | 0 | 1 | Mathlib.Basic.Finite.Prod:183 · Finite.image2 · error: 6282: instance synthesis failed |
| 87 | terms | missing case requiring contradiction search | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:146 · forall₂_of_length_eq_of_get · unsupported: missing case requiring contradiction search |
| 88 | terms | overloaded candidate pending synthesis | 4 | 4 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:485 · padicValNat_primes · unsupported: overloaded candidate pending synthesis |
| 89 | commands | scoped or local attribute | 3 | 3 | 0 | 0 | 7 | Mathlib.Analysis.Analytic.Composition:854 · Function.comp_def._simp_3 · unsupported: scoped or local attribute<br>Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute<br>Init.Data.Order.PackageFactories:512 · (unnamed command) · unsupported: scoped or local attribute |
| 90 | commands | attribute mono | 3 | 3 | 0 | 0 | 3 | Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:543 · apply_mono · unsupported: attribute mono |
| 91 | olean | Batteries.Tactic.Alias.alias | 3 | 3 | 0 | 0 | 3 | Mathlib.Analysis.Analytic.Composition:869 · AnalyticAt.comp_of_eq' · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:75 · padicValNat.self · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:48 · padicValNat_def' · unsupported: Batteries.Tactic.Alias.alias |
| 92 | terms | Lean.Parser.Term.binop_lazy | 3 | 3 | 0 | 0 | 3 | Mathlib.Control.Basic:141 · succeeds · unsupported: Lean.Parser.Term.binop_lazy<br>Mathlib.Control.Basic:145 · tryM · unsupported: Lean.Parser.Term.binop_lazy<br>Mathlib.Control.Basic:149 · try? · unsupported: Lean.Parser.Term.binop_lazy |
| 93 | olean | Mathlib.Tactic.convert | 3 | 3 | 0 | 0 | 2 | Mathlib.Combinatorics.Matroid.Closure:536 · Indep.inter_isBasis_iInter · unsupported: Mathlib.Tactic.convert<br>Mathlib.Basic.Finite.Prod:62 · Equiv.finite_right · unsupported: Mathlib.Tactic.convert |
| 94 | tactics | Lean.Parser.Tactic.Conv.conv | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:168 · add_div · unsupported: Lean.Parser.Tactic.Conv.conv |
| 95 | terms | custom eliminator target order | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:256 · base_induction · unsupported: custom eliminator target order |
| 96 | terms | generalized field receiver type | 3 | 3 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal:40 · diagonal_comp_single · unsupported: generalized field receiver type |
| 97 | terms | monad lift or missing coercion | 3 | 3 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:140 · Forall₂.get · unsupported: monad lift or missing coercion |
| 98 | commands | unknown identifier | 2 | 2 | 0 | 0 | 2 | Lean.Attributes:494 · isAttribute · error: 23114: unknown identifier: attributeExtension.getState<br>Lean.Attributes:497 · getAttributeNames · error: 23239: unknown identifier: attributeExtension.getState |
| 99 | terms | intro rfl | 2 | 2 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:220 · mod_mod_eq_mod_mod_of_dvd · unsupported: intro rfl<br>Init.Data.Nat.Div.Lemmas:228 · mod_mod_eq_mod_mod_mod_of_dvd · unsupported: intro rfl |
| 100 | commands | local Lean.Parser.Command.universe | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:95 · toNatTrans_congr · unsupported: local Lean.Parser.Command.universe |
| 101 | inductive | nested anonymous constructor with one field | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:94 · OmegaCompletePartialOrder.Chain.instInhabited · unsupported: nested anonymous constructor with one field |
| 102 | match | unmatched named argument | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:117 · toSetoid_injective · unsupported: unmatched named argument |
| 103 | olean | Mathlib.Tactic.filterUpwards | 2 | 2 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:36 · Filter.Tendsto.atTop_mul_pos · unsupported: Mathlib.Tactic.filterUpwards |
| 104 | tactics | Lean.Parser.Tactic.lia | 2 | 2 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:527 · nat_log_eq_padicValNat_iff · unsupported: Lean.Parser.Tactic.lia |
| 105 | tactics | Lean.Parser.Tactic.rwa | 2 | 2 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:186 · one_le_padicValNat_of_dvd · unsupported: Lean.Parser.Tactic.rwa |
| 106 | tactics | Lean.Parser.Tactic.simpAll | 2 | 2 | 0 | 0 | 1 | Std.Do.SPred.SPred:41 · ext_nil · unsupported: Lean.Parser.Tactic.simpAll |
| 107 | tactics | Nat.casesAuxOn | 2 | 2 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:504 · padicValNat_le_nat_log · unsupported: Nat.casesAuxOn |
| 108 | tactics | simp function argument | 2 | 2 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: simp function argument |
| 109 | terms | Lean.Parser.Term.panic | 2 | 2 | 0 | 0 | 1 | Std.Time.Date.Unit.Weekday:132 · ofNat! · unsupported: Lean.Parser.Term.panic |
| 110 | terms | choice | 2 | 2 | 0 | 0 | 1 | Init.Data.Queue:35 · empty · unsupported: choice |
| 111 | terms | contradiction search for empty types and disequalities | 2 | 2 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:96 · div_pos · unsupported: contradiction search for empty types and disequalities |
| 112 | terms | syntax category noWs | 2 | 2 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:78 · ProbabilityTheory.«term__[\|_]» · unsupported: syntax category noWs |
| 113 | commands | attribute unification_hint._@.Init.Hints._hyg.2 | 1 | 1 | 0 | 0 | 1 | Init.Hints:14 · hint._@.Init.Hints.1215944719._hygCtx._hyg.3 · unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| 114 | match | nested conditional before matcher | 1 | 1 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:236 · uset · unsupported: nested conditional before matcher |
| 115 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 116 | olean | Mathlib.Tactic.tacticSimp_rw___ | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:722 · padicValInt.mul · unsupported: Mathlib.Tactic.tacticSimp_rw___ |
| 117 | parser | unknown syntax category | 1 | 1 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:113 · Mathlib.Tactic.CategoryTheory.ToApp.to_app · unsupported: unknown syntax category |
| 118 | tactics | Lean.Parser.Tactic.guardTarget | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:457 · dvd_of_one_le_padicValNat · unsupported: Lean.Parser.Tactic.guardTarget |
| 119 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 120 | tactics | simp of open metavariable | 1 | 1 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:117 · applyComposition_single · unsupported: simp of open metavariable |
| 121 | terms | Lean.modCast | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast |
| 122 | terms | ext generator | 1 | 1 | 0 | 0 | 1 | Std.Do.SPred.SPred:45 · Std.Do.SPred.ext_cons_iff · unsupported: ext generator |
| 123 | terms | generalizing elimination target | 1 | 1 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · unsupported: generalizing elimination target |
| 124 | terms | indexed rcases | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 125 | terms | obtain without a single inferred value | 1 | 1 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:97 · IsStrictOrderedRing.toContinuousInv₀ · unsupported: obtain without a single inferred value |
| 126 | terms | typed rcases pattern | 1 | 1 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:725 · Equiv.instNontrivialPerm · unsupported: typed rcases pattern |
| 127 | commands | meta section | 0 | 0 | 0 | 0 | 4 | Mathlib.Tactic.CategoryTheory.ToApp:32 · (unnamed command) · unsupported: meta section<br>Mathlib.Tactic.DefEqAbuse:53 · (unnamed command) · unsupported: meta section<br>Mathlib.Util.DelabNonCanonical:20 · (unnamed command) · unsupported: meta section |
| 128 | commands | unknown or ambiguous attribute target | 0 | 0 | 0 | 0 | 4 | Mathlib.CategoryTheory.ConcreteCategory.Bundled:45 · (unnamed command) · error: 1384: unknown or ambiguous attribute target<br>Mathlib.Combinatorics.Matroid.Closure:98 · (unnamed command) · error: 4726: unknown or ambiguous attribute target<br>Mathlib.Order.OmegaCompletePartialOrder:489 · (unnamed command) · error: 18223: unknown or ambiguous attribute target |
| 129 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 4 | Mathlib.GroupTheory.Congruence.Defs:73 · (unnamed command) · error: 2960: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target<br>Mathlib.GroupTheory.Congruence.Defs:76 · (unnamed command) · error: 3066: unknown or ambiguous documentation target |
| 130 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 131 | meta | unknown universe level | 0 | 0 | 0 | 0 | 1 | Init.Data.Queue:33 · (unnamed command) · error: 951: unknown universe level |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 24 | mkRecallSuggestion | unsupported: Lean.Parser.Term.do | 4 |
| Mathlib.Tactic.DefEqAbuse | 53 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Order.OmegaCompletePartialOrder | 79 | OmegaCompletePartialOrder.Chain.instFunLikeNat | error: 2432: too many alternative parameters | 2 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 45 | schroeder_bernstein_of_rel | unsupported: Mathlib.Tactic.setTactic | 9 |
| Lean.Compiler.LCNF.Renaming | 19 | Param.applyRenaming | unsupported: Lean.Parser.Term.do | 4 |
| Mathlib.SetTheory.Cardinal.Subfield | 33 | Operands | unsupported: stuck coercion: nonconstant | 20 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 75 | padicValNat.self | unsupported: Batteries.Tactic.Alias.alias | 1 |
| Std.Data.HashSet.RawDecidableEquiv | 22 | instDecidableEquiv | unsupported: ambiguous notation in a section | 2 |
| Init.Data.Queue | 33 | (unnamed command) | error: 951: unknown universe level | 0 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 37 | proj_diagonal | unsupported: stuck instance: Semiring | 4 |
| Mathlib.Geometry.Convex.Cone.Pointed | 30 | _private.Mathlib.Geometry.Convex.Cone.Pointed.0.«termR≥0» | unsupported: command at byte 858; furthest token at byte 864 | 142 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 35 | ContainsZero | unsupported: unassigned declaration metavariable | 13 |
| Mathlib.Dynamics.FixedPoints.Defs | 27 | fixedPoints | unsupported: set builder binder predicate | 9 |
| Mathlib.Tactic.CategoryTheory.ToApp | 32 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Analysis.Analytic.Composition | 107 | applyComposition_ones | error: 5386: unsolved metavariable | 6 |
| Mathlib.Util.DelabNonCanonical | 20 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Util.Tactic | 17 | (unnamed command) | unsupported: meta section | 0 |
| Lean.Meta.Tactic.Grind.Arith.Linear | 30 | _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 | unsupported: Lean.Parser.Command.initialize | 1 |
| Mathlib.Logic.Equiv.Basic | 41 | piOptionEquivProd | unsupported: missing structure field or default | 6 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: macro-scoped case tag | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 35 | Bundled | unsupported: autoParam structure field | 21 |
| Mathlib.GroupTheory.Congruence.Defs | 60 | AddCon | unsupported: unassigned declaration metavariable | 280 |
| Init.Data.Iterators.Consumers.Monadic.Access | 18 | IterM.IsPlausibleNthOutputStep | unsupported: auto-bound implicit local | 16 |
| Lean.Meta.Tactic.Grind.VarRename | 25 | collectMapVars | unsupported: stuck instance: BEq | 2 |
| Lean.ResolveName | 26 | throwReservedNameNotAvailable | unsupported: Lean.Parser.Term.do | 2 |
| Std.Time.Date.Unit.Weekday | 47 | Ordinal | unsupported: deriving clause | 45 |
| Mathlib.Probability.ConditionalProbability | 70 | cond | unsupported: attribute wikidata | 33 |
| Mathlib.Lean.Meta | 23 | «let» | unsupported: Lean.Parser.Term.do | 1 |
| Mathlib.Basic.Nonempty | 37 | exists_const_iff | unsupported: invalid numeral | 4 |
| Mathlib.FieldTheory.Fixed | 46 | FixedBy.subfield | unsupported: stuck instance: Monoid | 27 |
| Init.Data.Order.PackageFactories | 41 | beqOfDecidableLE | unsupported: instance priority or scope | 1 |
| Mathlib.Topology.Algebra.Order.Field | 36 | Filter.Tendsto.atTop_mul_pos | unsupported: Mathlib.Tactic.filterUpwards | 2 |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 42 | MeasurePreserving | unsupported: auto parameter without declaration context | 50 |
| Mathlib.Data.Rat.BigOperators | 24 | cast_list_sum | unsupported: attribute norm_cast | 1 |
| Mathlib.MeasureTheory.Measure.OpenPos | 38 | IsOpenPosMeasure | unsupported: unassigned declaration metavariable | 14 |
| Mathlib.Algebra.Group.WithOne.Map | 53 | map₂_bot_right | error: 0: type mismatch | 2 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 72 | esymm_zero | unsupported: postponed elaboration | 2 |
| Std.WP.Assertion | 30 | (unnamed command) | unsupported: scoped or local attribute | 0 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 31 | tangentConeAt_mono | unsupported: Mathlib.Tactic.GCongr.gcongr | 3 |
| Init.Grind.Homo.Int8 | — | — | complete match | — |
| Std.Data.DHashMap.Internal.Model | 47 | bucket | unsupported: stuck instance: LT | 116 |
| Mathlib.Control.Basic | 28 | (unnamed command) | unsupported: attribute functor_norm | 0 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 34 | padicValNat_eq_emultiplicity_of_ne_one | error: 1026: rewrite pattern not found | 4 |
| Std.Data.TreeSet.Raw | — | — | no failing command observed | — |
| Init.Data.Nat.Div.Lemmas | 26 | mod_add_mod_lt | unsupported: Lean.Parser.Tactic.omega | 7 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 29 | go_Inv_of_Inv | unsupported: command at byte 648; furthest token at byte 3547 | 5 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 31 | topologicalSpaceInduced | unsupported: stuck instance: LE | 8 |
| Init.Data.Range.Polymorphic.Stream | — | — | complete match | — |
| Lean.Meta.Tactic.Grind.Order | 16 | _private.Lean.Meta.Tactic.Grind.Order.0.Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.3007973156._hygCtx._hyg.2 | unsupported: Lean.Parser.Command.initialize | 1 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 25 | (unnamed command) | error: 506: unknown identifier: α | 0 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 21 | map_isUnit_iff | error: 0: could not assign tactic goal | 5 |
| Init.Hints | 14 | hint._@.Init.Hints.1215944719._hygCtx._hyg.3 | unsupported: attribute unification_hint._@.Init.Hints._hyg.2 | 1 |
| Init.Data.String.Hashable | 16 | Hashable | unsupported: deriving Hashable | 3 |
| Init.Grind.Homo.UInt8 | — | — | complete match | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 26 | (unnamed command) | error: 501: unknown identifier: α | 0 |
| Init.Data.Nat.Control | 19 | forM | unsupported: Lean.Parser.Term.do | 9 |
| Lean.Data.Lsp.LanguageFeatures | 23 | CompletionOptions | unsupported: deriving Lean.FromJson | 25 |
| Lean.Attributes | 20 | AttrM | unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed | 186 |
| Mathlib.RingTheory.Ideal.Lattice | 38 | Ideal.instIsTwoSidedBot | unsupported: rewrite relation | 1 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 29 | (unnamed command) | error: 653: unknown identifier: α | 0 |
| Init.Omega.LinearCombo | 28 | _private.Init.Omega.LinearCombo.0.Lean.Omega.instAppendString | unsupported: instance priority or scope | 1 |
| Mathlib.LinearAlgebra.Orientation | 49 | Orientation | unsupported: stuck instance: CommSemiring | 0 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 24 | IntermediateField.coe_isIntegral_iff | unsupported: heartbeat limit | 1 |
| Mathlib.Control.Traversable.Basic | 73 | ApplicativeTransformation | unsupported: unassigned declaration metavariable | 50 |
| Std.Sat.AIG.CachedGates | 50 | mkXorCached | unsupported: stuck instance: Hashable | 3 |
| Mathlib.Combinatorics.Matroid.Closure | 92 | IsFlat | unsupported: unassigned declaration metavariable | 9 |
| Std.Time.Time.HourMarker | 36 | Std.Time.instOrdHourMarker | unsupported: structure field equations, where or private declaration | 2 |
| Init.Data.Array.MinMax | 23 | min | unsupported: Lean.Parser.Term.haveI | 12 |
| Std.Do.SPred.SPred | 41 | ext_nil | unsupported: Lean.Parser.Tactic.simpAll | 2 |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: Lean.Parser.Tactic.replace | 2 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 50 | continuous_mul' | unsupported: Lean.Parser.Term.haveI | 2 |
| Mathlib.Basic.Finite.Prod | 42 | Prod.finite_iff | unsupported: structure field equations, where or private declaration | 2 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 49 | PositiveLinearMap.ofClass | unsupported: inherited field type mismatch | 3 |
| Mathlib.Probability.UniformOn | 52 | uniformOn | unsupported: deriving clause | 36 |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | 20 | Prop.instDistribLattice | unsupported: blocked inherited field assignment | 4 |
| Mathlib.Data.List.Forall2 | 33 | List.forall₂_iff | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 |
| Lean.Data.Iterators.Producers | — | — | no failing command observed | — |
| Mathlib.Logic.Function.CompTypeclasses | 64 | comp_apply | error: 1912: unknown identifier: h.comp_eq | 1 |
| Mathlib.Lean.Expr.ExtraRecognizers | 19 | coeTypeSet? | unsupported: Lean.Parser.Term.do | 5 |

## Wrong types (highest priority)

| Module | Declaration |
| --- | --- |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.inj |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.injEq |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.inj |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.injEq |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.inj |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.injEq |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.noConfusion |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.sizeOf_spec |
| Init.Data.Queue | Std.Queue.dequeue? |
| Init.Data.Queue | Std.Queue.enqueue |
| Init.Data.Queue | Std.Queue.enqueueAll |
| Init.Data.Queue | Std.Queue.isEmpty |
| Init.Data.Queue | Std.Queue.toArray |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeCongr |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.extendDomain |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.extendDomain_symm |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.subtypeCongr |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.subtypeCongr.symm |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.add |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.brecOn |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.casesOn |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.of |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.rec |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.recOn |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.refl |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.symm |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.trans |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.brecOn |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.casesOn |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.mul |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.of |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.rec |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.recOn |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.refl |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.symm |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.trans |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.add |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.casesOn |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.of |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.rec |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.refl |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.symm |
| Mathlib.GroupTheory.Congruence.Defs | AddConGen.Rel.below.trans |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.casesOn |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.mul |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.of |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.rec |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.refl |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.symm |
| Mathlib.GroupTheory.Congruence.Defs | ConGen.Rel.below.trans |
| Std.Time.Date.Unit.Weekday | Std.Time.Weekday.noConfusion |
| Std.Time.Date.Unit.Weekday | Std.Time.Weekday.noConfusionType |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_pprod.match_1_1 |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_prod.match_1_1 |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_psum.match_1_3 |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_sum.match_1_3 |
| Mathlib.FieldTheory.Fixed | AlgEquiv.fintype |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.casesOn |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.rec |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.recOn |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk._flat_ctor |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk.noConfusion |
| Init.Data.Order.PackageFactories | Std.LinearPreorderPackage.mk._flat_ctor |
| Init.Data.Order.PackageFactories | Std.PartialOrderPackage.mk._flat_ctor |
| Init.Data.Order.PackageFactories | Std.PreorderPackage.mk._flat_ctor |
| Init.Data.Order.PackageFactories | Std.PreorderPackage.mk.noConfusion |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.buckets_size_withComputedSize |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.buckets_withComputedSize |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.size_withComputedSize |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.withComputedSize |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentHighlightKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentHighlightKind.noConfusionType |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.FoldingRangeKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.FoldingRangeKind.noConfusionType |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintKind.noConfusionType |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SignatureHelpTriggerKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SignatureHelpTriggerKind.noConfusionType |
| Lean.Attributes | Lean.mkAttributeImplOfConstant |
| Lean.Attributes | Lean.AttributeApplicationTime.noConfusion |
| Lean.Attributes | Lean.AttributeApplicationTime.noConfusionType |
| Lean.Attributes | Lean.AttributeKind.noConfusion |
| Lean.Attributes | Lean.AttributeKind.noConfusionType |
| Std.Time.Time.HourMarker | Std.Time.HourMarker.noConfusion |
| Std.Time.Time.HourMarker | Std.Time.HourMarker.noConfusionType |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | PositiveLinearMap.mk._flat_ctor |
| Mathlib.Data.List.Forall2 | _private.Mathlib.Data.List.Forall2.0.List.rel_map.match_1_7 |

## Crashes, timeouts and measurement failures

0 crashes; 0 timeouts (120 s per file, including the reference check); 0 protocol errors; 1 oracle/harness errors. Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison contribute no matches; their built private-module constant counts stay in the denominator.

| Module | Outcome | Diagnostic / stage |
| --- | --- | --- |
| Mathlib.LinearAlgebra.Orientation | harness error | Lean oracle failed: /Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib/Mathlib/LinearAlgebra/Orientation.lean:349:63: error: unsolved goals case inl.inr R : Type u_1 inst✝⁶ : Field R inst✝⁵ : LinearOrder R inst✝⁴ : IsStrictOrderedRing R M : Type u_2 i |

## Complete files

Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Init.Grind.Homo.UInt8

## Reached declaration symptoms (separate from root impact)

Every named declaration failure is assigned once. Wrong kernel types are listed first regardless of frequency, then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | different kernel type (investigate first divergence) | 92 | Mathlib.Tactic.DefEqAbuse: different type |
| meta | postponed elaboration | 309 | Mathlib.Order.OmegaCompletePartialOrder: postponed elaboration |
| terms | unavailable field | 185 | Mathlib.Tactic.DefEqAbuse: unavailable field: Lean.MessageData.visitTraceNodesM |
| terms | unknown identifier | 146 | Mathlib.Tactic.DefEqAbuse: unknown identifier: findLeafFailures |
| instances | stuck instance | 83 | Mathlib.Order.OmegaCompletePartialOrder: stuck instance: Preorder |
| terms | auto-bound implicit local | 50 | Mathlib.CategoryTheory.ConcreteCategory.Bundled: auto-bound implicit local |
| inductive | deriving Lean.FromJson | 48 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.FromJson |
| instances | stuck coercion | 46 | Mathlib.SetTheory.Cardinal.Subfield: stuck coercion: nonconstant |
| olean | runtime: lean_string_contains | 46 | Mathlib.SetTheory.Cardinal.Subfield: runtime macro _aux_Init_NotationExtra___macroRules_termΣ_,__1: lean_string_contains |
| terms | Lean.Parser.Term.do | 38 | Lean.Elab.Recall: Lean.Parser.Term.do |
| olean | runtime: registered term elaborator | 33 | Mathlib.NumberTheory.Padics.PadicVal.Basic: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| terms | stuck term elaboration | 29 | Mathlib.Order.OmegaCompletePartialOrder: stuck term Lean.Parser.Term.fun at 3111: nonconstant |
| commands | attribute simps! | 21 | Mathlib.Order.OmegaCompletePartialOrder: attribute simps! |
| terms | field receiver has no type namespace | 21 | Mathlib.MeasureTheory.Measure.OpenPos: field receiver has no type namespace |
| parser | unresolved macro-scoped identifier | 17 | Mathlib.Order.OmegaCompletePartialOrder: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2 |
| meta | unassigned declaration metavariable | 13 | Mathlib.CategoryTheory.ObjectProperty.ContainsZero: unassigned declaration metavariable |
| olean | runtime: invalid module path component | 13 | Mathlib.NumberTheory.Padics.PadicVal.Basic: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component |
| meta | alternate body: dependency outside reference set (oracle guard) | 12 | Std.Time.Date.Unit.Weekday: unavailable local dependency or sorry: _private.Std.Time.Date.Unit.Weekday.0.Std.Time.Weekday.toNat.match_1 |
| commands | expected unhygienic identifier | 11 | Mathlib.NumberTheory.Padics.PadicVal.Basic: expected unhygienic identifier |
| tactics | rewrite pattern not found | 11 | Mathlib.NumberTheory.Padics.PadicVal.Basic: rewrite pattern not found |
| commands | attribute functor_norm | 8 | Mathlib.Control.Basic: attribute functor_norm |
| olean | runtime: Lean.Parser.Tactic.omega | 8 | Std.Data.DHashMap.Internal.Model: Lean.Parser.Tactic.omega |
| terms | Lean.Parser.Term.unop | 8 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Term.unop |
| commands | attribute norm_cast | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| tactics | unsolved goals | 7 | Mathlib.Logic.Equiv.Basic: unsolved goals |
| commands | declaration metadata differs | 6 | Mathlib.Logic.Equiv.Basic: declaration metadata differs |
| commands | set_option backward.isDefEq.respectTransparency.types | 6 | Mathlib.FieldTheory.Fixed: set_option backward.isDefEq.respectTransparency.types |
| commands | unknown identifier | 6 | Lean.Attributes: unknown identifier: attributeExtension.getState |
| inductive | deriving Hashable | 6 | Lean.Data.Lsp.LanguageFeatures: deriving Hashable |
| match | type mismatch | 6 | Mathlib.Logic.Equiv.Basic: type mismatch |
| meta | unsolved metavariable | 6 | Mathlib.Tactic.DefEqAbuse: unsolved metavariable |
| commands | attribute to_fun | 5 | Mathlib.Analysis.Analytic.Composition: attribute to_fun |
| inductive | deriving Lean.ToJson | 5 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.ToJson |
| match | equation generation requires the owner's exposure in module mode | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: equation generation requires the owner's exposure in module mode |
| commands | set_option backward.isDefEq.respectTransparency | 4 | Mathlib.Analysis.Analytic.Composition: set_option backward.isDefEq.respectTransparency |
| inductive | autoParam structure field | 4 | Mathlib.CategoryTheory.ConcreteCategory.Bundled: autoParam structure field |
| inductive | parent subobject or unrecognized inherited field | 4 | Mathlib.Order.OmegaCompletePartialOrder: parent subobject or unrecognized inherited field |
| meta | heartbeat limit | 4 | Mathlib.FieldTheory.IntermediateField.Algebraic: heartbeat limit |
| olean | Mathlib.Tactic.convert | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| olean | Mathlib.Tactic.splitIfs | 4 | Mathlib.Logic.Equiv.Basic: Mathlib.Tactic.splitIfs |
| parser | macro-scoped case tag | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: macro-scoped case tag |
| tactics | simp made no progress | 4 | Mathlib.Analysis.Calculus.TangentCone.Basic: simp made no progress |
| tactics | too many alternative parameters | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: too many alternative parameters |
| terms | Lean.Parser.Term.haveI | 4 | Init.Data.Array.MinMax: Lean.Parser.Term.haveI |
| terms | instance priority or scope | 4 | Init.Data.Order.PackageFactories: instance priority or scope |
| commands | attribute export | 3 | Lean.ResolveName: attribute export |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| meta | Lean kernel rejected candidate value | 3 | Init.Data.Order.PackageFactories: Lean kernel rejected candidate value |
| tactics | Lean.Parser.Tactic.replace | 3 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.replace |
| tactics | could not assign tactic goal | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: could not assign tactic goal |
| terms | Lean.Parser.Term.binop_lazy | 3 | Mathlib.Control.Basic: Lean.Parser.Term.binop_lazy |
| terms | dependent congruence cast | 3 | Mathlib.Logic.Equiv.Basic: dependent congruence cast |
| terms | reflexivity through implicit lambdas | 3 | Mathlib.Analysis.Analytic.Composition: reflexivity through implicit lambdas |
| commands | attribute cbv_eval | 2 | Init.Data.Array.MinMax: attribute cbv_eval |
| commands | local where declarations | 2 | Mathlib.Tactic.DefEqAbuse: local where declarations |
| inductive | deriving clause | 2 | Std.Time.Date.Unit.Weekday: deriving clause |
| match | match_pattern result type | 2 | Mathlib.Data.List.Forall2: match_pattern result type |
| match | nested conditional before matcher | 2 | Std.Data.DHashMap.Internal.Model: nested conditional before matcher |
| match | unmatched named argument | 2 | Mathlib.GroupTheory.Congruence.Defs: unmatched named argument |
| meta | unsolved universe constraints | 2 | Std.Data.DHashMap.Internal.Model: unsolved universe constraints |
| olean | Mathlib.Tactic.GCongr.gcongr | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GCongr.gcongr |
| olean | Mathlib.Tactic.setTactic | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: Mathlib.Tactic.setTactic |
| olean | runtime: Lean.Parser.Tactic.grind | 2 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| olean | runtime: simproc: ExistsAndEq.existsAndEq | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: ExistsAndEq.existsAndEq |
| olean | runtime: simproc: Nat.reduceEqDiff | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reduceEqDiff |
| olean | runtime: simproc: Nat.reducePow | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reducePow |
| parser | ambiguous notation in a section | 2 | Std.Data.HashSet.RawDecidableEquiv: ambiguous notation in a section |
| parser | overloaded name or field notation | 2 | Mathlib.Logic.Equiv.Basic: overloaded name or field notation |
| tactics | Lean.Parser.Tactic.Conv.conv | 2 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.Conv.conv |
| tactics | Lean.Parser.Tactic.guardTarget | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.guardTarget |
| tactics | Lean.Parser.Tactic.simpAll | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Lean.Parser.Tactic.simpAll |
| tactics | conjunctive simp theorem preprocessing | 2 | Mathlib.Data.List.Forall2: conjunctive simp theorem preprocessing |
| tactics | rewrite relation | 2 | Std.Data.DHashMap.Internal.Model: rewrite relation |
| terms | generalizing elimination target | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: generalizing elimination target |
| terms | intro rfl | 2 | Init.Data.Nat.Div.Lemmas: intro rfl |
| terms | neither side of equality occurs in the type | 2 | Mathlib.Data.List.Forall2: neither side of equality occurs in the type |
| terms | set builder binder predicate | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: set builder binder predicate |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute fun_prop | 1 | Mathlib.Order.OmegaCompletePartialOrder: attribute fun_prop |
| commands | attribute wikidata | 1 | Mathlib.Probability.ConditionalProbability: attribute wikidata |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| commands | set_option backward.defeqAttrib.useBackward | 1 | Mathlib.Analysis.Analytic.Composition: set_option backward.defeqAttrib.useBackward |
| inductive | blocked inherited field assignment | 1 | Mathlib.Order.PropInstances: blocked inherited field assignment |
| inductive | inductive elimination target expected | 1 | Mathlib.Logic.Equiv.Basic: inductive elimination target expected |
| inductive | inherited field type mismatch | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: inherited field type mismatch |
| inductive | missing member of inductive block | 1 | Lean.Attributes: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| inductive | missing structure field or default | 1 | Mathlib.Logic.Equiv.Basic: missing structure field or default |
| inductive | nested inductive predicate recursive call | 1 | Mathlib.Data.List.Forall2: nested inductive predicate recursive call |
| inductive | structure field equations, where or private declaration | 1 | Mathlib.Order.OmegaCompletePartialOrder: structure field equations, where or private declaration |
| match | local recursion with explicit binders or value | 1 | Lean.ResolveName: local recursion with explicit binders or value |
| meta | context change with unassigned metavariables | 1 | Init.Omega.LinearCombo: context change with unassigned metavariables |
| meta | universe metavariable generalization | 1 | Lean.Data.Lsp.LanguageFeatures: universe metavariable generalization |
| olean | Mathlib.Tactic.Contrapose.contrapose | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.Contrapose.contrapose |
| olean | Mathlib.Tactic.filterUpwards | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.filterUpwards |
| olean | Mathlib.Tactic.lift | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.lift |
| olean | Mathlib.Tactic.tacticSimp_rw___ | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.tacticSimp_rw___ |
| olean | runtime: lean_string_isempty | 1 | Lean.Attributes: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| tactics | Lean.Parser.Tactic.congr | 1 | Mathlib.Topology.Algebra.Group.GroupTopology: Lean.Parser.Tactic.congr |
| tactics | Lean.Parser.Tactic.rwa | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.rwa |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | simp expression | 1 | Mathlib.Logic.Equiv.Basic: simp expression |
| tactics | simp function argument | 1 | Mathlib.Analysis.Analytic.Composition: simp function argument |
| tactics | simp of open metavariable | 1 | Mathlib.Analysis.Analytic.Composition: simp of open metavariable |
| tactics | simp unavailable definition body | 1 | Std.Data.DHashMap.Internal.Model: simp unavailable definition body |
| terms | Lean.Parser.Term.panic | 1 | Std.Time.Date.Unit.Weekday: Lean.Parser.Term.panic |
| terms | Lean.Parser.Term.quotedName | 1 | Lean.Attributes: Lean.Parser.Term.quotedName |
| terms | Lean.Parser.Term.unreachable | 1 | Lean.ResolveName: Lean.Parser.Term.unreachable |
| terms | Lean.modCast | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| terms | auto parameter without declaration context | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving: auto parameter without declaration context |
| terms | choice | 1 | Init.Data.Queue: choice |
| terms | contradiction search for empty types and disequalities | 1 | Init.Data.Nat.Div.Lemmas: contradiction search for empty types and disequalities |
| terms | custom eliminator target order | 1 | Init.Data.Nat.Div.Lemmas: custom eliminator target order |
| terms | dotted identifier via alias | 1 | Mathlib.Topology.Algebra.Order.Field: dotted identifier via alias |
| terms | elimination alternative syntax | 1 | Mathlib.Data.List.Forall2: elimination alternative syntax |
| terms | ext generator | 1 | Std.Do.SPred.SPred: ext generator |
| terms | generalized field receiver type | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal: generalized field receiver type |
| terms | indexed rcases | 1 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | instance synthesis failed | 1 | Mathlib.Basic.Finite.Prod: instance synthesis failed |
| terms | invalid numeral | 1 | Mathlib.Basic.Nonempty: invalid numeral |
| terms | missing case requiring contradiction search | 1 | Mathlib.Data.List.Forall2: missing case requiring contradiction search |
| terms | monad lift or missing coercion | 1 | Mathlib.Data.List.Forall2: monad lift or missing coercion |
| terms | non-Nat literal pattern | 1 | Std.Time.Date.Unit.Weekday: non-Nat literal pattern |
| terms | obtain without a single inferred value | 1 | Mathlib.Topology.Algebra.Order.Field: obtain without a single inferred value |
| terms | overloaded candidate pending synthesis | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: overloaded candidate pending synthesis |
| terms | rcases forward dependencies | 1 | Mathlib.Logic.Equiv.Basic: rcases forward dependencies |
| terms | sparse catch-all with dependent columns | 1 | Mathlib.Data.List.Forall2: sparse catch-all with dependent columns |

4,684 reference declarations were not reached; 72 were unverified because a comparison did not finish. 31 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 0 / 11 | no | ok | unsupported: command at byte 892; furthest token at byte 1024 |
| Mathlib.Tactic.DefEqAbuse | 22 / 72 | no | ok | unsupported: meta section |
| Mathlib.Order.OmegaCompletePartialOrder | 9 / 263 | no | ok | error: 2432: too many alternative parameters |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 0 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 1 / 12 | no | ok | unsupported: command at byte 904; furthest token at byte 2518 |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: postponed elaboration |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 6 / 114 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.HashSet.RawDecidableEquiv | 0 / 2 | no | ok | — |
| Init.Data.Queue | 21 / 30 | no | ok | error: 951: unknown universe level |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 0 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 0 / 142 | no | ok | unsupported: command at byte 858; furthest token at byte 864 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 0 / 22 | no | ok | unsupported: unavailable field: Function.ContainsZero |
| Mathlib.Dynamics.FixedPoints.Defs | 0 / 9 | no | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 0 / 22 | no | ok | unsupported: meta section |
| Mathlib.Analysis.Analytic.Composition | 0 / 150 | no | ok | unsupported: unavailable field: Exists.comp |
| Mathlib.Util.DelabNonCanonical | 0 / 9 | no | ok | unsupported: meta section |
| Mathlib.Util.Tactic | 1 / 5 | no | ok | unsupported: meta section |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0 / 15 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Mathlib.Logic.Equiv.Basic | 10 / 357 | no | ok | unsupported: postponed elaboration |
| Init.Data.Nat.Power2.Basic | 4 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 0 / 22 | no | ok | error: 1384: unknown or ambiguous attribute target |
| Mathlib.GroupTheory.Congruence.Defs | 0 / 434 | no | ok | error: 2960: unknown or ambiguous documentation target |
| Init.Data.Iterators.Consumers.Monadic.Access | 0 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 22 / 26 | no | ok | unsupported: lambda in generated instance name |
| Lean.ResolveName | 22 / 122 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Time.Date.Unit.Weekday | 43 / 96 | no | ok | unsupported: stuck instance: LE |
| Mathlib.Probability.ConditionalProbability | 0 / 52 | no | ok | unsupported: syntax category noWs |
| Mathlib.Lean.Meta | 0 / 15 | no | ok | unsupported: unconsumed syntax at byte 1436 |
| Mathlib.Basic.Nonempty | 47 / 69 | no | ok | — |
| Mathlib.FieldTheory.Fixed | 0 / 80 | no | ok | unsupported: stuck instance: DivisionRing |
| Init.Data.Order.PackageFactories | 51 / 280 | no | ok | unexpected declaration |
| Mathlib.Topology.Algebra.Order.Field | 0 / 50 | no | ok | unsupported: postponed elaboration |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 0 / 50 | no | ok | unsupported: postponed elaboration |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 0 / 53 | no | ok | error: 1197: unknown identifier: IsOpenPosMeasure |
| Mathlib.Algebra.Group.WithOne.Map | 8 / 26 | no | ok | error: 0: type mismatch |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 1 / 98 | no | ok | unsupported: postponed elaboration |
| Std.WP.Assertion | 0 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 2 / 56 | no | ok | unsupported: Batteries.Tactic.Alias.aliasLR |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 7 / 251 | no | ok | — |
| Mathlib.Control.Basic | 22 / 62 | no | ok | unsupported: attribute functor_norm |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 0 / 10 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 8 / 68 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0 / 5 | no | ok | unsupported: command at byte 648; furthest token at byte 3547 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 0 / 14 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Range.Polymorphic.Stream | 9 / 9 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Order | 0 / 10 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 0 / 8 | no | ok | error: 506: unknown identifier: α |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 0 / 10 | no | ok | — |
| Init.Hints | 0 / 1 | no | ok | unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| Init.Data.String.Hashable | 0 / 9 | no | ok | unsupported: deriving Hashable |
| Init.Grind.Homo.UInt8 | 3 / 3 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 0 / 34 | no | ok | error: 501: unknown identifier: α |
| Init.Data.Nat.Control | 0 / 41 | no | ok | — |
| Lean.Data.Lsp.LanguageFeatures | 117 / 1898 | no | ok | unsupported: field receiver has no type namespace |
| Lean.Attributes | 61 / 293 | no | ok | unsupported: Lean.Parser.Term.do |
| Mathlib.RingTheory.Ideal.Lattice | 9 / 19 | no | ok | unsupported: rewrite relation |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 0 / 16 | no | ok | error: 653: unknown identifier: α |
| Init.Omega.LinearCombo | 1 / 81 | no | ok | unsupported: instance priority or scope |
| Mathlib.LinearAlgebra.Orientation | 0 / 72 | no | harness error | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 0 / 35 | no | ok | unsupported: stuck instance: DivisionRing |
| Mathlib.Control.Traversable.Basic | 20 / 74 | no | ok | unsupported: stuck term Lean.Parser.Term.paren at 3671: nonconstant |
| Std.Sat.AIG.CachedGates | 4 / 10 | no | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 0 / 293 | no | ok | error: 4726: unknown or ambiguous attribute target |
| Std.Time.Time.HourMarker | 22 / 43 | no | ok | unsupported: structure field equations, where or private declaration |
| Init.Data.Array.MinMax | 0 / 89 | no | ok | — |
| Std.Do.SPred.SPred | 57 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | error: 8762: unknown identifier: measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 34 / 140 | no | ok | error: 2973: unknown identifier: toTopologicalSpace_injective |
| Mathlib.Basic.Finite.Prod | 6 / 42 | no | ok | unsupported: structure field equations, where or private declaration |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 15 / 77 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Mathlib.Probability.UniformOn | 0 / 36 | no | ok | unsupported: stuck term term_=_ at 2475: nonconstant |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 9 / 36 | no | ok | — |
| Mathlib.Data.List.Forall2 | 23 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 16 / 20 | no | ok | error: 1912: unknown identifier: h.comp_eq |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | — |

## Reproduce

Frontend base: `430cb8cc080ac3209a963a9857ee51a9bb4d6cf3`. Lean: Lean (version 4.35.0, arm64-apple-darwin24.6.0, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `aaa1b55918adacbf758c20305a8301b8351cb84f815f7a0bfa7fadcb7fa22fc5`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 430cb8cc080ac3209a963a9857ee51a9bb4d6cf3 --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
