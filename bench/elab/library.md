# Strict library survey

**473 / 6,979 declarations matched (6.8%); 3 / 80 files matched completely.** No recovery or reference parser boundaries. The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. Empty modules do not earn a complete-file pass.

| Group | Files | Lean constants | Matched | Share | Complete files | Wrong types |
| --- | --- | --- | --- | --- | --- | --- |
| Init | 13 | 663 | 57 | 8.6% | 3 | 7 |
| Std | 12 | 593 | 69 | 11.6% | 0 | 4 |
| Lean | 10 | 2387 | 183 | 7.7% | 0 | 10 |
| Mathlib | 45 | 3336 | 164 | 4.9% | 0 | 48 |
| Init + Std | 25 | 1256 | 126 | 10.0% | 3 | 11 |
| All | 80 | 6979 | 473 | 6.8% | 3 | 69 |

Frozen discovery seed: 270031; 25 Init/Std, 10 Lean and 45 Mathlib modules from 23 Mathlib top-level folders. Sampling requires source plus a local built module. The six targets and previously catalogued benchmark/parser samples were excluded. Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. This public list is a regression set once used for engineering; the final check uses an independent private draw.

Named verdict totals: same term: 285; same term, other binder names: 188; same term, other let nondep flags: 0; same term, other binder names and let nondep flags: 0; same type and the kernel accepts the value: 17; different type: 69; unsupported: 853; error: 158; not reached: 5,337.

## Wrong types (highest priority)

| Module | Declaration |
| --- | --- |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.inj |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.injEq |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.noConfusion |
| Mathlib.Order.OmegaCompletePartialOrder | OmegaCompletePartialOrder.Chain.mk.sizeOf_spec |
| Init.Data.Queue | Std.Queue.dequeue? |
| Init.Data.Queue | Std.Queue.enqueue |
| Init.Data.Queue | Std.Queue.enqueueAll |
| Init.Data.Queue | Std.Queue.isEmpty |
| Init.Data.Queue | Std.Queue.toArray |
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
| Init.Data.Order.PackageFactories | Std.PreorderPackage.mk._flat_ctor |
| Init.Data.Order.PackageFactories | Std.PreorderPackage.mk.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentHighlightKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.DocumentHighlightKind.noConfusionType |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.FoldingRangeKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.FoldingRangeKind.noConfusionType |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.InlayHintKind.noConfusionType |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SignatureHelpTriggerKind.noConfusion |
| Lean.Data.Lsp.LanguageFeatures | Lean.Lsp.SignatureHelpTriggerKind.noConfusionType |
| Lean.Attributes | Lean.AttributeApplicationTime.noConfusion |
| Lean.Attributes | Lean.AttributeApplicationTime.noConfusionType |
| Std.Time.Time.HourMarker | Std.Time.HourMarker.noConfusion |
| Std.Time.Time.HourMarker | Std.Time.HourMarker.noConfusionType |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | PositiveLinearMap.mk._flat_ctor |

## Crashes, timeouts and measurement failures

0 crashes; 0 timeouts (120 s per file, including the reference check); 0 protocol errors; 1 oracle/harness errors. Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison contribute no matches; their built private-module constant counts stay in the denominator.

| Module | Outcome | Diagnostic / stage |
| --- | --- | --- |
| Mathlib.LinearAlgebra.Orientation | harness error | Lean oracle failed: /Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib/Mathlib/LinearAlgebra/Orientation.lean:349:63: error: unsolved goals case inl.inr R : Type u_1 inst✝⁶ : Field R inst✝⁵ : LinearOrder R inst✝⁴ : IsStrictOrderedRing R M : Type u_2 i |

## Complete files

Init.Grind.Homo.Int8, Init.Data.Range.Polymorphic.Stream, Init.Grind.Homo.UInt8

## Engineering work list

Every named declaration failure is assigned once. Wrong kernel types are listed first regardless of frequency, then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. Unreached constants and unattributed file-level stops are not charged to guessed causes.

