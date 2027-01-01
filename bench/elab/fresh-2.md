# Second fresh sample of 100 library files

Modules 101 to 200 of the same draw as [fresh.md](fresh.md). The rules for counting are the same.

| Base | Files | Declarations | Matched | Share | Median per file | Complete files | Wrong types | Files at the memory limit | Crashes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `670a309` | 100 | 6801 | 3726 | 54.8% | 68.3% | 15 | 26 | 1 | 1 |
| `d3cff7d` | 100 | 6801 | 4215 | 62.0% | 79.7% | 23 | 26 | 2 | 1 |

Strict comparison, the same harness, 900 s and 8 GB per file. Drawing the 100 files again from themselves gives a share between 47.9% and 76.3% in 95% of the draws.

## By library, on `d3cff7d`

| Library | Files | Declarations | Matched | Share | Median per file | Complete files | Wrong types | Files at the memory limit | Crashes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 8 | 1221 | 324 | 26.5% | 47.6% | 1 | 18 | 0 | 0 |
| Std | 3 | 2 | 2 | 100.0% | 100.0% | 0 | 0 | 0 | 0 |
| Lean | 13 | 703 | 470 | 66.9% | 97.3% | 5 | 1 | 0 | 1 |
| Mathlib | 76 | 4875 | 3419 | 70.1% | 78.0% | 17 | 7 | 2 | 0 |

## The draw

`full_survey.py plan --sample 400 --seed 811947206` draws 400 modules uniformly from all modules of Init, Std, Lean and Mathlib with source and .olean, without the 80 files of [library.md](library.md) and the six target files. [library-fresh-100.json](library-fresh-100.json) has the first 100, [library-fresh-200.json](library-fresh-200.json) the next 100. No file is in two of these lists.

The files are not unseen. 29 are named somewhere else in this repository, 14 of them only in lists and results of the parser tests; 2 are in `parser_tuned_files.json`, the files that the parser was tuned on. Without these 2, `d3cff7d` matches 4,206 of 6,792 (61.9%) in 98 files; without all 29, 2,249 of 4,101 (54.8%) in 71 files.

## Files that count in a special way

Empty, so they add nothing and never count as complete (4): `Std.Data.Iterators.Lemmas.Consumers.Monadic`, `Init.Grind.Ext`, `Mathlib.RingTheory.Ideal.Quotient.HasFiniteQuotients`, `Std.Data.Iterators.Lemmas.Producers`.

| Module | Outcome | Declarations | Matched |
| --- | --- | --- | --- |
| Lean.Meta.Sym.Arith.Poly | crash | 148 | 0 |
| Mathlib.AlgebraicGeometry.Modules.Sheaf | memory limit | 231 | 0 |
| Mathlib.CategoryTheory.Dialectica.Basic | memory limit | 77 | 0 |

The crash is the out-of-bounds access at runtime/convert_aux.blood:118.

## Declarations with a wrong type

Löb accepted these declarations, but Lean's kernel does not find their type equal to the one that Lean gives the same source. [fresh-types.md](fresh-types.md) shows both types for each.

| Module | Declarations |
| --- | --- |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldlM_iter`<br>`Std.Slice.Internal.foldl_iter`<br>`Std.Slice.foldlM_toArray`<br>`Std.Slice.foldlM_toList`<br>`Std.Slice.foldl_toArray`<br>`Std.Slice.foldl_toList`<br>`Std.Slice.length_toListRev_eq_size`<br>`_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toArray._simp_1_1`<br>`_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toList._simp_1_1`<br>`_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toArray._simp_1_1`<br>`_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toList._simp_1_1` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.foldM_mapWithPostcondition`<br>`Std.Iter.forIn_filterM`<br>`Std.Iter.forIn_filterMapM`<br>`Std.Iter.forIn_filterMapWithPostcondition`<br>`Std.Iter.forIn_filterWithPostcondition`<br>`Std.Iter.forIn_mapM`<br>`Std.Iter.forIn_mapWithPostcondition` |
| Lean.Meta.Injective | `_private.Lean.Meta.Injective.0.Lean.Meta.mkHInjectiveTheoremValue?.match_3` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_4`<br>`_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_5`<br>`_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_6` |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec`<br>`Turing.TM2to1.stmtStRec._f`<br>`Turing.TM2to1.stmtStRec._sunfold`<br>`Turing.TM2to1.stmtStRec._unsafe_rec` |

