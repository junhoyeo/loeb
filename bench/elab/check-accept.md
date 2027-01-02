# Which files `loeb check` accepts

`loeb check FILE`, the command that users run, as it is shipped (`runtime/aot_build.sh`), on cd0c68c7 and f52946ab
(`wip/new-kernel-rule`). Lean 4.35.0, Mathlib v4.35.0. Accepted means exit status 0 and `checked` in the output.

| Files | Accepted on cd0c68c7 | Accepted on f52946ab |
| --- | --- | --- |
| small | 12 of 13 | 13 of 13 |
| sample | 87 of 180 | 87 of 180 |
| long | 8 of 20 | 8 of 20 |

On f52946ab that is 87 of 180 library files of the sample, 48%: 8 of 13 of Init, 23 of 35 of Lean, 39 of 95 of Mathlib, 17 of 37 of Std. The sample is `library-sample.json` and
`speed-sample.json`, drawn with fixed seeds and a fixed number for each library, so the total is not the share of all files.
The 20 long files were chosen because the internal driver `loeb-elab` completes them: do not add them to it. The 13 small files are examples and tests.

The two commits differ in one file, `speed/SharedName.lean`, which cd0c68c7 rejects and f52946ab accepts.

A file of Mathlib is checked with `--old -D autoImplicit=false -D maxSynthPendingDepth=3`: `loeb check` does not read
lakefile.lean, and without `--old` it does not take the `.olean` files of Mathlib's cache as up to date.

## Wrong rejections

14 files of the sample end with exit status 1 on f52946ab, and Lean accepts every one of them with the same options:

| File | Line | Message |
| --- | --- | --- |
| Mathlib.Data.List.Forall2 | 138 | incomplete compiled result: Unknown constant … |
| Mathlib.FieldTheory.Fixed | 390 | wildcard alternative with variables |
| Mathlib.GroupTheory.Nilpotent | 197 | function expected |
| Mathlib.LinearAlgebra.Orientation | 219 | could not assign tactic goal |
| Mathlib.LinearAlgebra.SymplecticGroup | 310 | simp made no progress |
| Mathlib.RepresentationTheory.FiniteIndex | 125 | unsolved goals |
| Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence | 140 | unsolved goals |
| Mathlib.RingTheory.IntegralClosure.GoingDown | 63 | type mismatch after simplification |
| Mathlib.RingTheory.UniqueFactorizationDomain.Kaplansky | 94 | type mismatch when assigning motive |
| Mathlib.Topology.Algebra.Group.GroupTopology | 175 | type mismatch |
| Std.Sat.AIG.Lemmas | 127 | no match or conditional to split |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Carry | 61 | simp made no progress |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Clz | 54 | simp made no progress |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | 61 | application conclusion does not unify with target |

## The first reason that stops a file

A check ends at the first failure, so a file can have more than one reason. Exit status 1 is a rejection, 3 is "not
supported yet". The counts are files. "Other files" are the small and the long ones. Made with

    python3 bench/elab/speed_check.py try --loeb LOEB --mathlib MATHLIB --out DIR
    python3 bench/elab/speed_check.py reasons --before OLD_DIR --out DIR