| Owner | Cause | Declarations | Example module / emitted reason |
| --- | --- | --- | --- |
| meta | different kernel type (investigate first divergence) | 69 | Mathlib.Order.OmegaCompletePartialOrder: different type |
| meta | postponed elaboration | 275 | Mathlib.Order.OmegaCompletePartialOrder: postponed elaboration |
| terms | unknown identifier | 103 | Mathlib.SetTheory.Cardinal.SchroederBernstein: unknown identifier: min_injective |
| terms | inherited or unresolved field | 64 | Mathlib.Order.OmegaCompletePartialOrder: inherited or unresolved field |
| instances | stuck instance | 52 | Mathlib.Order.OmegaCompletePartialOrder: stuck instance: Preorder |
| inductive | deriving Lean.FromJson | 48 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.FromJson |
| parser | unresolved macro-scoped identifier | 33 | Mathlib.Order.OmegaCompletePartialOrder: unresolved macro-scoped identifier: ContinuousHom._@.Mathlib.Order.OmegaCompletePartialOrder._hyg.2 |
| terms | auto-bound implicit local | 30 | Mathlib.CategoryTheory.ConcreteCategory.Bundled: auto-bound implicit local |
| terms | stuck term elaboration | 27 | Mathlib.Order.OmegaCompletePartialOrder: stuck term Lean.Parser.Term.fun at 3111: nonconstant |
| instances | stuck coercion | 21 | Mathlib.SetTheory.Cardinal.Subfield: stuck coercion: nonconstant |
| olean | runtime: non-quotation macro action | 21 | Mathlib.SetTheory.Cardinal.Subfield: non-quotation macro action |
| terms | field receiver has no type namespace | 21 | Mathlib.Tactic.DefEqAbuse: field receiver has no type namespace |
| commands | attribute simps! | 18 | Mathlib.Order.OmegaCompletePartialOrder: attribute simps! |
| meta | alternate body: dependency outside reference set (oracle guard) | 16 | Std.Time.Date.Unit.Weekday: unavailable local dependency or sorry: _private.Std.Time.Date.Unit.Weekday.0.Std.Time.Weekday.toNat.match_1 |
| terms | Lean.Parser.Term.do | 12 | Mathlib.Tactic.DefEqAbuse: Lean.Parser.Term.do |
| olean | registered term elaborator: FBinopElab.elabBinOp | 10 | Mathlib.Basic.Finite.Prod: registered term elaborator: FBinopElab.elabBinOp |
| tactics | could not assign tactic goal | 10 | Mathlib.NumberTheory.Padics.PadicVal.Basic: could not assign tactic goal |
| tactics | rewrite pattern not found | 10 | Mathlib.NumberTheory.Padics.PadicVal.Basic: rewrite pattern not found |
| parser | imported macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1 | 9 | Mathlib.NumberTheory.Padics.PadicVal.Basic: imported macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigsum_1 |
| commands | attribute functor_norm | 8 | Mathlib.Control.Basic: attribute functor_norm |
| meta | unassigned declaration metavariable | 8 | Mathlib.CategoryTheory.ObjectProperty.ContainsZero: unassigned declaration metavariable |
| terms | Lean.Parser.Term.unop | 8 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Term.unop |
| commands | attribute norm_cast | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: attribute norm_cast |
| tactics | Lean.Parser.Tactic.open | 7 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.open |
| terms | Lean.Parser.Term.letrec | 7 | Lean.ResolveName: Lean.Parser.Term.letrec |
| terms | open structural functional | 7 | Mathlib.Control.Basic: open structural functional |
| commands | set_option backward.isDefEq.respectTransparency.types | 6 | Mathlib.FieldTheory.Fixed: set_option backward.isDefEq.respectTransparency.types |
| inductive | deriving Hashable | 6 | Lean.Data.Lsp.LanguageFeatures: deriving Hashable |
| tactics | simp rule syntax | 6 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simp rule syntax |
| commands | declaration metadata differs | 5 | Mathlib.Logic.Equiv.Basic: declaration metadata differs |
| inductive | deriving Lean.ToJson | 5 | Lean.Data.Lsp.LanguageFeatures: deriving Lean.ToJson |
| match | type mismatch | 5 | Mathlib.Logic.Equiv.Basic: type mismatch |
| match | unmatched named argument | 5 | Mathlib.GroupTheory.Congruence.Defs: unmatched named argument |
| olean | runtime: simproc: reduceCtorEq | 5 | Mathlib.Topology.Algebra.Order.Field: simproc: reduceCtorEq |
| terms | Lean.Parser.Term.letMVar | 5 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Term.letMVar |
| inductive | constructor pattern arguments or result type | 4 | Mathlib.Data.List.Forall2: constructor pattern arguments or result type |
| match | equation generation requires the owner's exposure in module mode | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: equation generation requires the owner's exposure in module mode |
| meta | unsolved metavariable | 4 | Mathlib.Analysis.Analytic.Composition: unsolved metavariable |
| olean | Mathlib.Tactic.convert | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.convert |
| olean | registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx | 4 | Mathlib.NumberTheory.Padics.PadicVal.Basic: registered term elaborator: Mathlib.Meta.elabFinsetBuilderIxx |
| terms | monad lift or missing coercion | 4 | Std.Do.SPred.SPred: monad lift or missing coercion |
| commands | attribute mono | 3 | Mathlib.Order.OmegaCompletePartialOrder: attribute mono |
| olean | registered term elaborator: Filter.elabEventuallyEq | 3 | Mathlib.MeasureTheory.Measure.OpenPos: registered term elaborator: Filter.elabEventuallyEq |
| tactics | Lean.Parser.Tactic.classical | 3 | Mathlib.SetTheory.Cardinal.SchroederBernstein: Lean.Parser.Tactic.classical |
| tactics | Lean.Parser.Tactic.replace | 3 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.replace |
| tactics | simp conditional or quantified rule | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simp conditional or quantified rule |
| terms | parent subobject or unrecognized inherited field | 3 | Mathlib.Order.OmegaCompletePartialOrder: parent subobject or unrecognized inherited field |
| terms | too many alternative parameters | 3 | Mathlib.NumberTheory.Padics.PadicVal.Basic: too many alternative parameters |
| commands | set_option backward.isDefEq.respectTransparency | 2 | Mathlib.Analysis.Analytic.Composition: set_option backward.isDefEq.respectTransparency |
| inductive | deriving clause | 2 | Std.Time.Date.Unit.Weekday: deriving clause |
| inductive | inductive universe constraint | 2 | Mathlib.Tactic.DefEqAbuse: inductive universe constraint |
| match | match_pattern result type | 2 | Mathlib.Data.List.Forall2: match_pattern result type |
| olean | Mathlib.Tactic.GCongr.gcongr | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.GCongr.gcongr |
| olean | imported macro Batteries.Tactic._aux_Batteries_Tactic_Init___macroRules_Batteries_Tactic_byContra_1 | 2 | Mathlib.NumberTheory.Padics.PadicVal.Basic: imported macro Batteries.Tactic._aux_Batteries_Tactic_Init___macroRules_Batteries_Tactic_byContra_1 |
| parser | overloaded name or field notation | 2 | Mathlib.Logic.Equiv.Basic: overloaded name or field notation |
| tactics | Lean.Parser.Tactic.simpAll | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: Lean.Parser.Tactic.simpAll |
| tactics | simp application head | 2 | Mathlib.Order.PropInstances: simp application head |
| tactics | simp of open metavariable | 2 | Mathlib.Analysis.Analytic.Composition: simp of open metavariable |
| terms | dependent congruence cast | 2 | Mathlib.Logic.Equiv.Basic: dependent congruence cast |
| terms | expected unhygienic identifier | 2 | Mathlib.Analysis.Calculus.TangentCone.Basic: expected unhygienic identifier |
| terms | generalizing elimination target | 2 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate: generalizing elimination target |
| terms | intro rfl | 2 | Init.Data.Nat.Div.Lemmas: intro rfl |
| terms | open term in declaration evidence | 2 | Std.Sat.AIG.CachedGates: open term in declaration evidence |
| terms | reflexivity through implicit lambdas | 2 | Init.Data.Nat.Div.Lemmas: reflexivity through implicit lambdas |
| terms | set builder binder predicate | 2 | Mathlib.SetTheory.Cardinal.SchroederBernstein: set builder binder predicate |
| terms | show without from | 2 | Mathlib.Logic.Equiv.Basic: show without from |
| commands | attribute export | 1 | Lean.ResolveName: attribute export |
| commands | attribute fun_prop | 1 | Mathlib.Order.OmegaCompletePartialOrder: attribute fun_prop |
| commands | attribute specialize | 1 | Init.Data.Queue: attribute specialize |
| commands | attribute wikidata | 1 | Mathlib.Probability.ConditionalProbability: attribute wikidata |
| commands | local Lean.Parser.Command.attribute | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology: local Lean.Parser.Command.attribute |
| inductive | missing member of inductive block | 1 | Lean.Attributes: missing member of inductive block: _private.Init.System.Promise.0.IO.PromisePointed |
| inductive | missing structure field or default | 1 | Mathlib.Logic.Equiv.Basic: missing structure field or default |
| inductive | structure field equations, where or private declaration | 1 | Mathlib.Order.OmegaCompletePartialOrder: structure field equations, where or private declaration |
| instances | type class instance expected | 1 | Mathlib.CategoryTheory.ConcreteCategory.Bundled: type class instance expected |
| match | discriminant type reduction | 1 | Mathlib.Data.List.Forall2: discriminant type reduction |
| match | inherited field type mismatch | 1 | Mathlib.Algebra.Order.Module.PositiveLinearMap: inherited field type mismatch |
| meta | context change with unassigned metavariables | 1 | Init.Omega.LinearCombo: context change with unassigned metavariables |
| meta | heartbeat limit | 1 | Mathlib.FieldTheory.IntermediateField.Algebraic: heartbeat limit |
| olean | Mathlib.Tactic.Contrapose.contrapose | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: Mathlib.Tactic.Contrapose.contrapose |
| olean | Mathlib.Tactic.filterUpwards | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.filterUpwards |
| olean | Mathlib.Tactic.lift | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.lift |
| olean | Mathlib.Tactic.setTactic | 1 | Mathlib.Topology.Algebra.Order.Field: Mathlib.Tactic.setTactic |
| olean | Mathlib.Tactic.tacticSimp_rw___ | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Mathlib.Tactic.tacticSimp_rw___ |
| olean | imported macro Mathlib.Tactic._aux_Mathlib_Tactic_NthRewrite___macroRules_Mathlib_Tactic_tacticNth_rw______1 | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: imported macro Mathlib.Tactic._aux_Mathlib_Tactic_NthRewrite___macroRules_Mathlib_Tactic_tacticNth_rw______1 |
| olean | registered term elaborator: Mathlib.Meta.elabFinsetBuilderSetOf | 1 | Mathlib.Combinatorics.Matroid.Closure: registered term elaborator: Mathlib.Meta.elabFinsetBuilderSetOf |
| olean | registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr | 1 | Mathlib.Data.List.Forall2: registered term elaborator: Mathlib.Tactic.TermCongr.elabTermCongr |
| olean | runtime: Lean.Parser.Tactic.grind | 1 | Mathlib.Logic.Equiv.Basic: Lean.Parser.Tactic.grind |
| olean | runtime: Lean.Parser.Tactic.omega | 1 | Init.Data.Nat.Div.Lemmas: Lean.Parser.Tactic.omega |
| olean | runtime: simproc: Nat.reduceAdd | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: simproc: Nat.reduceAdd |
| olean | runtime: simproc: Nat.reduceLT | 1 | Init.Data.Nat.Div.Lemmas: simproc: Nat.reduceLT |
| parser | ambiguous notation in a section | 1 | Std.Data.HashSet.RawDecidableEquiv: ambiguous notation in a section |
| parser | imported macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigprod_1 | 1 | Mathlib.Analysis.Analytic.Composition: imported macro BigOperators._aux_Mathlib_Algebra_BigOperators_Group_Finset_Defs___macroRules_BigOperators_bigprod_1 |
| tactics | Lean.Parser.Tactic.rotateRight | 1 | Init.Data.Nat.Power2.Basic: Lean.Parser.Tactic.rotateRight |
| tactics | Lean.Parser.Tactic.rwa | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.Parser.Tactic.rwa |
| tactics | Lean.Parser.Tactic.solveByElim | 1 | Mathlib.Data.List.Forall2: Lean.Parser.Tactic.solveByElim |
| tactics | explicit simp definition | 1 | Mathlib.Data.List.Forall2: explicit simp definition |
| tactics | unsolved goals | 1 | Mathlib.Analysis.Calculus.TangentCone.Basic: unsolved goals |
| terms | Lean.Parser.Term.panic | 1 | Std.Time.Date.Unit.Weekday: Lean.Parser.Term.panic |
| terms | Lean.modCast | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: Lean.modCast |
| terms | auto parameter without declaration context | 1 | Mathlib.Dynamics.Ergodic.MeasurePreserving: auto parameter without declaration context |
| terms | blocked inherited field assignment | 1 | Mathlib.Order.PropInstances: blocked inherited field assignment |
| terms | choice | 1 | Init.Data.Queue: choice |
| terms | contradiction search for empty types and disequalities | 1 | Init.Data.Nat.Div.Lemmas: contradiction search for empty types and disequalities |
| terms | custom eliminator target order | 1 | Init.Data.Nat.Div.Lemmas: custom eliminator target order |
| terms | dotted identifier via alias | 1 | Mathlib.Topology.Algebra.Order.Field: dotted identifier via alias |
| terms | elimination alternative syntax | 1 | Mathlib.Data.List.Forall2: elimination alternative syntax |
| terms | ext generator | 1 | Std.Do.SPred.SPred: ext generator |
| terms | indexed rcases | 1 | Mathlib.Data.List.Forall2: indexed rcases |
| terms | instance priority or scope | 1 | Init.Data.Order.PackageFactories: instance priority or scope |
| terms | invalid numeral | 1 | Mathlib.Basic.Nonempty: invalid numeral |
| terms | local where declarations | 1 | Init.Data.Nat.Power2.Basic: local where declarations |
| terms | non-Nat literal pattern | 1 | Std.Time.Date.Unit.Weekday: non-Nat literal pattern |
| terms | obtain without a single inferred value | 1 | Mathlib.Topology.Algebra.Order.Field: obtain without a single inferred value |
| terms | overloaded candidate pending synthesis | 1 | Mathlib.NumberTheory.Padics.PadicVal.Basic: overloaded candidate pending synthesis |
| terms | rcases forward dependencies | 1 | Mathlib.Logic.Equiv.Basic: rcases forward dependencies |

