# Declarations with a wrong type

Löb accepted these declarations, but Lean's kernel does not find their type equal to the type that Lean gives the same source. Written by `wrong_types.py` from the records of the surveys.

**22 declarations in 4 of 16 sampled files on commit 254aeef4 have a type that differs from Lean's; 18 of them only in the order of their universe parameters; 4 more that had one on an earlier commit are no longer produced (failed or rejected).** All 57 that any recorded run ever found are below. When their file was last measured: 22 still another type, 4 no longer produced, 31 identical.

## What was measured

| Commit | Sample | Files with a verdict | Files without | Wrong types | Earlier ones no longer produced |
| --- | --- | --- | --- | --- | --- |
| `254aeef4` | files that ever had one | 16 | 0 | 22 | 4 |
| `d3cff7d9` | fresh 2 | 97 | 3 | 26 | 0 |
| `42c04a9f` | fresh 1 | 98 | 2 | 0 | 0 |
| `28f0bd3f` | frozen 80 | 80 | 0 | 0 | 1 |
| `670a3098` | fresh 1 | 98 | 2 | 3 | 0 |
| `670a3098` | fresh 2 | 98 | 2 | 26 | 0 |
| `670a3098` | frozen 80 | 80 | 0 | 1 | 1 |
| `9c3d5c1a` | frozen 80 | 80 | 0 | 1 | 1 |
| `a3366291` | frozen 80 | 80 | 0 | 1 | 1 |
| `a4558115` | frozen 80 | 80 | 0 | 1 | 1 |
| `558a3d94` | frozen 80 | 80 | 0 | 1 | 1 |
| `64d1d83d` | frozen 80 | 80 | 0 | 9 | 1 |
| `2afdd84e` | frozen 80 | 80 | 0 | 9 | 1 |
| `86ec84a6` | frozen 80 | 80 | 0 | 9 | 1 |
| `34252cff` | frozen 80 | 80 | 0 | 9 | 2 |
| `f6ccda4d` | frozen 80 | 80 | 0 | 10 | 2 |
| `b15ed548` | frozen 80 | 80 | 0 | 7 | 0 |
| `70e3a886` | frozen 80 | 80 | 0 | 7 | 0 |
| `3df90fce` | frozen 80 | 80 | 0 | 7 | 0 |
| `12cbd7b6` | frozen 80 | 80 | 0 | 8 | 4 |
| `926c454a` | frozen 80 | 80 | 0 | 8 | 20 |

## Still another type

| Module | Declaration | Difference | Sample | Owner | Last measured |
| --- | --- | --- | --- | --- | --- |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.foldM_mapWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterM` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterMapM` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterMapWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_mapM` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_mapWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldlM_iter` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldl_iter` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldlM_toArray` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldlM_toList` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldl_toArray` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldl_toList` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `Std.Slice.length_toListRev_eq_size` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toArray._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toList._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toArray._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toList._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `254aeef4` |
| Lean.Meta.Injective | `_private.Lean.Meta.Injective.0.Lean.Meta.mkHInjectiveTheoremValue?.match_3` | another type | files that ever had one, fresh 2 | match | `254aeef4` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_4` | another type | files that ever had one, fresh 2 | terms | `254aeef4` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_5` | another type | files that ever had one, fresh 2 | terms | `254aeef4` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_6` | another type | files that ever had one, fresh 2 | terms | `254aeef4` |

## No longer produced

The command fails, the kernel rejects it, or it is not reached. This is not a fix.

| Module | Declaration | Difference | Sample | Owner | Last measured | Now |
| --- | --- | --- | --- | --- | --- | --- |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec` | order of universe parameters | fresh 2 | inductive | `254aeef4` | error: kernel rejected Turing.TM2to1.stmtStRec._sunfold: Error.TypeMismatch |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._f` | order of universe parameters | fresh 2 | inductive | `254aeef4` | not reached |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._sunfold` | order of universe parameters | fresh 2 | inductive | `254aeef4` | not reached |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._unsafe_rec` | order of universe parameters | fresh 2 | inductive | `254aeef4` | not reached |

## Identical to Lean's now

| Module | Declaration | Difference | Sample | Owner | Last measured |
| --- | --- | --- | --- | --- | --- |
| Init.Data.Nat.Control | `_private.Init.Data.Nat.Control.0.Nat.forM._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_2` | not compared | frozen 80 | commands? | `254aeef4` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_3` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.CategoryTheory.FiberedCategory.Cartesian | `CategoryTheory.Functor.IsCartesian.domainUniqueUpToIso._proof_2` | not compared | fresh 1 | commands? | `254aeef4` |
| Mathlib.FieldTheory.IntermediateField.Algebraic | `Subalgebra.IsAlgebraic.toIntermediateField._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Lean.Expr.ExtraRecognizers | `_private.Mathlib.Lean.Expr.ExtraRecognizers.0.Lean.Expr.coeTypeSet?._sparseCasesOn_1` | not compared | frozen 80 | open | `254aeef4` |
| Mathlib.LinearAlgebra.Multilinear.Basic | `MultilinearMap.compLinearMapₗ._proof_1` | not compared | fresh 1 | commands? | `254aeef4` |
| Mathlib.LinearAlgebra.Multilinear.Basic | `MultilinearMap.compLinearMapₗ._proof_2` | not compared | fresh 1 | commands? | `254aeef4` |
| Mathlib.LinearAlgebra.Orientation | `IsEmpty.oriented._proof_3` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_2` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_3` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_4` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_5` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSigmaSubtype._proof_4` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_2` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_3` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Order.OmegaCompletePartialOrder | `OmegaCompletePartialOrder.ContinuousHom.id_comp` | not compared | frozen 80 | open | `254aeef4` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_2` | not compared | frozen 80 | commands? | `254aeef4` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_3` | not compared | frozen 80 | commands? | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.consₘ.eq_1` | not compared | frozen 80 | open | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.containsₘ.eq_1` | not compared | frozen 80 | open | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.eraseₘaux.eq_1` | not compared | frozen 80 | open | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.get?ₘ.eq_1` | not compared | frozen 80 | open | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.getKey?ₘ.eq_1` | not compared | frozen 80 | open | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ._proof_1` | not compared | frozen 80 | commands? | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ._proof_2` | not compared | frozen 80 | commands? | `254aeef4` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ.eq_1` | not compared | frozen 80 | open | `254aeef4` |

## The columns

- "Order of universe parameters": the statement is Lean's, only the list of its universe parameters is ordered differently, so explicit universes `foo.{u, v}` mean something else.
- "Another type": the types still differ after the universe parameters are matched by position.
- "Not compared": the run is older than this column, and no later comparison covers the declaration.
- Runs that did not record the kind take it from a later comparison with `type_diff.py` on `f6e29561`.
- An owner with a question mark is a guess from the name or kind; the others are assigned.
