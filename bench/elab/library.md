# Strict library survey

**793 / 6,979 declarations matched (11.4%); 3 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

| Group | Files | Lean constants | Matched | Share | Complete files | Structural type differences | Alarms (a) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 98 | 14.8% | 3 | 15 | 6 |
| Std | 12 | 593 | 135 | 22.8% | 0 | 8 | 0 |
| Lean | 10 | 2387 | 244 | 10.2% | 0 | 71 | 0 |
| Mathlib | 45 | 3336 | 316 | 9.5% | 0 | 20 | 1 |
| Init + Std | 25 | 1256 | 233 | 18.6% | 3 | 23 | 6 |
| All | 80 | 6979 | 793 | 11.4% | 3 | 114 | 7 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Structural verdict totals (before kernel type audit): same term: 400; same term, other binder names: 391; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 2; same type and the kernel accepts the value: 35; different type: 114; unsupported: 1,095; error: 233; not reached: 4,487.

Previous frozen run (430cb8c): 714 matches, 92 structural type differences and 4,684 not reached. Change on 73a531f: +79 matches, -85 structural type differences, -197 not reached.

## Kernel audit of different types

The original `different type` verdict is a **structural** difference in the type or universe signature. It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. Category (b) establishes type equality only; it does not validate the body or grant a match. A resource or lookup exception is not a negative equality decision.

| Category | Declarations |
| --- | --- |
| a: kernel type alarm | 7 |
| b: definitionally equal type | 48 |
| c: depends on failed declaration | 59 |
| unchecked type comparison | 0 |

Alarm outcomes: ill-typed: 4; unequal: 3. An ill-typed expression was rejected before conversion; it is not an isDefEq false.

**a: kernel type alarm**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.casesOn | ill-typed | (kernel) function expected |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.rec | ill-typed | (kernel) function expected |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.recOn | ill-typed | (kernel) function expected |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk._flat_ctor | unequal | — |
| Init.Data.Order.PackageFactories | Std.LinearOrderPackage.mk.noConfusion | ill-typed | (kernel) function expected |
| Mathlib.Data.List.Forall2 | _private.Mathlib.Data.List.Forall2.0.List.rel_map.match_1_7 | unequal | — |