| Reason | Exit | Sample cd0c68c7 | Sample f52946ab | Other files cd0c68c7 | Other files f52946ab | Example |
| --- | --- | --- | --- | --- | --- | --- |
| **Wrong rejection:** simp made no progress | 1 | 3 | 3 | 0 | 0 | Mathlib.LinearAlgebra.SymplecticGroup:310 |
| **Wrong rejection:** unsolved goals | 1 | 2 | 2 | 0 | 0 | Mathlib.RepresentationTheory.FiniteIndex:125 |
| **Wrong rejection:** application conclusion does not unify with target | 1 | 1 | 1 | 0 | 0 | Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:61 |
| **Wrong rejection:** could not assign tactic goal | 1 | 1 | 1 | 0 | 0 | Mathlib.LinearAlgebra.Orientation:219 |
| **Wrong rejection:** function expected | 1 | 1 | 1 | 0 | 0 | Mathlib.GroupTheory.Nilpotent:197 |
| **Wrong rejection:** incomplete compiled result: Unknown constant … | 1 | 1 | 1 | 0 | 0 | Mathlib.Data.List.Forall2:138 |
| **Wrong rejection:** no match or conditional to split | 1 | 1 | 1 | 0 | 0 | Std.Sat.AIG.Lemmas:127 |
| **Wrong rejection:** type mismatch | 1 | 1 | 1 | 0 | 0 | Mathlib.Topology.Algebra.Group.GroupTopology:175 |
| **Wrong rejection:** type mismatch after simplification | 1 | 1 | 1 | 0 | 0 | Mathlib.RingTheory.IntegralClosure.GoingDown:63 |
| **Wrong rejection:** type mismatch when assigning motive | 1 | 1 | 1 | 0 | 0 | Mathlib.RingTheory.UniqueFactorizationDomain.Kaplansky:94 |
| **Wrong rejection:** wildcard alternative with variables | 1 | 1 | 1 | 0 | 0 | Mathlib.FieldTheory.Fixed:390 |
| **Wrong rejection:** the kernel and the report disagree about String.utf8EncodeChar.fun_cases_unfolding in String.utf8EncodeChar_ne_nil | 1 | 0 | 0 | 1 | 0 | SharedName.lean:2 |
| registration of linter option | 3 | 13 | 13 | 7 | 7 | Init.Data.Iterators.Consumers.Monadic.Access:11 |
| meta section | 3 | 8 | 8 | 1 | 1 | Mathlib.Lean.Elab.Tactic.Basic:13 |
| compiled result has wrong type | 3 | 5 | 5 | 0 | 0 | Mathlib.Algebra.Homology.ShortComplex.SnakeLemma:56 |
| validation of attribute grind | 3 | 5 | 5 | 0 | 0 | Init.Data.Array.MinMax:81 |
| validation of attribute norm_cast | 3 | 4 | 4 | 0 | 0 | Mathlib.Data.Matrix.Diagonal:130 |
| kernel admission of unsafe implementation | 3 | 3 | 3 | 1 | 1 | Lean.Attributes:445 |
| heartbeat limit | 3 | 3 | 3 | 0 | 0 | Mathlib.Analysis.Analytic.Composition:239 |
| validation of attribute gcongr | 3 | 3 | 3 | 0 | 0 | Mathlib.Algebra.Group.Subgroup.Map:85 |
| validation of attribute extern | 3 | 2 | 2 | 2 | 2 | Lean.LoadDynlib:27 |
| validation of attribute fun_prop | 3 | 2 | 2 | 1 | 1 | Mathlib.Geometry.Convex.ConvexSpace.Topology:46 |
| file runtime timeout | 3 | 2 | 2 | 0 | 0 | Lean.Data.Lsp.LanguageFeatures:470 |
| initialize inside another command | 3 | 2 | 2 | 0 | 0 | Lean.Environment:76 |
| meta declaration | 3 | 2 | 2 | 0 | 0 | Mathlib.Probability.ConditionalProbability:93 |
| simproc | 3 | 2 | 2 | 0 | 0 | Std.Sat.CNF.Relabel:35 |
| validation of attribute aesop | 3 | 2 | 2 | 0 | 0 | Mathlib.Algebra.Order.Module.PositiveLinearMap:131 |
| validation of attribute functor_norm | 3 | 2 | 2 | 0 | 0 | Mathlib.Control.Basic:28 |
| validation of attribute nontriviality | 3 | 2 | 2 | 0 | 0 | Mathlib.Dynamics.Ergodic.MeasurePreserving:67 |
| Lean.Linter.command_Register_linter_set_:=_ | 3 | 1 | 1 | 0 | 0 | Mathlib.Init:83 |
| Lean.Parser.Command.deprecated_module | 3 | 1 | 1 | 0 | 0 | Mathlib.Combinatorics.SimpleGraph.EdgeLabeling:5 |
| Lean.Parser.Command.registerErrorExplanationStx | 3 | 1 | 1 | 0 | 0 | Lean.ErrorExplanation:103 |
| Lean.Parser.Term.noindex | 3 | 1 | 1 | 0 | 0 | Mathlib.Data.Nat.Cast.Order.Ring:33 |
| Lean.setLibrarySuggestionsCmd | 3 | 1 | 1 | 0 | 0 | Lean.LibrarySuggestions.Default:26 |
| attribute builtin_command_elab | 3 | 1 | 1 | 0 | 0 | Lean.Elab.Recall:33 |
| attribute builtin_init | 3 | 1 | 1 | 0 | 0 | Lean.Class:177 |
| attribute compactness | 3 | 1 | 1 | 0 | 0 | Mathlib.Topology.Order.Compact:56 |
| auto parameter without declaration context | 3 | 1 | 1 | 0 | 0 | Std.Data.DTreeMap.Raw.Slice:20 |
| batch attribute effects | 3 | 1 | 1 | 0 | 0 | Mathlib.Analysis.RCLike.Basic:87 |
| calc final-step extension or coercion | 3 | 1 | 1 | 0 | 0 | Mathlib.InformationTheory.Coding.KraftMcMillan:66 |
| delaborator of notation3 | 3 | 1 | 1 | 0 | 0 | Mathlib.Geometry.Convex.Cone.Pointed:30 |
| eliminator universes | 3 | 1 | 1 | 0 | 0 | Std.Data.Iterators.Lemmas.Combinators.DropWhile:37 |
| file runtime: declaration mismatch | 3 | 1 | 1 | 0 | 0 | Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:199 |
| scoped or local attribute | 3 | 1 | 1 | 0 | 0 | Mathlib.AlgebraicGeometry.Group.Affine:45 |
| validation of attribute notation_class | 3 | 1 | 1 | 0 | 0 | Mathlib.Basic.FunLike.Basic:136 |
| validation of attribute refl | 3 | 1 | 1 | 0 | 0 | Mathlib.MeasureTheory.VectorMeasure.Relations:66 |