## Named elsewhere in the repository

| Module | Where |
| --- | --- |
| Init.Control.Lawful.Basic | bench/elab/parser_holdout_data/round4_sample100.jsonl<br>bench/elab/parser_sample_100b.json |
| Init.GrindInstances.Ring.SInt | bench/elab/parser_holdout_data/baseline.jsonl<br>bench/elab/parser_holdout_data/candidate.jsonl<br>bench/elab/parser_holdout_data/round2_checkpoint.jsonl<br>bench/elab/parser_holdout_data/round2_development.jsonl<br>bench/elab/parser_holdout_files.json |
| Lean.Meta.Match.Match | bench/elab/deriving-fresh.json<br>elab/command_decl.blood |
| Lean.Modifiers | bench/elab/speed-bases.json<br>bench/elab/speed-sample.json<br>bench/elab/speed-slower.md<br>bench/elab/speed.json<br>bench/elab/speed.md |
| Mathlib.Algebra.Module.Presentation.Differentials | bench/elab/attr_samples/simps_1.txt<br>bench/elab/mathlib-sample-300.json |
| Mathlib.Algebra.Polynomial.Basic | bench/elab/attr_samples/simps_2.txt |
| Mathlib.Algebra.Star.Conjneg | bench/elab/attr_samples/simps_1.txt<br>bench/elab/parser_holdout_data/round2_development.jsonl |
| Mathlib.AlgebraicGeometry.Modules.Sheaf | bench/elab/attr_samples/elementwise_1.txt |
| Mathlib.AlgebraicTopology.Reedy.Basic | bench/elab/parser_holdout_data/round4_sample100.jsonl<br>bench/elab/parser_sample_100b.json |
| Mathlib.AlgebraicTopology.RelativeCellComplex.Basic | bench/elab/attr_samples/simps_1.txt |
| Mathlib.Basic.SetLike.Basic | bench/elab/parser_holdout_data/baseline.jsonl<br>bench/elab/parser_holdout_data/candidate.jsonl<br>bench/elab/parser_holdout_data/round2_checkpoint.jsonl<br>bench/elab/parser_holdout_data/round2_development.jsonl<br>bench/elab/parser_holdout_data/round2_macros.jsonl<br>bench/elab/parser_holdout_files.json |
| Mathlib.Combinatorics.Enumerative.Bell | bench/elab/mathlib-rejected.json<br>bench/elab/mathlib-rejected.md<br>bench/elab/mathlib-sample-300.json |
| Mathlib.Computability.TuringMachine.StackTuringMachine | bench/elab/parser_holdout_200.json<br>bench/elab/parser_holdout_data/round2_holdout200.jsonl |
| Mathlib.Control.Monad.Cont | bench/elab/parser_holdout_data/baseline.jsonl<br>bench/elab/parser_holdout_data/candidate.jsonl<br>bench/elab/parser_holdout_data/round2_checkpoint.jsonl<br>bench/elab/parser_holdout_data/round2_development.jsonl<br>bench/elab/parser_holdout_files.json |
| Mathlib.Data.Finset.NoncommProd | bench/elab/mathlib-sample-300.json |
| Mathlib.Data.Stream.Init | bench/elab/mathlib-sample-300.json<br>bench/elab/parser_holdout_data/baseline.jsonl<br>bench/elab/parser_holdout_data/candidate.jsonl<br>bench/elab/parser_holdout_data/round2_checkpoint.jsonl<br>bench/elab/parser_holdout_data/round2_development.jsonl<br>bench/elab/parser_holdout_data/round2_holdout200.jsonl<br>bench/elab/parser_holdout_files.json |
| Mathlib.Dynamics.Ergodic.EmpiricalMeasure | bench/elab/parser_holdout_200.json<br>bench/elab/parser_holdout_data/round2_holdout200.jsonl |
| Mathlib.Geometry.Manifold.IsManifold.ExtChartAt | bench/elab/parser_holdout_data/round2_development.jsonl |
| Mathlib.InformationTheory.Coding.UniquelyDecodable | bench/elab/parser_holdout_data/round2_checkpoint.jsonl<br>bench/elab/parser_holdout_data/round2_development.jsonl<br>bench/elab/parser_holdout_data/validation.jsonl<br>bench/elab/parser_holdout_files.json<br>bench/elab/parser_tuned_files.json |
| Mathlib.Order.Monotone.Basic | bench/elab/attr_samples/to_dual_2.txt |
| Mathlib.Probability.Distributions.Binomial | bench/elab/mathlib-sample-300.json |
| Mathlib.Tactic.GCongr.ForwardAttr | bench/elab/parser_full_run.json |
| Mathlib.Tactic.SimpRw | bench/elab/parser_full_run.json<br>bench/elab/tactic_library_results.json<br>bench/elab/tactic_library_sample.json<br>bench/elab/tactic_runtime.json |
| Mathlib.Tactic.Simps.NotationClass | elab/attr_simps_projections.blood |
| Mathlib.Topology.CantorBendixson | bench/elab/parser_holdout_data/round5_sample300.jsonl<br>bench/elab/parser_sample_300.json |
| Mathlib.Topology.Category.TopCat.EpiMono | bench/elab/parser_holdout_data/round5_sample300.jsonl<br>bench/elab/parser_sample_300.json |
| Mathlib.Topology.Sheaves.Over | bench/elab/attr_samples/simps_2.txt |
| Std.Data.Iterators.Lemmas.Producers | bench/elab/parser_holdout_200.json<br>bench/elab/parser_holdout_data/round2_holdout200.jsonl |
| Std.Data.Iterators.Producers.Monadic.Vector | bench/elab/parser_tuned_files.json |

