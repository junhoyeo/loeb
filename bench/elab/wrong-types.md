# Declarations with a wrong type

Löb accepted these declarations, but Lean's kernel does not find their type equal to the type that Lean gives the same source. Written by `wrong_types.py` from the records of the surveys.

**26 declarations in 5 of 97 sampled files on commit d3cff7d9 have a type that differs from Lean's; 22 of them only in the order of their universe parameters; 3 more files have no verdict.** All 57 that any recorded run ever found are below; 26 were still wrong when their file was last measured.

## What was measured

| Commit | Sample | Files with a verdict | Files without | Wrong types |
| --- | --- | --- | --- | --- |
| `d3cff7d9` | fresh 2 | 97 | 3 | 26 |
| `42c04a9f` | fresh 1 | 98 | 2 | 0 |
| `28f0bd3f` | frozen 80 | 80 | 0 | 0 |
| `670a3098` | fresh 1 | 98 | 2 | 3 |
| `670a3098` | fresh 2 | 98 | 2 | 26 |
| `670a3098` | frozen 80 | 80 | 0 | 1 |
| `9c3d5c1a` | frozen 80 | 80 | 0 | 1 |
| `a3366291` | frozen 80 | 80 | 0 | 1 |
| `a4558115` | frozen 80 | 80 | 0 | 1 |
| `558a3d94` | frozen 80 | 80 | 0 | 1 |
| `64d1d83d` | frozen 80 | 80 | 0 | 9 |
| `2afdd84e` | frozen 80 | 80 | 0 | 9 |
| `86ec84a6` | frozen 80 | 80 | 0 | 9 |
| `34252cff` | frozen 80 | 80 | 0 | 9 |
| `f6ccda4d` | frozen 80 | 80 | 0 | 10 |
| `b15ed548` | frozen 80 | 80 | 0 | 7 |
| `70e3a886` | frozen 80 | 80 | 0 | 7 |
| `3df90fce` | frozen 80 | 80 | 0 | 7 |
| `12cbd7b6` | frozen 80 | 80 | 0 | 8 |
| `926c454a` | frozen 80 | 80 | 0 | 8 |

## Still wrong

| Module | Declaration | Difference | Sample | Owner | Last measured |
| --- | --- | --- | --- | --- | --- |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.foldM_mapWithPostcondition` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterM` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterMapM` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterMapWithPostcondition` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterWithPostcondition` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_mapM` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_mapWithPostcondition` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldlM_iter` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldl_iter` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldlM_toArray` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldlM_toList` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldl_toArray` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldl_toList` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `Std.Slice.length_toListRev_eq_size` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toArray._simp_1_1` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toList._simp_1_1` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toArray._simp_1_1` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toList._simp_1_1` | order of universe parameters | fresh 2 | do | `d3cff7d9` |
| Lean.Meta.Injective | `_private.Lean.Meta.Injective.0.Lean.Meta.mkHInjectiveTheoremValue?.match_3` | another type | fresh 2 | match | `d3cff7d9` |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec` | order of universe parameters | fresh 2 | inductive | `d3cff7d9` |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._f` | order of universe parameters | fresh 2 | inductive | `d3cff7d9` |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._sunfold` | order of universe parameters | fresh 2 | inductive | `d3cff7d9` |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._unsafe_rec` | order of universe parameters | fresh 2 | inductive | `d3cff7d9` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_4` | another type | fresh 2 | terms | `d3cff7d9` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_5` | another type | fresh 2 | terms | `d3cff7d9` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_6` | another type | fresh 2 | terms | `d3cff7d9` |

## Right when last measured

| Module | Declaration | Difference | Sample | Owner | Last measured |
| --- | --- | --- | --- | --- | --- |
| Init.Data.Nat.Control | `_private.Init.Data.Nat.Control.0.Nat.forM._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_2` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_3` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.CategoryTheory.FiberedCategory.Cartesian | `CategoryTheory.Functor.IsCartesian.domainUniqueUpToIso._proof_2` | not compared | fresh 1 | commands? | `42c04a9f` |
| Mathlib.FieldTheory.IntermediateField.Algebraic | `Subalgebra.IsAlgebraic.toIntermediateField._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Lean.Expr.ExtraRecognizers | `_private.Mathlib.Lean.Expr.ExtraRecognizers.0.Lean.Expr.coeTypeSet?._sparseCasesOn_1` | not compared | frozen 80 | open | `28f0bd3f` |
| Mathlib.LinearAlgebra.Multilinear.Basic | `MultilinearMap.compLinearMapₗ._proof_1` | not compared | fresh 1 | commands? | `42c04a9f` |
| Mathlib.LinearAlgebra.Multilinear.Basic | `MultilinearMap.compLinearMapₗ._proof_2` | not compared | fresh 1 | commands? | `42c04a9f` |
| Mathlib.LinearAlgebra.Orientation | `IsEmpty.oriented._proof_3` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_2` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_3` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_4` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_5` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSigmaSubtype._proof_4` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_2` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_3` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Order.OmegaCompletePartialOrder | `OmegaCompletePartialOrder.ContinuousHom.id_comp` | not compared | frozen 80 | open | `28f0bd3f` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_2` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_3` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.consₘ.eq_1` | not compared | frozen 80 | open | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.containsₘ.eq_1` | not compared | frozen 80 | open | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.eraseₘaux.eq_1` | not compared | frozen 80 | open | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.get?ₘ.eq_1` | not compared | frozen 80 | open | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.getKey?ₘ.eq_1` | not compared | frozen 80 | open | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ._proof_1` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ._proof_2` | not compared | frozen 80 | commands? | `28f0bd3f` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ.eq_1` | not compared | frozen 80 | open | `28f0bd3f` |

- "Order of universe parameters": the statement is Lean's, only the list of its universe parameters is ordered differently, so explicit universes `foo.{u, v}` mean something else.
- "Another type": the types still differ after the universe parameters are matched by position.
- "Not compared": the run is older than this column, and no later comparison covers the declaration.
- Runs that did not record the kind take it from a later comparison with `type_diff.py` on `f6e29561`.
- An owner with a question mark is a guess from the name or kind; the others are assigned.