## The files

| File | cd0c68c7 | f52946ab |
| --- | --- | --- |
| Tactic.lean | accepted | accepted |
| Term.lean | accepted | accepted |
| Apply.lean | accepted | accepted |
| Dependencies.lean | accepted | accepted |
| Explicit.lean | accepted | accepted |
| Implicit.lean | accepted | accepted |
| ImplicitBinder.lean | accepted | accepted |
| Let.lean | accepted | accepted |
| SharedName.lean | the kernel and the report disagree about String.utf8EncodeChar.fun_cases_unfolding in String.utf8EncodeChar_ne_nil, line 2 | accepted |
| Omega.lean | accepted | accepted |
| Grind.lean | accepted | accepted |
| Simp.lean | accepted | accepted |
| Decide.lean | accepted | accepted |
| Init.Data.Array.MinMax | validation of attribute grind, line 81 | validation of attribute grind, line 81 |
| Init.Data.Iterators.Consumers.Monadic.Access | registration of linter option, line 11 | registration of linter option, line 11 |
| Init.Data.Nat.Control | registration of linter option, line 14 | registration of linter option, line 14 |
| Init.Data.Nat.Div.Lemmas | accepted | accepted |
| Init.Data.Nat.Power2.Basic | accepted | accepted |
| Init.Data.Order.PackageFactories | accepted | accepted |
| Init.Data.Queue | accepted | accepted |
| Init.Data.Range.Polymorphic.Stream | accepted | accepted |
| Init.Data.String.Hashable | accepted | accepted |
| Init.Grind.Homo.Int8 | validation of attribute grind, line 20 | validation of attribute grind, line 20 |
| Init.Grind.Homo.UInt8 | validation of attribute grind, line 20 | validation of attribute grind, line 20 |
| Init.Hints | accepted | accepted |
| Init.Omega.LinearCombo | accepted | accepted |
| Lean.Attributes | kernel admission of unsafe implementation, line 445 | kernel admission of unsafe implementation, line 445 |
| Lean.AutoDecl | accepted | accepted |
| Lean.AuxRecursor | accepted | accepted |
| Lean.Class | attribute builtin_init, line 177 | attribute builtin_init, line 177 |
| Lean.Compiler.LCNF.Renaming | accepted | accepted |
| Lean.Compiler.LCNF.Simp.Config | accepted | accepted |
| Lean.Data.Iterators.Producers | accepted | accepted |
| Lean.Data.Lsp.LanguageFeatures | file runtime timeout, line 470 | file runtime timeout, line 470 |
| Lean.Data.Trie | accepted | accepted |
| Lean.Declaration | accepted | accepted |
| Lean.DocString | registration of linter option, line 18 | registration of linter option, line 18 |
| Lean.Elab.Recall | attribute builtin_command_elab, line 33 | attribute builtin_command_elab, line 33 |
| Lean.Environment | initialize inside another command, line 76 | initialize inside another command, line 76 |
| Lean.ErrorExplanation | Lean.Parser.Command.registerErrorExplanationStx, line 103 | Lean.Parser.Command.registerErrorExplanationStx, line 103 |
| Lean.HeadIndex | accepted | accepted |
| Lean.ImportingFlag | kernel admission of unsafe implementation, line 18 | kernel admission of unsafe implementation, line 18 |
| Lean.InternalExceptionId | accepted | accepted |
| Lean.Language.Util | accepted | accepted |
| Lean.LibrarySuggestions.Default | Lean.setLibrarySuggestionsCmd, line 26 | Lean.setLibrarySuggestionsCmd, line 26 |
| Lean.LoadDynlib | validation of attribute extern, line 27 | validation of attribute extern, line 27 |
| Lean.Meta.Tactic.BVDecide.Reflect | accepted | accepted |
| Lean.Meta.Tactic.Grind.Arith.Linear | accepted | accepted |
| Lean.Meta.Tactic.Grind.Order | accepted | accepted |
| Lean.Meta.Tactic.Grind.VarRename | accepted | accepted |
| Lean.Modifiers | accepted | accepted |
| Lean.Namespace | accepted | accepted |
| Lean.OriginalConstKind | accepted | accepted |
| Lean.ParserCompiler.Attribute | kernel admission of unsafe implementation, line 51 | kernel admission of unsafe implementation, line 51 |
| Lean.PrettyPrinter.Delaborator | accepted | accepted |
| Lean.PrivateName | accepted | accepted |
| Lean.ProjFns | accepted | accepted |
| Lean.ResolveName | initialize inside another command, line 105 | initialize inside another command, line 105 |
| Lean.SubExpr | accepted | accepted |
| Lean.ToLevel | accepted | accepted |
| Lean.Util.CollectLevelParams | accepted | accepted |
| Mathlib.Algebra.Group.Subgroup.Map | validation of attribute gcongr, line 85 | validation of attribute gcongr, line 85 |
| Mathlib.Algebra.Group.WithOne.Map | accepted | accepted |
| Mathlib.Algebra.Homology.ShortComplex.SnakeLemma | compiled result has wrong type, line 56 | compiled result has wrong type, line 56 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | validation of attribute aesop, line 131 | validation of attribute aesop, line 131 |
| Mathlib.AlgebraicGeometry.Group.Affine | scoped or local attribute, line 45 | scoped or local attribute, line 45 |
| Mathlib.AlgebraicTopology.DoldKan.Degeneracies | compiled result has wrong type, line 42 | compiled result has wrong type, line 42 |
| Mathlib.AlgebraicTopology.SimplicialSet.Homology.Relative | compiled result has wrong type, line 42 | compiled result has wrong type, line 42 |
| Mathlib.Analysis.Analytic.Composition | heartbeat limit, line 239 | heartbeat limit, line 239 |
| Mathlib.Analysis.Calculus.TangentCone.Basic | validation of attribute gcongr, line 31 | validation of attribute gcongr, line 31 |
| Mathlib.Analysis.RCLike.Basic | batch attribute effects, line 87 | batch attribute effects, line 87 |
| Mathlib.Basic.Finite.Prod | accepted | accepted |
| Mathlib.Basic.FunLike.Basic | validation of attribute notation_class, line 136 | validation of attribute notation_class, line 136 |
| Mathlib.Basic.Nonempty | accepted | accepted |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | accepted | accepted |
| Mathlib.CategoryTheory.MorphismProperty.Quotient | compiled result has wrong type, line 29 | compiled result has wrong type, line 29 |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | accepted | accepted |
| Mathlib.Combinatorics.Matroid.Closure | validation of attribute aesop, line 98 | validation of attribute aesop, line 98 |
| Mathlib.Combinatorics.SimpleGraph.EdgeLabeling | Lean.Parser.Command.deprecated_module, line 5 | Lean.Parser.Command.deprecated_module, line 5 |
| Mathlib.Computability.DFA | accepted | accepted |
| Mathlib.Computability.RE | accepted | accepted |
| Mathlib.Condensed.Light.Explicit | compiled result has wrong type, line 35 | compiled result has wrong type, line 35 |
| Mathlib.Control.Basic | validation of attribute functor_norm, line 28 | validation of attribute functor_norm, line 28 |
| Mathlib.Control.Lawful | accepted | accepted |
| Mathlib.Control.Traversable.Basic | validation of attribute functor_norm, line 128 | validation of attribute functor_norm, line 128 |
| Mathlib.Control.ULiftable | accepted | accepted |
| Mathlib.Data.List.Forall2 | incomplete compiled result: Unknown constant …, line 138 | incomplete compiled result: Unknown constant …, line 138 |
| Mathlib.Data.Matrix.Diagonal | validation of attribute norm_cast, line 130 | validation of attribute norm_cast, line 130 |
| Mathlib.Data.Nat.Cast.Order.Ring | Lean.Parser.Term.noindex, line 33 | Lean.Parser.Term.noindex, line 33 |
| Mathlib.Data.Rat.BigOperators | validation of attribute norm_cast, line 24 | validation of attribute norm_cast, line 24 |
| Mathlib.Deprecated.Aliases | accepted | accepted |
| Mathlib.Dynamics.Ergodic.AddCircle | accepted | accepted |
| Mathlib.Dynamics.Ergodic.MeasurePreserving | validation of attribute nontriviality, line 67 | validation of attribute nontriviality, line 67 |
| Mathlib.Dynamics.FixedPoints.Defs | accepted | accepted |
| Mathlib.FieldTheory.Fixed | wildcard alternative with variables, line 390 | wildcard alternative with variables, line 390 |
| Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra | accepted | accepted |
| Mathlib.FieldTheory.IntermediateField.Algebraic | accepted | accepted |
| Mathlib.FieldTheory.Perfect | accepted | accepted |
| Mathlib.Geometry.Convex.Cone.Pointed | delaborator of notation3, line 30 | delaborator of notation3, line 30 |
| Mathlib.Geometry.Convex.ConvexSpace.Topology | validation of attribute fun_prop, line 46 | validation of attribute fun_prop, line 46 |
| Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear | accepted | accepted |
| Mathlib.GroupTheory.Congruence.Defs | validation of attribute norm_cast, line 336 | validation of attribute norm_cast, line 336 |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | accepted | accepted |
| Mathlib.GroupTheory.Nilpotent | function expected, line 197 | function expected, line 197 |
| Mathlib.InformationTheory.Coding.KraftMcMillan | calc final-step extension or coercion, line 66 | calc final-step extension or coercion, line 66 |
| Mathlib.InformationTheory.KullbackLeibler.ChainRule | accepted | accepted |
| Mathlib.Init | Lean.Linter.command_Register_linter_set_:=_, line 83 | Lean.Linter.command_Register_linter_set_:=_, line 83 |
| Mathlib.Lean.Elab.Tactic.Basic | meta section, line 13 | meta section, line 13 |
| Mathlib.Lean.Expr.ExtraRecognizers | accepted | accepted |
| Mathlib.Lean.Meta | accepted | accepted |
| Mathlib.Lean.Meta.RefinedDiscrTree | accepted | accepted |
| Mathlib.LinearAlgebra.ExteriorAlgebra.Basic | file runtime: declaration mismatch, line 199 | file runtime: declaration mismatch, line 199 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | accepted | accepted |
| Mathlib.LinearAlgebra.Orientation | could not assign tactic goal, line 219 | could not assign tactic goal, line 219 |
| Mathlib.LinearAlgebra.SymplecticGroup | simp made no progress, line 310 | simp made no progress, line 310 |
| Mathlib.Logic.Equiv.Basic | validation of attribute grind, line 141 | validation of attribute grind, line 141 |
| Mathlib.Logic.Function.CompTypeclasses | accepted | accepted |
| Mathlib.Logic.Function.Const | accepted | accepted |
| Mathlib.MeasureTheory.Integral.Prod | validation of attribute fun_prop, line 291 | validation of attribute fun_prop, line 291 |
| Mathlib.MeasureTheory.Measure.Continuity | accepted | accepted |
| Mathlib.MeasureTheory.Measure.OpenPos | accepted | accepted |
| Mathlib.MeasureTheory.VectorMeasure.Relations | validation of attribute refl, line 66 | validation of attribute refl, line 66 |
| Mathlib.ModelTheory.Algebra.Field.CharP | accepted | accepted |
| Mathlib.NumberTheory.NumberField.Ideal.Asymptotics | heartbeat limit, line 75 | heartbeat limit, line 75 |
| Mathlib.NumberTheory.Padics.PadicVal.Basic | validation of attribute norm_cast, line 178 | validation of attribute norm_cast, line 178 |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | accepted | accepted |
| Mathlib.NumberTheory.Transcendental.Liouville.Residual | accepted | accepted |
| Mathlib.Order.Interval.Set.Disjoint | accepted | accepted |
| Mathlib.Order.Monotone.Odd | accepted | accepted |
| Mathlib.Order.OmegaCompletePartialOrder | validation of attribute gcongr, line 136 | validation of attribute gcongr, line 136 |
| Mathlib.Order.PropInstances | validation of attribute nontriviality, line 95 | validation of attribute nontriviality, line 95 |
| Mathlib.Probability.ConditionalProbability | meta declaration, line 93 | meta declaration, line 93 |
| Mathlib.Probability.Distributions.Gaussian.Fernique | heartbeat limit, line 99 | heartbeat limit, line 99 |
| Mathlib.Probability.Kernel.SetIntegral | accepted | accepted |
| Mathlib.Probability.UniformOn | accepted | accepted |
| Mathlib.RepresentationTheory.FiniteIndex | unsolved goals, line 125 | unsolved goals, line 125 |
| Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence | unsolved goals, line 140 | unsolved goals, line 140 |
| Mathlib.RingTheory.Ideal.Lattice | accepted | accepted |
| Mathlib.RingTheory.IntegralClosure.GoingDown | type mismatch after simplification, line 63 | type mismatch after simplification, line 63 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | accepted | accepted |
| Mathlib.RingTheory.UniqueFactorizationDomain.Kaplansky | type mismatch when assigning motive, line 94 | type mismatch when assigning motive, line 94 |
| Mathlib.SetTheory.Cardinal.EventuallyConst | accepted | accepted |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | accepted | accepted |
| Mathlib.SetTheory.Cardinal.Subfield | file runtime timeout, line 74 | file runtime timeout, line 74 |
| Mathlib.Tactic.CategoryTheory.ToApp | meta section, line 32 | meta section, line 32 |
| Mathlib.Tactic.DefEqAbuse | meta section, line 53 | meta section, line 53 |
| Mathlib.Tactic.Polynomial.Core | meta section, line 26 | meta section, line 26 |
| Mathlib.Testing.Plausible.Functions | meta section, line 53 | meta section, line 53 |
| Mathlib.Testing.Plausible.Sampleable | meta declaration, line 31 | meta declaration, line 31 |
| Mathlib.Topology.Algebra.Group.GroupTopology | type mismatch, line 175 | type mismatch, line 175 |
| Mathlib.Topology.Algebra.Order.Field | accepted | accepted |
| Mathlib.Topology.Order.Compact | attribute compactness, line 56 | attribute compactness, line 56 |
| Mathlib.Util.CodeActions | accepted | accepted |
| Mathlib.Util.DelabNonCanonical | meta section, line 20 | meta section, line 20 |
| Mathlib.Util.Tactic | meta section, line 17 | meta section, line 17 |
| Mathlib.Util.WithWeakNamespace | meta section, line 16 | meta section, line 16 |
| Std.Async.ContextAsync | accepted | accepted |
| Std.Async.UDP | accepted | accepted |
| Std.Data.DHashMap.Internal.Model | registration of linter option, line 30 | registration of linter option, line 30 |
| Std.Data.DTreeMap.Iterator | accepted | accepted |
| Std.Data.DTreeMap.Raw.Slice | auto parameter without declaration context, line 20 | auto parameter without declaration context, line 20 |
| Std.Data.HashSet.RawDecidableEquiv | accepted | accepted |
| Std.Data.Iterators.Lemmas.Combinators.DropWhile | eliminator universes, line 37 | eliminator universes, line 37 |
| Std.Data.TreeSet.Raw | accepted | accepted |
| Std.Do.Internal | accepted | accepted |
| Std.Do.SPred | registration of linter option, line 15 | registration of linter option, line 15 |
| Std.Do.SPred.SPred | registration of linter option, line 15 | registration of linter option, line 15 |
| Std.Http.Internal.IndexMultiMap | registration of linter option, line 27 | registration of linter option, line 27 |
| Std.Http.Protocol.H1.Message | registration of linter option, line 27 | registration of linter option, line 27 |
| Std.Internal.ForIn.Basic | accepted | accepted |
| Std.Internal.ForIn.Lemmas | validation of attribute grind, line 47 | validation of attribute grind, line 47 |
| Std.Net | accepted | accepted |
| Std.Net.Addr | validation of attribute extern, line 105 | validation of attribute extern, line 105 |
| Std.Sat.AIG.CachedGates | accepted | accepted |
| Std.Sat.AIG.Lemmas | no match or conditional to split, line 127 | no match or conditional to split, line 127 |
| Std.Sat.CNF.Relabel | simproc, line 35 | simproc, line 35 |
| Std.Sync.Basic | accepted | accepted |
| Std.Sync.CancellationToken | accepted | accepted |
| Std.Sync.StreamMap | accepted | accepted |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Carry | simp made no progress, line 61 | simp made no progress, line 61 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Clz | simp made no progress, line 54 | simp made no progress, line 54 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | accepted | accepted |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod | application conclusion does not unify with target, line 61 | application conclusion does not unify with target, line 61 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | accepted | accepted |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | accepted | accepted |
| Std.Tactic.BVDecide.LRAT.Internal.Delete | simproc, line 22 | simproc, line 22 |
| Std.Time | accepted | accepted |
| Std.Time.Date.Unit.Weekday | registration of linter option, line 17 | registration of linter option, line 17 |
| Std.Time.Time.Basic | accepted | accepted |
| Std.Time.Time.HourMarker | registration of linter option, line 17 | registration of linter option, line 17 |
| Std.WP.Assertion | registration of linter option, line 16 | registration of linter option, line 16 |
| Std.WP.Basic | registration of linter option, line 14 | registration of linter option, line 14 |
| Std.WP.Monad.Conjunctive | registration of linter option, line 14 | registration of linter option, line 14 |
| Std.Data.TreeSet.Basic | registration of linter option, line 26 | registration of linter option, line 26 |
| Init.MetaTypes | accepted | accepted |
| Init.Prelude | registration of linter option, line 11 | registration of linter option, line 11 |
| Lean.Compiler.LCNF.JoinPoints | accepted | accepted |
| Init.Data.SInt.Basic | registration of linter option, line 14 | registration of linter option, line 14 |
| Lean.Server.ProtocolOverview | accepted | accepted |
| Init.Data.Iterators.Combinators.Monadic.FilterMap | accepted | accepted |
| Init.Data.Float.Float | validation of attribute extern, line 43 | validation of attribute extern, line 43 |
| Lean.Elab.PreDefinition.PartialFixpoint.Induction | accepted | accepted |
| Std.Time.Format.Modifier | registration of linter option, line 24 | registration of linter option, line 24 |
| Init.Data.UInt.Basic | registration of linter option, line 15 | registration of linter option, line 15 |
| Std.Data.ExtTreeSet.Basic | registration of linter option, line 26 | registration of linter option, line 26 |
| Std.Http.Protocol.H1.Parser | registration of linter option, line 23 | registration of linter option, line 23 |
| Lean.Elab.Parallel | accepted | accepted |
| Lean.Compiler.LCNF.Simp.ConstantFold | kernel admission of unsafe implementation, line 647 | kernel admission of unsafe implementation, line 647 |
| Init.Data.Float.Float32 | validation of attribute extern, line 43 | validation of attribute extern, line 43 |
| Mathlib.Tactic.CategoryTheory.Coherence.Datatypes | meta section, line 39 | meta section, line 39 |
| Mathlib.Algebra.Ring.InjSurj | accepted | accepted |
| Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv | validation of attribute fun_prop, line 49 | validation of attribute fun_prop, line 49 |
| Mathlib.Topology.Order.LocalExtr | accepted | accepted |