## Files

| Module | Declarations | Matched on `670a309` | Matched on `d3cff7d` | Note |
| --- | --- | --- | --- | --- |
| Init.Control.Lawful.Basic | 81 | 77 | 77 |  |
| Init.Data.Int.Linear | 745 | 51 | 55 |  |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | 192 | 68 | 79 |  |
| Init.Data.List.Nat.Sum | 25 | 25 | 25 | complete |
| Init.Data.Slice.Lemmas | 21 | 10 | 10 |  |
| Init.Data.Sum.Basic | 89 | 51 | 51 |  |
| Init.Grind.Ext | 0 | 0 | 0 | empty |
| Init.GrindInstances.Ring.SInt | 68 | 10 | 27 |  |
| Lean.Elab.PreDefinition.Mutual | 3 | 3 | 3 | complete |
| Lean.Elab.Tactic.Do.Syntax | 11 | 0 | 0 |  |
| Lean.Elab.Tactic.Grind.SimprocDSL | 10 | 10 | 10 | complete |
| Lean.Hygiene | 60 | 59 | 59 |  |
| Lean.Meta.Constructions.SparseCasesOnEq | 12 | 11 | 11 |  |
| Lean.Meta.Injective | 93 | 48 | 48 |  |
| Lean.Meta.Match.Match | 255 | 248 | 248 |  |
| Lean.Meta.Sym.Arith.Poly | 148 | 0 | 0 | crash |
| Lean.Meta.Sym.Simp.Telescope | 4 | 0 | 0 |  |
| Lean.Meta.Tactic.Grind.Injective | 18 | 18 | 18 | complete |
| Lean.Meta.Tactic.Induction | 78 | 62 | 62 |  |
| Lean.Meta.Tactic.Try | 6 | 6 | 6 | complete |
| Lean.Modifiers | 5 | 5 | 5 | complete |
| Mathlib.Algebra.Category.Semigrp.Basic | 383 | 114 | 156 |  |
| Mathlib.Algebra.CharP.Quotient | 8 | 8 | 8 | complete |
| Mathlib.Algebra.ContinuedFractions.TerminatedStable | 15 | 8 | 8 |  |
| Mathlib.Algebra.Group.Action.Prod | 52 | 38 | 52 | complete |
| Mathlib.Algebra.Group.ForwardDiff | 50 | 31 | 47 |  |
| Mathlib.Algebra.Group.Pointwise.Finset.Interval | 22 | 22 | 22 | complete |
| Mathlib.Algebra.GroupWithZero.Prod | 27 | 25 | 27 | complete |
| Mathlib.Algebra.Module.Presentation.Differentials | 27 | 13 | 16 |  |
| Mathlib.Algebra.Module.Torsion.Pi | 1 | 0 | 0 |  |
| Mathlib.Algebra.MvPolynomial.Counit | 13 | 13 | 13 | complete |
| Mathlib.Algebra.Notation.Pi.Basic | 51 | 44 | 48 |  |
| Mathlib.Algebra.Order.Pi | 51 | 20 | 35 |  |
| Mathlib.Algebra.Polynomial.Basic | 395 | 348 | 371 |  |
| Mathlib.Algebra.Regular.ULift | 27 | 16 | 27 | complete |
| Mathlib.Algebra.Ring.Associator | 27 | 20 | 20 |  |
| Mathlib.Algebra.Star.Conjneg | 29 | 28 | 29 | complete |
| Mathlib.AlgebraicGeometry.Cover.Sigma | 28 | 7 | 14 |  |
| Mathlib.AlgebraicGeometry.Group.Abelian | 6 | 1 | 1 |  |
| Mathlib.AlgebraicGeometry.Modules.Sheaf | 231 | 19 | 0 | memory limit |
| Mathlib.AlgebraicGeometry.Sites.Pretopology | 30 | 27 | 27 |  |
| Mathlib.AlgebraicTopology.DoldKan.Faces | 45 | 0 | 0 |  |
| Mathlib.AlgebraicTopology.Quasicategory.StrictSegal | 13 | 0 | 0 |  |
| Mathlib.AlgebraicTopology.Reedy.Basic | 54 | 0 | 0 |  |
| Mathlib.AlgebraicTopology.RelativeCellComplex.Basic | 49 | 41 | 43 |  |
| Mathlib.AlgebraicTopology.SimplicialSet.Dimension | 37 | 36 | 36 |  |
| Mathlib.Analysis.Real.Pi.Irrational | 51 | 19 | 30 |  |
| Mathlib.Analysis.SpecialFunctions.ContinuousFunctionalCalculus.Rpow.Order | 13 | 2 | 2 |  |
| Mathlib.Basic.SetLike.Basic | 89 | 23 | 79 |  |
| Mathlib.CategoryTheory.Dialectica.Basic | 77 | 0 | 0 | memory limit |
| Mathlib.CategoryTheory.Limits.Indization.Products | 3 | 0 | 0 |  |
| Mathlib.CategoryTheory.Limits.Types.PreservesLimit | 25 | 13 | 20 |  |
| Mathlib.CategoryTheory.Localization.OfQuotient | 9 | 0 | 0 |  |
| Mathlib.CategoryTheory.ObjectProperty.SiteLocal | 17 | 14 | 14 |  |
| Mathlib.CategoryTheory.Products.Bifunctor | 5 | 5 | 5 | complete |
| Mathlib.Combinatorics.Enumerative.Bell | 61 | 44 | 44 |  |
| Mathlib.Combinatorics.HalesJewett | 166 | 139 | 144 |  |
| Mathlib.Combinatorics.SetFamily.Shatter | 59 | 46 | 46 |  |
| Mathlib.Computability.TuringMachine.StackTuringMachine | 363 | 194 | 235 |  |
| Mathlib.Control.Monad.Cont | 115 | 110 | 110 |  |
| Mathlib.Data.Finset.NoncommProd | 104 | 47 | 73 |  |
| Mathlib.Data.List.Duplicate | 56 | 47 | 47 |  |
| Mathlib.Data.List.SignVariations | 20 | 17 | 17 |  |
| Mathlib.Data.Set.Equitable | 21 | 20 | 20 |  |
| Mathlib.Data.Stream.Init | 211 | 200 | 203 |  |
| Mathlib.Dynamics.Ergodic.EmpiricalMeasure | 10 | 5 | 5 |  |
| Mathlib.Geometry.Manifold.IsManifold.ExtChartAt | 166 | 114 | 114 |  |
| Mathlib.GroupTheory.FiniteAbelian.Duality | 45 | 17 | 43 |  |
| Mathlib.InformationTheory.Coding.UniquelyDecodable | 7 | 7 | 7 | complete |
| Mathlib.LinearAlgebra.QuadraticForm.Basis | 26 | 24 | 26 | complete |
| Mathlib.MeasureTheory.Function.ConditionalExpectation.Indicator | 7 | 6 | 7 | complete |
| Mathlib.MeasureTheory.Function.Floor | 11 | 11 | 11 | complete |
| Mathlib.MeasureTheory.Function.Holder | 69 | 40 | 47 |  |
| Mathlib.NumberTheory.FLT.MasonStothers | 2 | 1 | 1 |  |
| Mathlib.NumberTheory.SumFourSquares | 15 | 3 | 3 |  |
| Mathlib.Order.Category.FinPartOrd | 73 | 44 | 44 |  |
| Mathlib.Order.Monotone.Basic | 179 | 123 | 176 |  |
| Mathlib.Probability.Distributions.Binomial | 46 | 14 | 15 |  |
| Mathlib.Probability.Kernel.Posterior | 34 | 34 | 34 | complete |
| Mathlib.RingTheory.Ideal.Over | 92 | 67 | 67 |  |
| Mathlib.RingTheory.Ideal.Quotient.HasFiniteQuotients | 0 | 0 | 0 | empty |
| Mathlib.RingTheory.Localization.BaseChange | 97 | 38 | 38 |  |
| Mathlib.RingTheory.OrderOfVanishing.Noetherian | 35 | 32 | 33 |  |
| Mathlib.Tactic.GCongr.ForwardAttr | 25 | 17 | 17 |  |
| Mathlib.Tactic.Measurability.Init | 1 | 0 | 0 |  |
| Mathlib.Tactic.SimpRw | 4 | 1 | 1 |  |
| Mathlib.Tactic.Simps.NotationClass | 40 | 40 | 40 | complete |
| Mathlib.Topology.Algebra.FilterBasis | 151 | 113 | 126 |  |
| Mathlib.Topology.Algebra.Group.Defs | 82 | 51 | 52 |  |
| Mathlib.Topology.CantorBendixson | 27 | 27 | 27 | complete |
| Mathlib.Topology.Category.LightProfinite.Sequence | 24 | 16 | 16 |  |
| Mathlib.Topology.Category.TopCat.EpiMono | 2 | 0 | 2 | complete |
| Mathlib.Topology.JacobsonSpace | 34 | 25 | 25 |  |
| Mathlib.Topology.MetricSpace.IsometricSMul | 199 | 121 | 199 | complete |
| Mathlib.Topology.Sheaves.Over | 55 | 0 | 0 |  |
| Mathlib.Topology.UniformSpace.Equicontinuity | 171 | 152 | 154 |  |
| Mathlib.Topology.UniformSpace.OfCompactT2 | 10 | 0 | 0 |  |
| Std.Data.Iterators.Lemmas.Consumers.Monadic | 0 | 0 | 0 | empty |
| Std.Data.Iterators.Lemmas.Producers | 0 | 0 | 0 | empty |
| Std.Data.Iterators.Producers.Monadic.Vector | 2 | 2 | 2 |  |