**c: depends on failed declaration**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult | unequal | Lean.Lsp.DocumentSymbol (same command: Lean.Lsp.DocumentSymbolResult.mk) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel | unequal | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel.parts) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult._sizeOf_inst | ill-typed | Lean.Lsp.DocumentSymbol (same command: Lean.Lsp.DocumentSymbolResult) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.casesOn | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.mk | unequal | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.noConfusion | ill-typed | Lean.Lsp.DocumentSymbol (same command: Lean.Lsp.DocumentSymbolResult) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.rec | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.recOn | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.syms | unequal | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel._sizeOf_inst | ill-typed | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.casesOn | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.ctorElimType | unequal | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.noConfusion | ill-typed | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.parts | unequal | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.rec | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.recOn | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.mk._flat_ctor | unequal | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.mk.inj | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.mk.injEq | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.mk.noConfusion | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentSymbolResult.mk.sizeOf_spec | ill-typed | Lean.Lsp.DocumentSymbol (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.name.inj | ill-typed | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.name.injEq | ill-typed | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.name.noConfusion | ill-typed | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.name.sizeOf_spec | ill-typed | Lean.Lsp.InlayHintLabelPart (same command: Lean.Lsp.InlayHintLabel) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.parts.elim | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.parts.inj | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.parts.injEq | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.parts.noConfusion | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintLabel.parts.sizeOf_spec | ill-typed | Lean.Lsp.InlayHintLabelPart (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState | unequal | Lean.AttributeImpl (same command: Lean.AttributeExtensionState.mk) |
| Lean.Attributes | Lean.EnumAttributes | unequal | Lean.AttributeImpl (same command: Lean.EnumAttributes.mk) |
| Lean.Attributes | Lean.instInhabitedAttributeExtensionState | ill-typed | Lean.AttributeImpl (same command: Lean.AttributeExtensionState) |
| Lean.Attributes | Lean.instInhabitedEnumAttributes | ill-typed | Lean.AttributeImpl (same command: Lean.EnumAttributes) |
| Lean.Attributes | Lean.mkAttributeImplOfConstant | different signature | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState._sizeOf_inst | ill-typed | Lean.AttributeImpl (same command: Lean.AttributeExtensionState) |
| Lean.Attributes | Lean.AttributeExtensionState.casesOn | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.map | unequal | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.mk | unequal | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.noConfusion | ill-typed | Lean.AttributeImpl (same command: Lean.AttributeExtensionState) |
| Lean.Attributes | Lean.AttributeExtensionState.rec | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.recOn | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes._sizeOf_inst | ill-typed | Lean.AttributeImpl (same command: Lean.EnumAttributes) |
| Lean.Attributes | Lean.EnumAttributes.attrs | unequal | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.casesOn | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.mk | unequal | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.noConfusion | ill-typed | Lean.AttributeImpl (same command: Lean.EnumAttributes) |
| Lean.Attributes | Lean.EnumAttributes.rec | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.recOn | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.mk._flat_ctor | unequal | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.mk.inj | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.mk.injEq | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.mk.noConfusion | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.AttributeExtensionState.mk.sizeOf_spec | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.mk._flat_ctor | unequal | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.mk.inj | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.mk.injEq | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.mk.noConfusion | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |
| Lean.Attributes | Lean.EnumAttributes.mk.sizeOf_spec | ill-typed | Lean.AttributeImpl (missing reference constant replaced by implicit binder) |

**b: definitionally equal type**

| Module | Declaration | Kernel outcome | Evidence |
| --- | --- | --- | --- |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.ascend.injEq | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.inj | equal | — |
| Mathlib.Tactic.DefEqAbuse | _private.Mathlib.Tactic.DefEqAbuse.0.Lean.MessageData.VisitStep.descend.injEq | equal | — |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.inj | equal | — |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.injEq | equal | — |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.noConfusion | equal | — |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.sizeOf_spec | equal | — |
| Init.Data.Queue | Std.Queue.dequeue? | equal | — |
| Init.Data.Queue | Std.Queue.enqueue | equal | — |
| Init.Data.Queue | Std.Queue.enqueueAll | equal | — |
| Init.Data.Queue | Std.Queue.isEmpty | equal | — |
| Init.Data.Queue | Std.Queue.toArray | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.subtypeCongr | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.extendDomain | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.extendDomain_symm | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.subtypeCongr | equal | — |
| Mathlib.Logic.Equiv.Basic | Equiv.Perm.subtypeCongr.symm | equal | — |
| Std.Time.Date.Unit.Weekday | Std.Time.Weekday.noConfusion | equal | — |
| Std.Time.Date.Unit.Weekday | Std.Time.Weekday.noConfusionType | equal | — |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_pprod.match_1_1 | equal | — |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_prod.match_1_1 | equal | — |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_psum.match_1_3 | equal | — |
| Mathlib.Basic.Nonempty | _private.Mathlib.Basic.Nonempty.0.nonempty_sum.match_1_3 | equal | — |
| Mathlib.FieldTheory.Fixed | AlgEquiv.fintype | equal | — |
| Init.Data.Order.PackageFactories | Std.LinearPreorderPackage.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.PartialOrderPackage.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.PreorderPackage.mk._flat_ctor | equal | — |
| Init.Data.Order.PackageFactories | Std.PreorderPackage.mk.noConfusion | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.buckets_size_withComputedSize | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.buckets_withComputedSize | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.size_withComputedSize | equal | — |
| Std.Data.DHashMap.Internal.Model | Std.DHashMap.Internal.withComputedSize | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentHighlightKind.noConfusion | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentHighlightKind.noConfusionType | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.FoldingRangeKind.noConfusion | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.FoldingRangeKind.noConfusionType | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintKind.noConfusion | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintKind.noConfusionType | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SignatureHelpTriggerKind.noConfusion | equal | — |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SignatureHelpTriggerKind.noConfusionType | equal | — |
| Lean.Attributes | Lean.AttributeApplicationTime.noConfusion | equal | — |
| Lean.Attributes | Lean.AttributeApplicationTime.noConfusionType | equal | — |
| Lean.Attributes | Lean.AttributeKind.noConfusion | equal | — |
| Lean.Attributes | Lean.AttributeKind.noConfusionType | equal | — |
| Std.Time.Time.HourMarker | Std.Time.HourMarker.noConfusion | equal | — |
| Std.Time.Time.HourMarker | Std.Time.HourMarker.noConfusionType | equal | — |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | PositiveLinearMap.mk._flat_ctor | equal | — |

For category (c) the strict driver must have reported an earlier failed declaration, and its reference constant must be absent from the candidate type and replaced by a same-named implicit binder. Generated siblings inherit that witness only across explicit type or inductive-family links in the same source command. A generated name or an earlier error by itself does not suppress an alarm. A future `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.

## Cross-library root priorities

**5,647 unique declarations attributed to 897 observed roots.** 5,505 come from failed commands, 97 from dependent kernel terms, and 45 from source left unvisited after a terminal stop. 282 other nonmatching declarations lack a traced root; 222 were not verified.

First, `roots.py` identifies failed commands that do not mention names from an earlier failed command (a text heuristic, not proof of causation). Lean's per-command environments identify their constants, including generated siblings. Assign each affected declaration once: first to the earliest root of its failed command, then via the shortest local kernel-reference path, finally to a confirmed terminal parser/import stop for its still-unvisited suffix. Ties use source order. Successful and independently checked terms earn no blocker weight. A suffix count measures lost reach, not how many declarations a fix would make correct. First-root order below is chronological, not impact order. Wrong-type discrepancies are listed separately.

| Rank | Owner | Root cause | Blocked declarations | Failed cmd | Dependent | Unvisited suffix | Root events | Examples: module:line · name · status (up to 3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | inductive | deriving Lean.FromJson | 825 | 825 | 0 | 0 | 30 | Lean.Data.Lsp.LanguageFeatures:657 · ParameterInformation · unsupported: deriving Lean.FromJson<br>Lean.Data.Lsp.LanguageFeatures:713 · Color · unsupported: deriving Lean.FromJson<br>Lean.Data.Lsp.LanguageFeatures:505 · SemanticTokensLegend · unsupported: deriving Lean.FromJson |
| 2 | inductive | deriving Hashable | 684 | 684 | 0 | 0 | 8 | Lean.Data.Lsp.LanguageFeatures:260 · SymbolKind · unsupported: deriving Hashable<br>Init.Data.String.Hashable:16 · Hashable · unsupported: deriving Hashable<br>Lean.Data.Lsp.LanguageFeatures:29 · CompletionItemKind · unsupported: deriving Hashable |
| 3 | instances | stuck instance | 517 | 455 | 62 | 0 | 68 | Std.Data.DHashMap.Internal.Model:47 · bucket · unsupported: stuck instance: LT<br>Mathlib.Geometry.Convex.Cone.Pointed:32 · PointedCone · unsupported: stuck instance: Semiring<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:109 · IsSymmetric · unsupported: stuck instance: CommSemiring |
| 4 | terms | unavailable field | 421 | 421 | 0 | 0 | 176 | Mathlib.Combinatorics.Matroid.Closure:103 · IsFlat.iInter · unsupported: unavailable field: Matroid.IsFlat<br>Init.Data.Iterators.Consumers.Monadic.Access:18 · IterM.IsPlausibleNthOutputStep · unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:182 · padicValNat_self · unsupported: unavailable field: Function.self |
| 5 | meta | unassigned declaration metavariable | 376 | 376 | 0 | 0 | 10 | Mathlib.GroupTheory.Congruence.Defs:60 · AddCon · unsupported: unassigned declaration metavariable<br>Mathlib.Control.Traversable.Basic:73 · ApplicativeTransformation · unsupported: unassigned declaration metavariable<br>Mathlib.MeasureTheory.Measure.OpenPos:38 · IsOpenPosMeasure · unsupported: unassigned declaration metavariable |
| 6 | meta | postponed elaboration | 248 | 248 | 0 | 0 | 82 | Mathlib.Order.OmegaCompletePartialOrder:170 · OmegaCompletePartialOrder · unsupported: postponed elaboration<br>Std.WP.Assertion:53 · NondetFun · unsupported: postponed elaboration<br>Mathlib.GroupTheory.Congruence.Defs:197 · toQuotient · unsupported: postponed elaboration |
| 7 | inductive | autoParam structure field | 224 | 224 | 0 | 0 | 4 | Init.Data.Order.PackageFactories:59 · Packages.PreorderOfLEArgs · unsupported: autoParam structure field<br>Lean.Attributes:25 · AttributeImplCore · unsupported: autoParam structure field<br>Mathlib.CategoryTheory.ConcreteCategory.Bundled:35 · Bundled · unsupported: autoParam structure field |
| 8 | inductive | deriving Lean.ToJson | 207 | 207 | 0 | 0 | 5 | Lean.Data.Lsp.LanguageFeatures:428 · SemanticTokenType · unsupported: deriving Lean.ToJson<br>Lean.Data.Lsp.LanguageFeatures:474 · SemanticTokenModifier · unsupported: deriving Lean.ToJson<br>Lean.Data.Lsp.LanguageFeatures:204 · Hover · unsupported: deriving Lean.ToJson |
| 9 | inductive | missing member of inductive block | 147 | 146 | 1 | 0 | 2 | Lean.Attributes:20 · AttrM · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed<br>Mathlib.Tactic.CategoryTheory.ToApp:38 · catAppSimp · unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| 10 | terms | Lean.Parser.Term.do | 128 | 125 | 3 | 0 | 27 | Mathlib.Tactic.DefEqAbuse:120 · visitWithM · unsupported: Lean.Parser.Term.do<br>Mathlib.Tactic.CategoryTheory.ToApp:48 · toCatExpr · unsupported: Lean.Parser.Term.do<br>Init.Data.Nat.Control:19 · forM · unsupported: Lean.Parser.Term.do |
| 11 | tactics | dependent congruence cast | 116 | 116 | 0 | 0 | 3 | Mathlib.Logic.Equiv.Basic:66 · Perm.subtypeCongr.apply · unsupported: dependent congruence cast<br>Mathlib.Logic.Equiv.Basic:141 · piCongrRight · unsupported: dependent congruence cast<br>Mathlib.Logic.Equiv.Basic:998 · semiconj₂_conj · unsupported: dependent congruence cast |
| 12 | terms | auto-bound implicit local | 103 | 103 | 0 | 0 | 28 | Mathlib.GroupTheory.Congruence.Defs:711 · liftOnUnits · unsupported: auto-bound implicit local<br>Mathlib.FieldTheory.Fixed:181 · minpoly · unsupported: auto-bound implicit local<br>Mathlib.Geometry.Convex.Cone.Pointed:121 · mem_toConvexCone · unsupported: auto-bound implicit local |
| 13 | olean | runtime: registered term elaborator | 92 | 92 | 0 | 0 | 27 | Mathlib.Combinatorics.Matroid.Closure:133 · closure · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderSetOf<br>Mathlib.MeasureTheory.Measure.OpenPos:113 · eqOn_open_of_ae_eq · unsupported: registered term elaborator: Filter.elabEventuallyEq<br>Mathlib.Topology.Algebra.Group.GroupTopology:180 · coinduced · unsupported: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| 14 | inductive | deriving clause | 81 | 81 | 0 | 0 | 2 | Std.Time.Date.Unit.Weekday:47 · Ordinal · unsupported: deriving clause<br>Mathlib.Probability.UniformOn:52 · uniformOn · unsupported: deriving clause |
| 15 | instances | stuck coercion | 80 | 80 | 0 | 0 | 33 | Mathlib.SetTheory.Cardinal.Subfield:33 · Operands · unsupported: stuck coercion: nonconstant<br>Mathlib.FieldTheory.Fixed:81 · IsInvariantSubfield.toMulSemiringAction · unsupported: stuck coercion: nonconstant<br>Mathlib.FieldTheory.IntermediateField.Algebraic:64 · eq_of_le_of_finrank_le · unsupported: stuck coercion: nonconstant |
| 16 | olean | runtime: lean_string_contains | 78 | 78 | 0 | 0 | 13 | Std.Data.DHashMap.Internal.Model:408 · insertListₘ · unsupported: runtime macro _aux_Init_NotationExtra___macroRules_term_×__1_1: lean_string_contains<br>Mathlib.Logic.Equiv.Basic:351 · subtypeSigmaEquiv · unsupported: runtime macro _aux_Init_NotationExtra___macroRules_termΣ_,__1: lean_string_contains<br>Mathlib.Basic.Nonempty:126 · nonempty_sigma · unsupported: runtime macro _aux_Init_NotationExtra___macroRules_termΣ_,__1: lean_string_contains |
| 17 | meta | context change with unassigned metavariables | 76 | 76 | 0 | 0 | 1 | Init.Omega.LinearCombo:39 · LinearCombo · unsupported: context change with unassigned metavariables |
| 18 | olean | runtime: invalid module path component | 62 | 62 | 0 | 0 | 10 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:200 · esymm · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:607 · padicValNat_factorial · unsupported: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component<br>Mathlib.Analysis.Calculus.TangentCone.Basic:37 · tangentConeAt_mono_field · unsupported: runtime macro Mathlib.Tactic.GRewrite._aux_Mathlib_Tactic_GRewrite_Elab___macroRules_Mathlib_Tactic_GRewrite_grwSeq_1: invalid module path component |
| 19 | parser | could not parse command | 56 | 15 | 2 | 39 | 6 | Mathlib.Geometry.Convex.Cone.Pointed:209 · hull.unexpander · unsupported: command at byte 7981; furthest token at byte 8251<br>Mathlib.Probability.ConditionalProbability:93 · condUnexpander · unsupported: command at byte 3359; furthest token at byte 3504<br>Lean.Elab.Recall:33 · elabRecall? · unsupported: command at byte 892; furthest token at byte 1024 |
| 20 | commands | attribute export | 53 | 53 | 0 | 0 | 3 | Lean.ResolveName:48 · isReservedName · unsupported: attribute export<br>Lean.Attributes:523 · updateEnvAttributesImpl · unsupported: attribute export<br>Lean.Attributes:535 · getNumBuiltinAttributesImpl · unsupported: attribute export |
| 21 | olean | runtime: Lean.Parser.Tactic.omega | 52 | 52 | 0 | 0 | 8 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:33 · aux1 · unsupported: Lean.Parser.Tactic.omega<br>Std.Data.DHashMap.Internal.Model:104 · exists_bucket_of_uset · unsupported: Lean.Parser.Tactic.omega<br>Init.Data.Nat.Control:61 · foldM · unsupported: Lean.Parser.Tactic.omega |
| 22 | terms | auto parameter without declaration context | 50 | 50 | 0 | 0 | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving:42 · MeasurePreserving · unsupported: auto parameter without declaration context |
| 23 | terms | unknown identifier | 48 | 48 | 0 | 0 | 33 | Mathlib.Data.List.Forall2:278 · sublistForall₂_iff · error: 13015: unknown identifier: forall₂_nil_right_iff<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:265 · padicValRat_le_padicValRat_iff · error: 10522: unknown identifier: finite_int_prime_iff<br>Mathlib.Analysis.Calculus.TangentCone.Basic:286 · uniqueDiffWithinAt_of_mem_nhds · error: 11535: unknown identifier: uniqueDiffWithinAt_univ.inter |
| 24 | olean | Mathlib.Tactic.splitIfs | 48 | 48 | 0 | 0 | 4 | Mathlib.Logic.Equiv.Basic:628 · swapCore_swapCore · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Logic.Equiv.Basic:108 · subtypePreimage · unsupported: Mathlib.Tactic.splitIfs<br>Mathlib.Logic.Equiv.Basic:631 · swapCore_comm · unsupported: Mathlib.Tactic.splitIfs |
| 25 | match | type mismatch | 41 | 41 | 0 | 0 | 9 | Mathlib.Data.List.Forall2:67 · forall₂_nil_left_iff · error: 0: type mismatch<br>Mathlib.Logic.Equiv.Basic:411 · subtypePiEquivPi · error: 0: type mismatch<br>Mathlib.Algebra.Group.WithOne.Map:53 · map₂_bot_right · error: 0: type mismatch |
| 26 | commands | attribute simps! | 36 | 36 | 0 | 0 | 6 | Mathlib.Algebra.Order.Module.PositiveLinearMap:101 · comp · unsupported: attribute simps!<br>Mathlib.Logic.Equiv.Basic:982 · piCongrSet · unsupported: attribute simps!<br>Mathlib.Order.OmegaCompletePartialOrder:525 · ofFun · unsupported: attribute simps! |
| 27 | commands | attribute wikidata | 33 | 4 | 29 | 0 | 1 | Mathlib.Probability.ConditionalProbability:70 · cond · unsupported: attribute wikidata |
| 28 | commands | Lean.Parser.Command.initialize | 32 | 32 | 0 | 0 | 28 | Lean.ResolveName:34 · Lean.reservedNamePredicatesRef · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Arith.Linear:30 · _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize<br>Lean.Meta.Tactic.Grind.Order:16 · _private.Lean.Meta.Tactic.Grind.Order.0.Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.3007973156._hygCtx._hyg.2 · unsupported: Lean.Parser.Command.initialize |
| 29 | terms | stuck term elaboration | 31 | 31 | 0 | 0 | 12 | Mathlib.GroupTheory.Congruence.Defs:189 · Quotient · unsupported: stuck term  at 7940: Setoid<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:68 · le_emultiplicity_iff_replicate_subperm_primeFactorsList · unsupported: stuck term term_≤_ at 2191: nonconstant<br>Init.Data.Order.PackageFactories:516 · _root_.Std.OrientedCmp.of_gt_iff_lt · unsupported: stuck term term_=_ at 21602: nonconstant |
| 30 | meta | unsolved metavariable | 28 | 28 | 0 | 0 | 8 | Mathlib.Analysis.Calculus.TangentCone.Basic:161 · tangentConeAt_subset_zero · error: 6907: unsolved metavariable<br>Std.Time.Time.HourMarker:71 · toRelative · error: 1749: unsolved metavariable<br>Mathlib.Tactic.DefEqAbuse:294 · isIdenticalSidesStr · error: 15368: unsolved metavariable |
| 31 | terms | Lean.Parser.Term.haveI | 26 | 26 | 0 | 0 | 4 | Init.Data.Array.MinMax:23 · min · unsupported: Lean.Parser.Term.haveI<br>Mathlib.Topology.Algebra.Group.GroupTopology:50 · continuous_mul' · unsupported: Lean.Parser.Term.haveI<br>Init.Data.Array.MinMax:52 · max · unsupported: Lean.Parser.Term.haveI |
| 32 | olean | runtime: Lean.Parser.Tactic.grind | 24 | 24 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:96 · Perm.subtypeCongr.trans · unsupported: Lean.Parser.Tactic.grind |
| 33 | parser | unresolved macro-scoped identifier | 23 | 23 | 0 | 0 | 16 | Mathlib.Order.OmegaCompletePartialOrder:634 · toMono · unsupported: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.3<br>Mathlib.Order.OmegaCompletePartialOrder:493 · OmegaCompletePartialOrder.instFunLikeContinuousHom · unsupported: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2<br>Mathlib.Order.OmegaCompletePartialOrder:501 · OmegaCompletePartialOrder.instPartialOrderContinuousHom · unsupported: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2 |
| 34 | terms | field receiver has no type namespace | 23 | 23 | 0 | 0 | 14 | Mathlib.MeasureTheory.Measure.OpenPos:104 · interior_eq_empty_of_null · unsupported: field receiver has no type namespace<br>Init.Data.Nat.Div.Lemmas:63 · le_mul_iff_le_left · unsupported: field receiver has no type namespace<br>Mathlib.Combinatorics.Matroid.Closure:544 · Indep.inter_isBasis_sInter · unsupported: field receiver has no type namespace |
| 35 | tactics | rewrite pattern not found | 23 | 23 | 0 | 0 | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic:462 · padicValNat_dvd_iff_le_of_ne_one · error: 20022: rewrite pattern not found<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:34 · padicValNat_eq_emultiplicity_of_ne_one · error: 1026: rewrite pattern not found<br>Mathlib.Topology.Algebra.Order.Field:237 · bdd_le_mul_tendsto_zero' · error: 12136: rewrite pattern not found |
| 36 | inductive | inherited field type mismatch | 23 | 23 | 0 | 0 | 2 | Mathlib.Topology.Algebra.Group.GroupTopology:173 · GroupTopology.instCompleteLattice · unsupported: inherited field type mismatch<br>Mathlib.Algebra.Order.Module.PositiveLinearMap:49 · PositiveLinearMap.ofClass · unsupported: inherited field type mismatch |
| 37 | terms | set builder binder predicate | 20 | 20 | 0 | 0 | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein:108 · sets · unsupported: set builder binder predicate<br>Mathlib.Dynamics.FixedPoints.Defs:27 · fixedPoints · unsupported: set builder binder predicate |
| 38 | commands | attribute fun_prop | 19 | 19 | 0 | 0 | 8 | Mathlib.Order.OmegaCompletePartialOrder:314 · ωScottContinuous.const · unsupported: attribute fun_prop<br>Mathlib.Geometry.Convex.ConvexSpace.Topology:46 · continuous_weights_apply · unsupported: attribute fun_prop<br>Mathlib.Order.OmegaCompletePartialOrder:274 · ωScottContinuous.id · unsupported: attribute fun_prop |
| 39 | inductive | parent subobject or unrecognized inherited field | 17 | 17 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:110 · map · unsupported: parent subobject or unrecognized inherited field<br>Mathlib.FieldTheory.IntermediateField.Algebraic:28 · Subalgebra.IsAlgebraic.toIntermediateField · unsupported: parent subobject or unrecognized inherited field |
| 40 | terms | sparse catch-all with dependent columns | 15 | 15 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:215 · rel_append · unsupported: sparse catch-all with dependent columns |
| 41 | tactics | Lean.Parser.Tactic.replace | 14 | 14 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:119 · succ_div_of_dvd · unsupported: Lean.Parser.Tactic.replace<br>Mathlib.MeasureTheory.Measure.Continuity:33 · _root_.Directed.measure_iUnion · unsupported: Lean.Parser.Tactic.replace<br>Init.Data.Nat.Div.Lemmas:145 · succ_div_of_not_dvd · unsupported: Lean.Parser.Tactic.replace |
| 42 | commands | attribute cbv_eval | 14 | 14 | 0 | 0 | 2 | Init.Data.Array.MinMax:116 · min?_toList · unsupported: attribute cbv_eval<br>Init.Data.Array.MinMax:156 · max?_toList · unsupported: attribute cbv_eval |
| 43 | terms | rcases forward dependencies | 14 | 14 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:320 · subtypeSubtypeEquivSubtypeExists · unsupported: rcases forward dependencies |
| 44 | commands | attribute functor_norm | 13 | 13 | 0 | 0 | 8 | Mathlib.Control.Basic:53 · seq_map_assoc · unsupported: attribute functor_norm<br>Mathlib.Control.Traversable.Basic:128 · preserves_pure · unsupported: attribute functor_norm<br>Mathlib.Control.Basic:61 · map_seq · unsupported: attribute functor_norm |
| 45 | tactics | simp configuration | 13 | 13 | 0 | 0 | 1 | Init.Data.Nat.Power2.Basic:18 · nextPowerOfTwo_dec · unsupported: simp configuration: arith |
| 46 | tactics | unsolved goals | 12 | 12 | 0 | 0 | 7 | Mathlib.Topology.Algebra.Order.Field:275 · tendsto_const_mul_pow_nhds_iff' · error: 14091: unsolved goals<br>Mathlib.Logic.Equiv.Basic:86 · Perm.subtypeCongr.refl · error: 3197: unsolved goals<br>Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:76 · esymm_of_card_lt · error: 2006: unsolved goals |
| 47 | match | equation generation requires the owner's exposure in module mode | 12 | 12 | 0 | 0 | 4 | Std.Do.SPred.SPred:156 · conjunction_apply · unsupported: equation generation requires the owner's exposure in module mode<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:95 · of_ne_one_ne_zero · unsupported: equation generation requires the owner's exposure in module mode<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:115 · eq_zero_iff · unsupported: equation generation requires the owner's exposure in module mode |
| 48 | tactics | rewrite relation | 12 | 12 | 0 | 0 | 3 | Std.Data.DHashMap.Internal.Model:544 · modify_eq_alter · unsupported: rewrite relation<br>Mathlib.RingTheory.Ideal.Lattice:38 · Ideal.instIsTwoSidedBot · unsupported: rewrite relation<br>Std.Data.DHashMap.Internal.Model:574 · modify_eq_alter · unsupported: rewrite relation |
| 49 | commands | attribute norm_cast | 11 | 11 | 0 | 0 | 8 | Mathlib.Data.Rat.BigOperators:32 · cast_sum · unsupported: attribute norm_cast<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:178 · padicValRat_of_nat · unsupported: attribute norm_cast<br>Mathlib.Geometry.Convex.Cone.Pointed:156 · _root_.ConvexCone.coe_toPointedCone · unsupported: attribute norm_cast |
| 50 | tactics | simp made no progress | 11 | 11 | 0 | 0 | 3 | Mathlib.Analysis.Calculus.TangentCone.Basic:204 · tangentConeAt_univ · error: 8561: simp made no progress<br>Mathlib.Order.PropInstances:95 · eq_top_iff_refl_of_subsingleton · error: 2687: simp made no progress<br>Mathlib.Order.PropInstances:99 · eq_bot_iff_irrefl_of_subsingleton · error: 2914: simp made no progress |
| 51 | parser | unconsumed command syntax | 11 | 5 | 0 | 6 | 2 | Mathlib.Lean.Meta:45 · intros! · unsupported: unconsumed syntax at byte 1436<br>Mathlib.Tactic.CategoryTheory.ToApp:133 · _private.Mathlib.Tactic.CategoryTheory.ToApp.0.Mathlib.Tactic.CategoryTheory.ToApp.initFn._@.Mathlib.Tactic.CategoryTheory.ToApp.3382173775._hygCtx._hyg.2 · unsupported: unconsumed syntax at byte 6288 |
| 52 | commands | Lean.Parser.Command.classAbbrev | 11 | 11 | 0 | 0 | 1 | Std.WP.Assertion:33 · abbrev · unsupported: Lean.Parser.Command.classAbbrev |
| 53 | inductive | inductive elimination target expected | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:581 · subtypeQuotientEquivQuotientSubtype · error: 25243: inductive elimination target expected |
| 54 | meta | unsolved universe constraints | 11 | 11 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:65 · updateAllBuckets · unsupported: unsolved universe constraints |
| 55 | tactics | simp expression | 11 | 11 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:432 · sigmaSubtype · unsupported: simp expression |
| 56 | olean | Mathlib.Tactic.GCongr.gcongr | 10 | 10 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:63 · tangentConeAt_mono_nhds · unsupported: Mathlib.Tactic.GCongr.gcongr<br>Mathlib.Analysis.Calculus.TangentCone.Basic:31 · tangentConeAt_mono · unsupported: Mathlib.Tactic.GCongr.gcongr |
| 57 | tactics | could not assign tactic goal | 10 | 10 | 0 | 0 | 2 | Mathlib.GroupTheory.MonoidLocalization.Divisibility:21 · map_isUnit_iff · error: 0: could not assign tactic goal<br>Mathlib.GroupTheory.MonoidLocalization.Divisibility:30 · map_dvd_map · error: 0: could not assign tactic goal |
| 58 | terms | Lean.Parser.Term.unreachable | 10 | 10 | 0 | 0 | 1 | Lean.ResolveName:220 · resolveNamespaceUsingScope? · unsupported: Lean.Parser.Term.unreachable |
| 59 | parser | ambiguous notation in a section | 9 | 9 | 0 | 0 | 5 | Lean.Attributes:263 · registerParametricAttributeExt · unsupported: ambiguous notation in a section<br>Mathlib.Combinatorics.Matroid.Closure:413 · Indep.insert_sdiff_indep_iff · unsupported: ambiguous notation in a section<br>Std.Data.HashSet.RawDecidableEquiv:22 · instDecidableEquiv · unsupported: ambiguous notation in a section |
| 60 | olean | Mathlib.Tactic.setTactic | 9 | 9 | 0 | 0 | 1 | Mathlib.SetTheory.Cardinal.SchroederBernstein:45 · schroeder_bernstein_of_rel · unsupported: Mathlib.Tactic.setTactic |
| 61 | terms | instance priority or scope | 8 | 8 | 0 | 0 | 7 | Init.Omega.LinearCombo:31 · _private.Init.Omega.LinearCombo.0.Lean.Omega.instToStringInt · unsupported: instance priority or scope<br>Init.Data.Order.PackageFactories:41 · beqOfDecidableLE · unsupported: instance priority or scope<br>Init.Data.Order.PackageFactories:269 · instOrdOfDecidableLE · unsupported: instance priority or scope |
| 62 | commands | expected unhygienic identifier | 8 | 8 | 0 | 0 | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic:113 · UniqueDiffWithinAt.closure · unsupported: expected unhygienic identifier<br>Mathlib.Analysis.Calculus.TangentCone.Basic:106 · UniqueDiffWithinAt.mono · unsupported: expected unhygienic identifier |
| 63 | match | nested conditional before matcher | 8 | 8 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:31 · mod_add_mod_eq · unsupported: nested conditional before matcher<br>Std.Data.DHashMap.Internal.Model:236 · uset · unsupported: nested conditional before matcher |
| 64 | terms | neither side of equality occurs in the type | 8 | 8 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:116 · left_unique_forall₂' · error: 4427: neither side of equality occurs in the type<br>Mathlib.Data.List.Forall2:124 · right_unique_forall₂' · error: 4861: neither side of equality occurs in the type |
| 65 | inductive | blocked inherited field assignment | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:115 · GroupTopology.instBoundedOrder · unsupported: blocked inherited field assignment |
| 66 | olean | Aesop.Frontend.Parser.aesopTactic | 8 | 8 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:147 · pair · unsupported: Aesop.Frontend.Parser.aesopTactic |
| 67 | terms | Mathlib.Meta.FunProp.funPropTacStx | 8 | 8 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Group.GroupTopology:103 · GroupTopology.instBot · unsupported: Mathlib.Meta.FunProp.funPropTacStx |
| 68 | commands | local where declarations | 7 | 7 | 0 | 0 | 1 | Mathlib.Tactic.DefEqAbuse:75 · visitTraceNodesM · unsupported: local where declarations |
| 69 | olean | runtime: simproc: ExistsAndEq.existsAndEq | 7 | 7 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:202 · finite_int_prime_iff · unsupported: simproc: ExistsAndEq.existsAndEq |
| 70 | match | match_pattern result type | 6 | 6 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:75 · forall₂_cons_left_iff · unsupported: match_pattern result type<br>Mathlib.Data.List.Forall2:85 · forall₂_cons_right_iff · unsupported: match_pattern result type |
| 71 | tactics | Lean.Parser.Tactic.lia | 6 | 6 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:555 · range_pow_padicValNat_subset_divisors · unsupported: Lean.Parser.Tactic.lia<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:527 · nat_log_eq_padicValNat_iff · unsupported: Lean.Parser.Tactic.lia |
| 72 | inductive | missing structure field or default | 6 | 6 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:41 · piOptionEquivProd · unsupported: missing structure field or default |
| 73 | olean | runtime: simproc: Nat.reducePow | 5 | 5 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:563 · range_pow_padicValNat_subset_divisors' · unsupported: simproc: Nat.reducePow<br>Init.Data.Nat.Power2.Basic:53 · isPowerOfTwo_mul_two_of_isPowerOfTwo · unsupported: simproc: Nat.reducePow |
| 74 | terms | invalid numeral | 5 | 5 | 0 | 0 | 2 | Mathlib.Basic.Nonempty:37 · exists_const_iff · unsupported: invalid numeral<br>Mathlib.RingTheory.Ideal.Lattice:41 · Ideal.instIsTwoSidedTop · unsupported: invalid numeral |
| 75 | tactics | simp unavailable definition body | 5 | 5 | 0 | 0 | 1 | Std.Data.DHashMap.Internal.Model:751 · Const.insertManyIfNewUnit_eq_insertListIfNewUnitₘ · unsupported: simp unavailable definition body |
| 76 | meta | heartbeat limit | 4 | 4 | 0 | 0 | 4 | Mathlib.FieldTheory.IntermediateField.Algebraic:24 · IntermediateField.coe_isIntegral_iff · unsupported: heartbeat limit<br>Mathlib.FieldTheory.IntermediateField.Algebraic:146 · isAlgebraic_iff · unsupported: heartbeat limit<br>Mathlib.FieldTheory.IntermediateField.Algebraic:149 · isIntegral_iff · unsupported: heartbeat limit |
| 77 | terms | lambda in generated instance name | 4 | 4 | 0 | 0 | 4 | Lean.Meta.Tactic.Grind.VarRename:37 · Lean.Meta.Grind.instCoeFunVarRenameForallVar · unsupported: lambda in generated instance name<br>Mathlib.Logic.Equiv.Basic:1000 · Equiv.instAssociativeCoeForallForallArrowCongr · unsupported: lambda in generated instance name<br>Mathlib.RingTheory.Ideal.Lattice:43 · Ideal.instIsTwoSidedIInf · unsupported: lambda in generated instance name |
| 78 | terms | Lean.Parser.Term.unop | 4 | 4 | 0 | 0 | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic:137 · neg · unsupported: Lean.Parser.Term.unop<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:247 · inv · unsupported: Lean.Parser.Term.unop<br>Mathlib.NumberTheory.Padics.PadicVal.Basic:339 · self_pow_inv · unsupported: Lean.Parser.Term.unop |
| 79 | olean | Batteries.Tactic.Alias.aliasLR | 4 | 4 | 0 | 0 | 2 | Mathlib.Order.OmegaCompletePartialOrder:290 · OmegaCompletePartialOrder.ωScottContinuous.monotone_map_ωSup · unsupported: Batteries.Tactic.Alias.aliasLR<br>Mathlib.Order.OmegaCompletePartialOrder:300 · OmegaCompletePartialOrder.ωScottContinuous.map_ωSup_of_orderHom · unsupported: Batteries.Tactic.Alias.aliasLR |
| 80 | olean | runtime: lean_string_intercalate | 4 | 4 | 0 | 0 | 2 | Lean.ResolveName:105 · Lean.ResolveName.backward.privateInPublic · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate<br>Lean.ResolveName:112 · Lean.ResolveName.backward.privateInPublic.warn · unsupported: runtime macro Lean.Option._aux_Lean_Data_Options___macroRules_Lean_Option_registerBuiltinOption_1: lean_string_intercalate |
| 81 | olean | runtime: simproc: Nat.reduceEqDiff | 4 | 4 | 0 | 0 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic:119 · eq_zero_of_not_dvd · unsupported: simproc: Nat.reduceEqDiff<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:58 · eq_zero_iff · unsupported: simproc: Nat.reduceEqDiff |
| 82 | terms | monad lift or missing coercion | 4 | 4 | 0 | 0 | 2 | Mathlib.Data.List.Forall2:140 · Forall₂.get · unsupported: monad lift or missing coercion<br>Lean.Attributes:441 · AttributeExtension.mkInitial · unsupported: monad lift or missing coercion |
| 83 | inductive | nested inductive predicate recursive call | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:262 · rel_filterMap · unsupported: nested inductive predicate recursive call |
| 84 | match | eliminator argument type mismatch | 4 | 4 | 0 | 0 | 1 | Mathlib.Order.PropInstances:20 · Prop.instDistribLattice · error: 0: eliminator argument type mismatch |
| 85 | terms | in-place definitional hypothesis change | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:249 · rel_filter · unsupported: in-place definitional hypothesis change |
| 86 | terms | instance synthesis failed | 4 | 4 | 0 | 0 | 1 | Mathlib.Basic.Finite.Prod:183 · Finite.image2 · error: 6282: instance synthesis failed |
| 87 | terms | missing case requiring contradiction search | 4 | 4 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:146 · forall₂_of_length_eq_of_get · unsupported: missing case requiring contradiction search |
| 88 | terms | overloaded candidate pending synthesis | 4 | 4 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:485 · padicValNat_primes · unsupported: overloaded candidate pending synthesis |
| 89 | commands | attribute mono | 3 | 3 | 0 | 0 | 3 | Mathlib.Order.OmegaCompletePartialOrder:136 · map_le_map · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:209 · ωSup_le_ωSup_of_le · unsupported: attribute mono<br>Mathlib.Order.OmegaCompletePartialOrder:543 · apply_mono · unsupported: attribute mono |
| 90 | terms | Lean.Parser.Term.binop_lazy | 3 | 3 | 0 | 0 | 3 | Mathlib.Control.Basic:141 · succeeds · unsupported: Lean.Parser.Term.binop_lazy<br>Mathlib.Control.Basic:145 · tryM · unsupported: Lean.Parser.Term.binop_lazy<br>Mathlib.Control.Basic:149 · try? · unsupported: Lean.Parser.Term.binop_lazy |
| 91 | olean | Mathlib.Tactic.convert | 3 | 3 | 0 | 0 | 2 | Mathlib.Combinatorics.Matroid.Closure:536 · Indep.inter_isBasis_iInter · unsupported: Mathlib.Tactic.convert<br>Mathlib.Basic.Finite.Prod:62 · Equiv.finite_right · unsupported: Mathlib.Tactic.convert |
| 92 | parser | Mathlib.Notation3.notation3 | 3 | 3 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:30 · _private.Mathlib.Geometry.Convex.Cone.Pointed.0.«termR≥0» · unsupported: Mathlib.Notation3.notation3 |
| 93 | tactics | Lean.Parser.Tactic.Conv.conv | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:168 · add_div · unsupported: Lean.Parser.Tactic.Conv.conv |
| 94 | terms | custom eliminator target order | 3 | 3 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:256 · base_induction · unsupported: custom eliminator target order |
| 95 | terms | generalized field receiver type | 3 | 3 | 0 | 0 | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal:40 · diagonal_comp_single · unsupported: generalized field receiver type |
| 96 | terms | rcases target type | 3 | 3 | 0 | 0 | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic:82 · mem_closure_of_nonempty_tangentConeAt · unsupported: rcases target type |
| 97 | commands | scoped or local attribute | 2 | 2 | 0 | 0 | 7 | Mathlib.Order.OmegaCompletePartialOrder:305 · Function.comp_def._simp_2 · unsupported: scoped or local attribute<br>Init.Data.Order.PackageFactories:512 · (unnamed command) · unsupported: scoped or local attribute<br>Mathlib.Analysis.Analytic.Composition:854 · (unnamed command) · unsupported: scoped or local attribute |
| 98 | olean | Batteries.Tactic.Alias.alias | 2 | 2 | 0 | 0 | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic:75 · padicValNat.self · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.NumberTheory.Padics.PadicVal.Defs:48 · padicValNat_def' · unsupported: Batteries.Tactic.Alias.alias<br>Mathlib.Analysis.Analytic.Composition:869 · (unnamed command) · unsupported: Batteries.Tactic.Alias.alias |
| 99 | terms | reflexivity through implicit lambdas | 2 | 2 | 0 | 0 | 3 | Init.Data.Nat.Div.Lemmas:235 · mod_eq_mod_iff · unsupported: reflexivity through implicit lambdas<br>Mathlib.RingTheory.Ideal.Lattice:104 · eq_bot_or_top · unsupported: reflexivity through implicit lambdas<br>Mathlib.Analysis.Analytic.Composition:1062 · gather · unsupported: reflexivity through implicit lambdas |
| 100 | commands | unknown identifier | 2 | 2 | 0 | 0 | 2 | Lean.Attributes:494 · isAttribute · error: 23114: unknown identifier: attributeExtension.getState<br>Lean.Attributes:497 · getAttributeNames · error: 23239: unknown identifier: attributeExtension.getState |
| 101 | inductive | missing inherited field or unresolved default | 2 | 2 | 0 | 0 | 2 | Std.Time.Time.HourMarker:46 · Std.Time.instTransOrdHourMarker · unsupported: missing inherited field or unresolved default<br>Std.Time.Time.HourMarker:49 · Std.Time.instLawfulEqOrdHourMarker · unsupported: missing inherited field or unresolved default |
| 102 | terms | ext generator | 2 | 2 | 0 | 0 | 2 | Std.Do.SPred.SPred:41 · Std.Do.SPred.ext_nil_iff · unsupported: ext generator<br>Std.Do.SPred.SPred:45 · Std.Do.SPred.ext_cons_iff · unsupported: ext generator |
| 103 | terms | intro rfl | 2 | 2 | 0 | 0 | 2 | Init.Data.Nat.Div.Lemmas:220 · mod_mod_eq_mod_mod_of_dvd · unsupported: intro rfl<br>Init.Data.Nat.Div.Lemmas:228 · mod_mod_eq_mod_mod_mod_of_dvd · unsupported: intro rfl |
| 104 | commands | local Lean.Parser.Command.universe | 2 | 2 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:95 · toNatTrans_congr · unsupported: local Lean.Parser.Command.universe |
| 105 | inductive | nested anonymous constructor with one field | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:94 · OmegaCompletePartialOrder.Chain.instInhabited · unsupported: nested anonymous constructor with one field |
| 106 | match | unmatched named argument | 2 | 2 | 0 | 0 | 1 | Mathlib.GroupTheory.Congruence.Defs:117 · toSetoid_injective · unsupported: unmatched named argument |
| 107 | meta | auto implicit type contains an unsolved metavariable | 2 | 2 | 0 | 0 | 1 | Mathlib.Geometry.Convex.Cone.Pointed:123 · ext · unsupported: auto implicit type contains an unsolved metavariable |
| 108 | olean | Mathlib.Tactic.filterUpwards | 2 | 2 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:36 · Filter.Tendsto.atTop_mul_pos · unsupported: Mathlib.Tactic.filterUpwards |
| 109 | tactics | Nat.casesAuxOn | 2 | 2 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:504 · padicValNat_le_nat_log · unsupported: Nat.casesAuxOn |
| 110 | terms | Congr!.congr! | 2 | 2 | 0 | 0 | 1 | Mathlib.Order.OmegaCompletePartialOrder:79 · OmegaCompletePartialOrder.Chain.instFunLikeNat · unsupported: Congr!.congr! |
| 111 | terms | Lean.Parser.Term.panic | 2 | 2 | 0 | 0 | 1 | Std.Time.Date.Unit.Weekday:132 · ofNat! · unsupported: Lean.Parser.Term.panic |
| 112 | terms | Lean.Parser.Term.typeAscription | 2 | 2 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:680 · Lean.Lsp.instFromJsonSignatureHelpTriggerKind · unsupported: Lean.Parser.Term.typeAscription |
| 113 | terms | choice | 2 | 2 | 0 | 0 | 1 | Init.Data.Queue:35 · empty · unsupported: choice |
| 114 | terms | congr heterogeneous equality or implication | 2 | 2 | 0 | 0 | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap:77 · PositiveLinearMap.instFunLike · unsupported: congr heterogeneous equality or implication |
| 115 | terms | contradiction search for empty types and disequalities | 2 | 2 | 0 | 0 | 1 | Init.Data.Nat.Div.Lemmas:96 · div_pos · unsupported: contradiction search for empty types and disequalities |
| 116 | terms | non-Nat literal pattern | 2 | 2 | 0 | 0 | 1 | Lean.Data.Lsp.LanguageFeatures:610 · Lean.Lsp.instFromJsonInlayHintKind · unsupported: non-Nat literal pattern |
| 117 | terms | syntax category noWs | 2 | 2 | 0 | 0 | 1 | Mathlib.Probability.ConditionalProbability:78 · ProbabilityTheory.«term__[\|_]» · unsupported: syntax category noWs |
| 118 | commands | attribute unification_hint._@.Init.Hints._hyg.2 | 1 | 1 | 0 | 0 | 1 | Init.Hints:14 · hint._@.Init.Hints.1215944719._hygCtx._hyg.3 · unsupported: attribute unification_hint._@.Init.Hints._hyg.2 |
| 119 | olean | Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:33 · List.forall₂_iff · unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| 120 | olean | Mathlib.Tactic.tacticSimp_rw___ | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:722 · padicValInt.mul · unsupported: Mathlib.Tactic.tacticSimp_rw___ |
| 121 | parser | unknown syntax category | 1 | 1 | 0 | 0 | 1 | Mathlib.Tactic.CategoryTheory.ToApp:113 · Mathlib.Tactic.CategoryTheory.ToApp.to_app · unsupported: unknown syntax category |
| 122 | tactics | Lean.Parser.Tactic.guardTarget | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:457 · dvd_of_one_le_padicValNat · unsupported: Lean.Parser.Tactic.guardTarget |
| 123 | tactics | Lean.Parser.Tactic.solveByElim | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:35 · Forall₂.imp · unsupported: Lean.Parser.Tactic.solveByElim |
| 124 | terms | Lean.modCast | 1 | 1 | 0 | 0 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic:419 · mul · unsupported: Lean.modCast |
| 125 | terms | generalizing elimination target | 1 | 1 | 0 | 0 | 1 | Mathlib.MeasureTheory.Measure.Continuity:67 · _root_.Monotone.measure_iUnion · unsupported: generalizing elimination target |
| 126 | terms | indexed rcases | 1 | 1 | 0 | 0 | 1 | Mathlib.Data.List.Forall2:305 · SublistForall₂.is_trans · unsupported: indexed rcases |
| 127 | terms | obtain without a single inferred value | 1 | 1 | 0 | 0 | 1 | Mathlib.Topology.Algebra.Order.Field:97 · IsStrictOrderedRing.toContinuousInv₀ · unsupported: obtain without a single inferred value |
| 128 | terms | typed rcases pattern | 1 | 1 | 0 | 0 | 1 | Mathlib.Logic.Equiv.Basic:725 · Equiv.instNontrivialPerm · unsupported: typed rcases pattern |
| 129 | commands | attribute to_fun | 0 | 0 | 0 | 0 | 4 | Mathlib.Analysis.Analytic.Composition:855 · AnalyticAt.comp · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:863 · AnalyticAt.comp_of_eq · unsupported: attribute to_fun<br>Mathlib.Analysis.Analytic.Composition:933 · CPolynomialAt.comp · unsupported: attribute to_fun |
| 130 | commands | meta section | 0 | 0 | 0 | 0 | 4 | Mathlib.Tactic.CategoryTheory.ToApp:32 · (unnamed command) · unsupported: meta section<br>Mathlib.Tactic.DefEqAbuse:53 · (unnamed command) · unsupported: meta section<br>Mathlib.Util.DelabNonCanonical:20 · (unnamed command) · unsupported: meta section |
| 131 | commands | unknown or ambiguous attribute target | 0 | 0 | 0 | 0 | 4 | Mathlib.CategoryTheory.ConcreteCategory.Bundled:45 · (unnamed command) · error: 1384: unknown or ambiguous attribute target<br>Mathlib.Combinatorics.Matroid.Closure:98 · (unnamed command) · error: 4726: unknown or ambiguous attribute target<br>Mathlib.Order.OmegaCompletePartialOrder:489 · (unnamed command) · error: 18223: unknown or ambiguous attribute target |
| 132 | terms | unknown or ambiguous documentation target | 0 | 0 | 0 | 0 | 4 | Mathlib.GroupTheory.Congruence.Defs:73 · (unnamed command) · error: 2960: unknown or ambiguous documentation target<br>Mathlib.Logic.Equiv.Basic:811 · (unnamed command) · error: 32544: unknown or ambiguous documentation target<br>Mathlib.GroupTheory.Congruence.Defs:76 · (unnamed command) · error: 3066: unknown or ambiguous documentation target |
| 133 | commands | Lean.Parser.Command.initialize_simps_projections | 0 | 0 | 0 | 0 | 2 | Mathlib.Algebra.Order.Module.PositiveLinearMap:87 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections<br>Mathlib.Order.OmegaCompletePartialOrder:84 · (unnamed command) · unsupported: Lean.Parser.Command.initialize_simps_projections |
| 134 | tactics | simp function argument | 0 | 0 | 0 | 0 | 2 | Mathlib.Analysis.Analytic.Composition:129 · removeZero_applyComposition · unsupported: simp function argument<br>Mathlib.Analysis.Analytic.Composition:135 · applyComposition_update · unsupported: simp function argument |
| 135 | meta | unknown universe level | 0 | 0 | 0 | 0 | 1 | Init.Data.Queue:33 · (unnamed command) · error: 951: unknown universe level |
| 136 | tactics | simp of open metavariable | 0 | 0 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:117 · applyComposition_single · unsupported: simp of open metavariable |
| 137 | tactics | unavailable kernel dependency | 0 | 0 | 0 | 0 | 1 | Mathlib.Analysis.Analytic.Composition:339 · id · unsupported: unavailable kernel dependency: _private.Mathlib.Analysis.Normed.Operator.Basic.0.ContinuousLinearMap.uniformity_eq_seminorm._simp_1_8 |

## First observed strict root in each file

| Module | Line | Name | Status | Declarations attributed to this root |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 24 | mkRecallSuggestion | unsupported: Lean.Parser.Term.do | 4 |
| Mathlib.Tactic.DefEqAbuse | 53 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Order.OmegaCompletePartialOrder | 79 | OmegaCompletePartialOrder.Chain.instFunLikeNat | unsupported: Congr!.congr! | 2 |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 45 | schroeder_bernstein_of_rel | unsupported: Mathlib.Tactic.setTactic | 9 |
| Lean.Compiler.LCNF.Renaming | 19 | Param.applyRenaming | unsupported: Lean.Parser.Term.do | 4 |
| Mathlib.SetTheory.Cardinal.Subfield | 33 | Operands | unsupported: stuck coercion: nonconstant | 20 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 75 | padicValNat.self | unsupported: Batteries.Tactic.Alias.alias | 1 |
| Std.Data.HashSet.RawDecidableEquiv | 22 | instDecidableEquiv | unsupported: ambiguous notation in a section | 2 |
| Init.Data.Queue | 33 | (unnamed command) | error: 951: unknown universe level | 0 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 37 | proj_diagonal | unsupported: stuck instance: Semiring | 4 |
| Mathlib.Geometry.Convex.Cone.Pointed | 30 | _private.Mathlib.Geometry.Convex.Cone.Pointed.0.«termR≥0» | unsupported: Mathlib.Notation3.notation3 | 3 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 35 | ContainsZero | unsupported: unassigned declaration metavariable | 13 |
| Mathlib.Dynamics.FixedPoints.Defs | 27 | fixedPoints | unsupported: set builder binder predicate | 9 |
| Mathlib.Tactic.CategoryTheory.ToApp | 32 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Analysis.Analytic.Composition | 107 | applyComposition_ones | error: 5386: unsolved metavariable | 0 |
| Mathlib.Util.DelabNonCanonical | 20 | (unnamed command) | unsupported: meta section | 0 |
| Mathlib.Util.Tactic | 17 | (unnamed command) | unsupported: meta section | 0 |
| Lean.Meta.Tactic.Grind.Arith.Linear | 30 | _private.Lean.Meta.Tactic.Grind.Arith.Linear.0.Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1977064142._hygCtx._hyg.2 | unsupported: Lean.Parser.Command.initialize | 1 |
| Mathlib.Logic.Equiv.Basic | 41 | piOptionEquivProd | unsupported: missing structure field or default | 6 |
| Init.Data.Nat.Power2.Basic | 18 | nextPowerOfTwo_dec | unsupported: simp configuration: arith | 13 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 35 | Bundled | unsupported: autoParam structure field | 21 |
| Mathlib.GroupTheory.Congruence.Defs | 60 | AddCon | unsupported: unassigned declaration metavariable | 280 |
| Init.Data.Iterators.Consumers.Monadic.Access | 18 | IterM.IsPlausibleNthOutputStep | unsupported: unavailable field: Std.IterM.IsPlausibleNthOutputStep | 16 |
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
| Lean.Attributes | 20 | AttrM | unsupported: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed | 144 |
| Mathlib.RingTheory.Ideal.Lattice | 38 | Ideal.instIsTwoSidedBot | unsupported: rewrite relation | 1 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 29 | (unnamed command) | error: 653: unknown identifier: α | 0 |
| Init.Omega.LinearCombo | 28 | _private.Init.Omega.LinearCombo.0.Lean.Omega.instAppendString | unsupported: instance priority or scope | 1 |
| Mathlib.LinearAlgebra.Orientation | 49 | Orientation | unsupported: stuck instance: CommSemiring | 0 |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 24 | IntermediateField.coe_isIntegral_iff | unsupported: heartbeat limit | 1 |
| Mathlib.Control.Traversable.Basic | 73 | ApplicativeTransformation | unsupported: unassigned declaration metavariable | 50 |
| Std.Sat.AIG.CachedGates | 50 | mkXorCached | unsupported: stuck instance: Hashable | 3 |
| Mathlib.Combinatorics.Matroid.Closure | 92 | IsFlat | unsupported: unassigned declaration metavariable | 9 |
| Std.Time.Time.HourMarker | 43 | Std.Time.instOrientedOrdHourMarker | error: 0: type mismatch | 1 |
| Init.Data.Array.MinMax | 23 | min | unsupported: Lean.Parser.Term.haveI | 12 |
| Std.Do.SPred.SPred | 41 | Std.Do.SPred.ext_nil_iff | unsupported: ext generator | 1 |
| Mathlib.MeasureTheory.Measure.Continuity | 33 | _root_.Directed.measure_iUnion | unsupported: Lean.Parser.Tactic.replace | 2 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 50 | continuous_mul' | unsupported: Lean.Parser.Term.haveI | 2 |
| Mathlib.Basic.Finite.Prod | 42 | Prod.finite_iff | error: 1083: unsolved metavariable | 2 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 49 | PositiveLinearMap.ofClass | unsupported: inherited field type mismatch | 3 |
| Mathlib.Probability.UniformOn | 52 | uniformOn | unsupported: deriving clause | 36 |
| Lean.Meta.Tactic.BVDecide.Reflect | — | — | no failing command observed | — |
| Mathlib.Order.PropInstances | 20 | Prop.instDistribLattice | error: 0: eliminator argument type mismatch | 4 |
| Mathlib.Data.List.Forall2 | 33 | List.forall₂_iff | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp | 1 |
| Lean.Data.Iterators.Producers | — | — | no failing command observed | — |
| Mathlib.Logic.Function.CompTypeclasses | 64 | comp_apply | error: 1912: unknown identifier: h.comp_eq | 1 |
| Mathlib.Lean.Expr.ExtraRecognizers | 19 | coeTypeSet? | unsupported: Lean.Parser.Term.do | 5 |

Mathlib.Analysis.Analytic.Composition: Separate source-only replay after timeout; no independent weights or verdicts.

## Crashes, timeouts and measurement failures

0 crashes; 1 timeouts (120 s per file, including the reference check); 0 protocol errors; 1 oracle/harness errors. Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison contribute no matches; their built private-module constant counts stay in the denominator.

| Module | Outcome | Diagnostic / stage |
| --- | --- | --- |
| Mathlib.Analysis.Analytic.Composition | timeout | independent comparison |
| Mathlib.LinearAlgebra.Orientation | harness error | Lean oracle failed: /Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib/Mathlib/LinearAlgebra/Orientation.lean:349:63: error: unsolved goals case inl.inr R : Type u_1 inst✝⁶ : Field R inst✝⁵ : LinearOrder R inst✝⁴ : IsStrictOrderedRing R M : Type u_2 i |

## Complete files

Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Init.Grind.Homo.UInt8

## Reached declaration symptoms (separate from root impact)

Only independently confirmed type alarms (a) are included here. These are listed first; then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | confirmed kernel type alarm (a) | 7 | Init.Data.Order.PackageFactories: Std.LinearOrderPackage.casesOn |
| meta | postponed elaboration | 308 | Mathlib.Order.OmegaCompletePartialOrder: postponed elaboration |
| terms | unavailable field | 169 | Mathlib.Tactic.DefEqAbuse: unavailable field: Lean.MessageData.visitTraceNodesM |
| terms | unknown identifier | 146 | Mathlib.Tactic.DefEqAbuse: unknown identifier: findLeafFailures |
| instances | stuck instance | 63 | Mathlib.Order.OmegaCompletePartialOrder: stuck instance: Preorder |
| instances | stuck coercion | 54 | Mathlib.SetTheory.Cardinal.Subfield: stuck coercion: nonconstant |
| inductive | deriving Lean.FromJson | 48 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.FromJson |
| terms | auto-bound implicit local | 44 | Mathlib.CategoryTheory.ConcreteCategory.Bundled: auto-bound implicit local |
| terms | Lean.Parser.Term.do | 37 | Lean.Elab.Recall: Lean.Parser.Term.do |
| olean | runtime: registered term elaborator | 33 | Mathlib.NumberTheory.Padics.PadicVal.Basic: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| olean | runtime: lean_string_contains | 31 | Mathlib.SetTheory.Cardinal.Subfield: runtime macro _aux_Init_NotationExtra___macroRules_termΣ_,__1: lean_string_contains |
| terms | stuck term elaboration | 28 | Mathlib.Order.OmegaCompletePartialOrder: stuck term Lean.Parser.Term.fun at 3111: nonconstant |
| terms | field receiver has no type namespace | 24 | Mathlib.MeasureTheory.Measure.OpenPos: field receiver has no type namespace |
| commands | attribute simps! | 22 | Mathlib.Order.OmegaCompletePartialOrder: attribute simps! |
| parser | unresolved macro-scoped identifier | 17 | Mathlib.Order.OmegaCompletePartialOrder: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2 |
| meta | Lean kernel rejected candidate value | 16 | Init.Data.Order.PackageFactories: Lean kernel rejected candidate value |
| meta | alternate body: dependency outside reference set (oracle guard) | 13 | Std.Time.Date.Unit.Weekday: unavailable local dependency or sorry: _private.Std.Time.Date.Unit.Weekday.0.Std.Time.Weekday.toNat.match_1 |
| meta | unassigned declaration metavariable | 13 | Mathlib.CategoryTheory.ObjectProperty.ContainsZero: unassigned declaration metavariable |
| tactics | rewrite pattern not found | 12 | Mathlib.NumberTheory.Padics.PadicVal.Basic: rewrite pattern not found |
| olean | runtime: invalid module path component | 10 | Mathlib.NumberTheory.Padics.PadicVal.Basic: runtime macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1: invalid module path component |
| olean | runtime: Lean.Parser.Tactic.omega | 9 | Std.Data.DHashMap.Internal.Model: Lean.Parser.Tactic.omega |
| commands | attribute functor_norm | 8 | Mathlib.Control.Basic: attribute functor_norm |
| commands | declaration metadata differs | 8 | Mathlib.Logic.Equiv.Basic: declaration metadata differs |
| tactics | unsolved goals | 8 | Mathlib.Logic.Equiv.Basic: unsolved goals |
| terms | Lean.Parser.Term.unop | 8 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Term.unop |
| commands | attribute norm_cast | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| commands | set_option backward.isDefEq.respectTransparency.types | 6 | Mathlib.FieldTheory.Fixed: set_option backward.isDefEq.respectTransparency.types |
| commands | unknown identifier | 6 | Lean.Attributes: unknown identifier: attributeExtension.getState |
| inductive | deriving Hashable | 6 | Lean.Data.Lsp.LanguageFeatures: deriving Hashable |
| match | type mismatch | 6 | Mathlib.Logic.Equiv.Basic: type mismatch |
| meta | unsolved metavariable | 6 | Mathlib.Tactic.DefEqAbuse: unsolved metavariable |
| inductive | deriving Lean.ToJson | 5 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.ToJson |
| match | equation generation requires the owner's exposure in module mode | 5 | Mathlib.NumberTheory.Padics.PadicVal.Basic: equation generation requires the owner's exposure in module mode |
| inductive | autoParam structure field | 4 | Mathlib.CategoryTheory.ConcreteCategory.Bundled: autoParam structure field |
| meta | heartbeat limit | 4 | Mathlib.FieldTheory.IntermediateField.Algebraic: heartbeat limit |
| olean | Mathlib.Tactic.convert | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| olean | Mathlib.Tactic.splitIfs | 4 | Mathlib.Logic.Equiv.Basic: Mathlib.Tactic.splitIfs |
| tactics | dependent congruence cast | 4 | Mathlib.Logic.Equiv.Basic: dependent congruence cast |
| terms | Lean.Parser.Term.haveI | 4 | Init.Data.Array.MinMax: Lean.Parser.Term.haveI |
| terms | instance priority or scope | 4 | Init.Data.Order.PackageFactories: instance priority or scope |
| commands | attribute export | 3 | Lean.ResolveName: attribute export |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| inductive | parent subobject or unrecognized inherited field | 3 | Mathlib.Order.OmegaCompletePartialOrder: parent subobject or unrecognized inherited field |
| match | nested conditional before matcher | 3 | Std.Data.DHashMap.Internal.Model: nested conditional before matcher |
| tactics | Lean.Parser.Tactic.replace | 3 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.replace |
| tactics | could not assign tactic goal | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: could not assign tactic goal |
| tactics | simp made no progress | 3 | Mathlib.Analysis.Calculus.TangentCone.Basic: simp made no progress |
| terms | Lean.Parser.Term.binop_lazy | 3 | Mathlib.Control.Basic: Lean.Parser.Term.binop_lazy |
| terms | intro rfl | 3 | Init.Data.Nat.Div.Lemmas: intro rfl |
| terms | monad lift or missing coercion | 3 | Lean.Attributes: monad lift or missing coercion |
| commands | attribute cbv_eval | 2 | Init.Data.Array.MinMax: attribute cbv_eval |
| commands | expected unhygienic identifier | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: expected unhygienic identifier |
| commands | local where declarations | 2 | Mathlib.Tactic.DefEqAbuse: local where declarations |
| commands | set_option backward.isDefEq.respectTransparency | 2 | Mathlib.RingTheory.MvPolynomial.Symmetric.Defs: set_option backward.isDefEq.respectTransparency |
| inductive | deriving clause | 2 | Std.Time.Date.Unit.Weekday: deriving clause |
| inductive | unresolved constructor universe | 2 | Lean.Attributes: unresolved constructor universe: Lean.ParametricAttribute.mk |
| match | match_pattern result type | 2 | Mathlib.Data.List.Forall2: match_pattern result type |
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
| tactics | rewrite relation | 2 | Std.Data.DHashMap.Internal.Model: rewrite relation |
| terms | ext generator | 2 | Std.Do.SPred.SPred: ext generator |
| terms | generalizing elimination target | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: generalizing elimination target |
| terms | neither side of equality occurs in the type | 2 | Mathlib.Data.List.Forall2: neither side of equality occurs in the type |
| terms | reflexivity through implicit lambdas | 2 | Init.Data.Nat.Div.Lemmas: reflexivity through implicit lambdas |
| terms | set builder binder predicate | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: set builder binder predicate |
| commands | attribute | 1 | Mathlib.FieldTheory.Fixed: attribute |
| commands | attribute fun_prop | 1 | Mathlib.Order.OmegaCompletePartialOrder: attribute fun_prop |
| commands | attribute wikidata | 1 | Mathlib.Probability.ConditionalProbability: attribute wikidata |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| inductive | inductive elimination target expected | 1 | Mathlib.Logic.Equiv.Basic: inductive elimination target expected |
| inductive | inherited field type mismatch | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: inherited field type mismatch |
| inductive | missing member of inductive block | 1 | Lean.Attributes: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| inductive | missing structure field or default | 1 | Mathlib.Logic.Equiv.Basic: missing structure field or default |
| inductive | nested inductive predicate recursive call | 1 | Mathlib.Data.List.Forall2: nested inductive predicate recursive call |
| match | eliminator argument type mismatch | 1 | Mathlib.Order.PropInstances: eliminator argument type mismatch |
| meta | context change with unassigned metavariables | 1 | Init.Omega.LinearCombo: context change with unassigned metavariables |
| olean | Aesop.Frontend.Parser.aesopTactic | 1 | Mathlib.Order.OmegaCompletePartialOrder: Aesop.Frontend.Parser.aesopTactic |
| olean | Mathlib.Tactic.Contrapose.contrapose | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.Contrapose.contrapose |
| olean | Mathlib.Tactic.filterUpwards | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.filterUpwards |
| olean | Mathlib.Tactic.lift | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.lift |
| olean | Mathlib.Tactic.tacticSimp_rw___ | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.tacticSimp_rw___ |
| olean | runtime: lean_string_isempty | 1 | Lean.Attributes: runtime macro _aux_Init_Data_ToString_Macro___macroRules_termS!__1: lean_string_isempty |
| tactics | Lean.Parser.Tactic.lia | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.lia |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | no goals to be solved | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: no goals to be solved |
| tactics | simp configuration | 1 | Init.Data.Nat.Power2.Basic: simp configuration: arith |
| tactics | simp expression | 1 | Mathlib.Logic.Equiv.Basic: simp expression |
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
| terms | generalized field receiver type | 1 | Mathlib.LinearAlgebra.Matrix.Diagonal: generalized field receiver type |
| terms | in-place definitional hypothesis change | 1 | Mathlib.Data.List.Forall2: in-place definitional hypothesis change |
| terms | indexed rcases | 1 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | instance synthesis failed | 1 | Mathlib.Basic.Finite.Prod: instance synthesis failed |
| terms | invalid numeral | 1 | Mathlib.Basic.Nonempty: invalid numeral |
| terms | missing case requiring contradiction search | 1 | Mathlib.Data.List.Forall2: missing case requiring contradiction search |
| terms | non-Nat literal pattern | 1 | Std.Time.Date.Unit.Weekday: non-Nat literal pattern |
| terms | obtain without a single inferred value | 1 | Mathlib.Topology.Algebra.Order.Field: obtain without a single inferred value |
| terms | overloaded candidate pending synthesis | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: overloaded candidate pending synthesis |
| terms | rcases forward dependencies | 1 | Mathlib.Logic.Equiv.Basic: rcases forward dependencies |
| terms | rcases target type | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: rcases target type |
| terms | sparse catch-all with dependent columns | 1 | Mathlib.Data.List.Forall2: sparse catch-all with dependent columns |

4,487 reference declarations were not reached; 222 were unverified because a comparison did not finish. 35 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 0 / 11 | no | ok | unsupported: command at byte 892; furthest token at byte 1024 |
| Mathlib.Tactic.DefEqAbuse | 22 / 72 | no | ok | unsupported: meta section |
| Mathlib.Order.OmegaCompletePartialOrder | 9 / 263 | no | ok | unsupported: Congr!.congr! |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 0 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 1 / 12 | no | ok | unsupported: command at byte 904; furthest token at byte 2518 |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: postponed elaboration |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 8 / 114 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.HashSet.RawDecidableEquiv | 0 / 2 | no | ok | — |
| Init.Data.Queue | 21 / 30 | no | ok | error: 951: unknown universe level |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 0 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 0 / 142 | no | ok | unsupported: Mathlib.Notation3.notation3 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 0 / 22 | no | ok | unsupported: unavailable field: Function.ContainsZero |
| Mathlib.Dynamics.FixedPoints.Defs | 0 / 9 | no | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 0 / 22 | no | ok | unsupported: meta section |
| Mathlib.Analysis.Analytic.Composition | 0 / 150 | no | timeout | — |
| Mathlib.Util.DelabNonCanonical | 0 / 9 | no | ok | unsupported: meta section |
| Mathlib.Util.Tactic | 1 / 5 | no | ok | unsupported: meta section |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0 / 15 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Mathlib.Logic.Equiv.Basic | 10 / 357 | no | ok | unsupported: postponed elaboration |
| Init.Data.Nat.Power2.Basic | 4 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 0 / 22 | no | ok | error: 1384: unknown or ambiguous attribute target |
| Mathlib.GroupTheory.Congruence.Defs | 36 / 434 | no | ok | error: 2960: unknown or ambiguous documentation target |
| Init.Data.Iterators.Consumers.Monadic.Access | 0 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 22 / 26 | no | ok | unsupported: lambda in generated instance name |
| Lean.ResolveName | 22 / 122 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Time.Date.Unit.Weekday | 43 / 96 | no | ok | unsupported: stuck instance: LE |
| Mathlib.Probability.ConditionalProbability | 0 / 52 | no | ok | unsupported: syntax category noWs |
| Mathlib.Lean.Meta | 0 / 15 | no | ok | unsupported: unconsumed syntax at byte 1436 |
| Mathlib.Basic.Nonempty | 47 / 69 | no | ok | — |
| Mathlib.FieldTheory.Fixed | 8 / 80 | no | ok | unsupported: auto-bound implicit local |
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
| Lean.Data.Lsp.LanguageFeatures | 131 / 1898 | no | ok | unsupported: field receiver has no type namespace |
| Lean.Attributes | 68 / 293 | no | ok | unsupported: Lean.Parser.Term.do |
| Mathlib.RingTheory.Ideal.Lattice | 9 / 19 | no | ok | unsupported: rewrite relation |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 0 / 16 | no | ok | error: 653: unknown identifier: α |
| Init.Omega.LinearCombo | 1 / 81 | no | ok | unsupported: instance priority or scope |
| Mathlib.LinearAlgebra.Orientation | 0 / 72 | no | harness error | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 0 / 35 | no | ok | unsupported: stuck coercion: nonconstant |
| Mathlib.Control.Traversable.Basic | 20 / 74 | no | ok | unsupported: stuck term Lean.Parser.Term.paren at 3671: nonconstant |
| Std.Sat.AIG.CachedGates | 4 / 10 | no | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 0 / 293 | no | ok | error: 4726: unknown or ambiguous attribute target |
| Std.Time.Time.HourMarker | 24 / 43 | no | ok | error: 0: type mismatch |
| Init.Data.Array.MinMax | 0 / 89 | no | ok | — |
| Std.Do.SPred.SPred | 57 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | error: 8762: unknown identifier: measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 38 / 140 | no | ok | unsupported: Mathlib.Meta.FunProp.funPropTacStx |
| Mathlib.Basic.Finite.Prod | 6 / 42 | no | ok | error: 1083: unsolved metavariable |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 15 / 77 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Mathlib.Probability.UniformOn | 0 / 36 | no | ok | unsupported: stuck term term_=_ at 2475: nonconstant |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 9 / 36 | no | ok | — |
| Mathlib.Data.List.Forall2 | 29 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 16 / 20 | no | ok | error: 1912: unknown identifier: h.comp_eq |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | — |

## Reproduce

Frontend base: `73a531ff4b0a98bd51cc7c688c951c706c675ac4`. Lean: Lean (version 4.35.0, arm64-apple-darwin24.6.0, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `500fb65295197605f39519541f1760df491134333cc10057eaef674d19607f52`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 73a531ff4b0a98bd51cc7c688c951c706c675ac4 --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