5,337 reference declarations were not reached; 72 were unverified because a comparison did not finish. 17 alternative bodies were independently accepted but did not match.

## Module outcomes

| Module | Matched / constants | Complete | Outcome | First unmatched command (if any) |
| --- | --- | --- | --- | --- |
| Lean.Elab.Recall | 0 / 11 | no | ok | unsupported: unconsumed syntax at byte 677 |
| Mathlib.Tactic.DefEqAbuse | 0 / 72 | no | ok | unsupported: meta section |
| Mathlib.Order.OmegaCompletePartialOrder | 9 / 263 | no | ok | error: 2432: too many alternative parameters |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 0 / 20 | no | ok | — |
| Lean.Compiler.LCNF.Renaming | 1 / 12 | no | ok | unsupported: command at byte 904 |
| Mathlib.SetTheory.Cardinal.Subfield | 0 / 20 | no | ok | unsupported: postponed elaboration |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | 6 / 114 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.HashSet.RawDecidableEquiv | 0 / 2 | no | ok | — |
| Init.Data.Queue | 20 / 30 | no | ok | error: 951: unknown universe level |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 0 / 8 | no | ok | — |
| Mathlib.Geometry.Convex.Cone.Pointed | 0 / 142 | no | ok | unsupported: command at byte 858 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 0 / 22 | no | ok | unsupported: inherited or unresolved field |
| Mathlib.Dynamics.FixedPoints.Defs | 0 / 9 | no | ok | — |
| Mathlib.Tactic.CategoryTheory.ToApp | 0 / 22 | no | ok | unsupported: meta section |
| Mathlib.Analysis.Analytic.Composition | 0 / 150 | no | ok | unsupported: unconsumed syntax at byte 40063 |
| Mathlib.Util.DelabNonCanonical | 0 / 9 | no | ok | unsupported: meta section |
| Mathlib.Util.Tactic | 1 / 5 | no | ok | unsupported: meta section |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0 / 15 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Mathlib.Logic.Equiv.Basic | 3 / 357 | no | ok | unsupported: postponed elaboration |
| Init.Data.Nat.Power2.Basic | 2 / 20 | no | ok | — |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 0 / 22 | no | ok | unsupported: attribute coe |
| Mathlib.GroupTheory.Congruence.Defs | 0 / 434 | no | ok | error: 2960: unknown or ambiguous documentation target |
| Init.Data.Iterators.Consumers.Monadic.Access | 0 / 31 | no | ok | — |
| Lean.Meta.Tactic.Grind.VarRename | 22 / 26 | no | ok | unsupported: lambda in generated instance name |
| Lean.ResolveName | 22 / 122 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Time.Date.Unit.Weekday | 43 / 96 | no | ok | unsupported: set_option linter.all |
| Mathlib.Probability.ConditionalProbability | 0 / 52 | no | ok | unsupported: syntax category noWs |
| Mathlib.Lean.Meta | 0 / 15 | no | ok | unsupported: unconsumed syntax at byte 791 |
| Mathlib.Basic.Nonempty | 19 / 69 | no | ok | unexpected declaration |
| Mathlib.FieldTheory.Fixed | 0 / 80 | no | ok | unsupported: stuck instance: DivisionRing |
| Init.Data.Order.PackageFactories | 16 / 280 | no | ok | unsupported: command at byte 1653 |
| Mathlib.Topology.Algebra.Order.Field | 0 / 50 | no | ok | unsupported: postponed elaboration |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | 0 / 50 | no | ok | unsupported: postponed elaboration |
| Mathlib.Data.Rat.BigOperators | 0 / 8 | no | ok | — |
| Mathlib.MeasureTheory.Measure.OpenPos | 0 / 53 | no | ok | error: 1197: unknown identifier: IsOpenPosMeasure |
| Mathlib.Algebra.Group.WithOne.Map | 8 / 26 | no | ok | error: 0: type mismatch |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 1 / 98 | no | ok | unsupported: postponed elaboration |
| Std.WP.Assertion | 0 / 35 | no | ok | unsupported: scoped or local attribute |
| Mathlib.Analysis.Calculus.TangentCone.Basic | 2 / 56 | no | ok | unsupported: Batteries.Tactic.Alias.aliasLR |
| Init.Grind.Homo.Int8 | 1 / 1 | yes | ok | — |
| Std.Data.DHashMap.Internal.Model | 0 / 251 | no | ok | unsupported: command at byte 1645 |
| Mathlib.Control.Basic | 1 / 62 | no | ok | unsupported: attribute functor_norm |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 0 / 10 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Std.Data.TreeSet.Raw | 0 / 0 | no | ok | — |
| Init.Data.Nat.Div.Lemmas | 5 / 68 | no | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0 / 5 | no | ok | unsupported: command at byte 648 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | 0 / 14 | no | ok | unsupported: scoped or local attribute |
| Init.Data.Range.Polymorphic.Stream | 9 / 9 | yes | ok | — |
| Lean.Meta.Tactic.Grind.Order | 0 / 10 | no | ok | unsupported: Lean.Parser.Command.initialize |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 0 / 8 | no | ok | error: 506: unknown identifier: α |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 0 / 10 | no | ok | — |
| Init.Hints | 0 / 1 | no | ok | unsupported: imported macro Lean._aux_Init_NotationExtra___macroRules_Lean_command__Unif_hint____Where_\|_-⊢___1 |
| Init.Data.String.Hashable | 0 / 9 | no | ok | unsupported: deriving Hashable |
| Init.Grind.Homo.UInt8 | 3 / 3 | yes | ok | — |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 0 / 34 | no | ok | error: 501: unknown identifier: α |
| Init.Data.Nat.Control | 0 / 41 | no | ok | — |
| Lean.Data.Lsp.LanguageFeatures | 117 / 1898 | no | ok | unsupported: field receiver has no type namespace |
| Lean.Attributes | 21 / 293 | no | ok | unsupported: Lean.Parser.Term.do |
| Mathlib.RingTheory.Ideal.Lattice | 6 / 19 | no | ok | unsupported: instance name with parent projection |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 0 / 16 | no | ok | error: 653: unknown identifier: α |
| Init.Omega.LinearCombo | 1 / 81 | no | ok | unsupported: instance priority or scope |
| Mathlib.LinearAlgebra.Orientation | 0 / 72 | no | harness error | — |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 0 / 35 | no | ok | unsupported: command at byte 2227 |
| Mathlib.Control.Traversable.Basic | 20 / 74 | no | ok | unsupported: stuck term Lean.Parser.Term.paren at 3671: nonconstant |
| Std.Sat.AIG.CachedGates | 2 / 10 | no | ok | — |
| Mathlib.Combinatorics.Matroid.Closure | 0 / 293 | no | ok | error: 4726: unknown or ambiguous attribute target |
| Std.Time.Time.HourMarker | 22 / 43 | no | ok | unsupported: set_option linter.all |
| Init.Data.Array.MinMax | 0 / 89 | no | ok | unsupported: command at byte 464 |
| Std.Do.SPred.SPred | 2 / 93 | no | ok | — |
| Mathlib.MeasureTheory.Measure.Continuity | 0 / 24 | no | ok | error: 8762: unknown identifier: measure_iInter_of_ae_monotone |
| Mathlib.Topology.Algebra.Group.GroupTopology | 32 / 140 | no | ok | unsupported: command at byte 1468 |
| Mathlib.Basic.Finite.Prod | 4 / 42 | no | ok | error: 0: could not assign tactic goal |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 15 / 77 | no | ok | unsupported: Batteries.Tactic.Alias.alias |
| Mathlib.Probability.UniformOn | 0 / 36 | no | ok | unsupported: stuck term term_=_ at 2475: nonconstant |
| Lean.Meta.Tactic.BVDecide.Reflect | 0 / 0 | no | ok | — |
| Mathlib.Order.PropInstances | 7 / 36 | no | ok | unsupported: instance name with parent projection |
| Mathlib.Data.List.Forall2 | 14 / 141 | no | ok | unsupported: Mathlib.Tactic.MkIff.mkIffOfInductiveProp |
| Lean.Data.Iterators.Producers | 0 / 0 | no | ok | — |
| Mathlib.Logic.Function.CompTypeclasses | 16 / 20 | no | ok | error: 1750: unknown identifier: h.id |
| Mathlib.Lean.Expr.ExtraRecognizers | 0 / 5 | no | ok | unsupported: unconsumed syntax at byte 618 |

## Reproduce

Frontend base: `41fb32a4aed04914132a4bc115710bdb7cf56852`. Lean: Lean (version 4.35.0, arm64-apple-darwin24.6.0, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). Mathlib: `56a005855ea17e0b0958f73ec801ae140b0a1679`. Frontend SHA-256: `8c0cd5fc3545c21e83ef93a77b2f056ee0351f4bbd42a657e94ae9a2bc4bb778`. Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. Only compact per-module records are retained; proof terms and command streams are temporary. Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o /tmp/loeb-elab-library
nice python3 bench/elab/library.py --base 41fb32a4aed04914132a4bc115710bdb7cf56852 --loeb-elab /tmp/loeb-elab-library --mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md
```
