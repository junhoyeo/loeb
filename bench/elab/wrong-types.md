# Declarations with a wrong type

Löb accepted these declarations, but Lean's kernel does not find their type equal to the type that Lean gives the same source. Written by `wrong_types.py` from the records of the surveys.

**48 declarations in 12 of 545 sampled files on commit 463c3078 have a type that differs from Lean's; 19 of them only in the order of their universe parameters; 4 more that had one on an earlier commit are no longer produced (failed or rejected); for 6 more Lean's kernel gave no verdict on the type.** All 90 that any recorded run ever found are below. When their file was last measured: 48 still another type, 4 no longer produced, 38 identical.

## What was measured

| Commit | Sample | Files with a verdict | Files without | Wrong types | Earlier ones no longer produced | Types without a verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `463c3078` | deriving 60 | 60 | 0 | 8 | 0 | 2 |
| `463c3078` | fresh 1 | 100 | 0 | 3 | 0 | 0 |
| `463c3078` | fresh 2 | 100 | 0 | 21 | 4 | 4 |
| `463c3078` | fresh 3 | 100 | 0 | 3 | 0 | 0 |
| `463c3078` | fresh 4 | 100 | 0 | 13 | 0 | 0 |
| `463c3078` | the six and the 80 | 86 | 0 | 0 | 0 | 0 |
| `254aeef4` | deriving 60 | 60 | 0 | 8 | 0 | 1 |
| `254aeef4` | files that ever had one | 16 | 0 | 22 | 4 | 2 |
| `254aeef4` | fresh 2 | 100 | 0 | 22 | 4 | 4 |
| `254aeef4` | fresh 3 | 100 | 0 | 9 | 0 | 0 |
| `254aeef4` | fresh 4 | 100 | 0 | 13 | 0 | 0 |
| `d3cff7d9` | fresh 2 | 97 | 3 | 26 | 0 | 4 |
| `42c04a9f` | fresh 1 | 98 | 2 | 0 | 3 | 0 |
| `28f0bd3f` | frozen 80 | 80 | 0 | 0 | 1 | 0 |
| `670a3098` | fresh 1 | 98 | 2 | 3 | 3 | 0 |
| `670a3098` | fresh 2 | 98 | 2 | 26 | 0 | 4 |
| `670a3098` | frozen 80 | 80 | 0 | 1 | 1 | 0 |
| `9c3d5c1a` | frozen 80 | 80 | 0 | 1 | 1 | 0 |
| `a3366291` | frozen 80 | 80 | 0 | 1 | 1 | 0 |
| `a4558115` | frozen 80 | 80 | 0 | 1 | 1 | 0 |
| `558a3d94` | frozen 80 | 80 | 0 | 1 | 1 | 0 |
| `64d1d83d` | frozen 80 | 80 | 0 | 9 | 1 | 0 |
| `2afdd84e` | frozen 80 | 80 | 0 | 9 | 1 | 0 |
| `86ec84a6` | frozen 80 | 80 | 0 | 9 | 1 | 0 |
| `34252cff` | frozen 80 | 80 | 0 | 9 | 2 | 0 |
| `f6ccda4d` | frozen 80 | 80 | 0 | 10 | 2 | 0 |
| `b15ed548` | frozen 80 | 80 | 0 | 7 | 0 | 0 |
| `70e3a886` | frozen 80 | 80 | 0 | 7 | 0 | 0 |
| `3df90fce` | frozen 80 | 80 | 0 | 7 | 0 | 0 |
| `12cbd7b6` | frozen 80 | 80 | 0 | 8 | 4 | 0 |
| `926c454a` | frozen 80 | 80 | 0 | 8 | 20 | 6 |

## Still another type

| Module | Declaration | Difference | Sample | Owner | Last measured |
| --- | --- | --- | --- | --- | --- |
| Init.Data.FloatArray.Basic | `_private.Init.Data.FloatArray.Basic.0.FloatArray.forIn.loop.match_1` | another type | fresh 3 | match? | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.foldM_mapWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterM` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterMapM` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterMapWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_filterWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_mapM` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Iterators.Lemmas.Combinators.FilterMap | `Std.Iter.forIn_mapWithPostcondition` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldlM_iter` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.Internal.foldl_iter` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldlM_toArray` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldlM_toList` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldl_toArray` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.foldl_toList` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `Std.Slice.length_toListRev_eq_size` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toArray._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toList._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toArray._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Init.Data.Slice.Lemmas | `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toList._simp_1_1` | order of universe parameters | files that ever had one, fresh 2 | do | `463c3078` |
| Mathlib.CategoryTheory.Limits.Bicones | `CategoryTheory.biconeCategory._proof_3` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.CategoryTheory.Presentable.OrthogonalReflection | `CategoryTheory.OrthogonalReflection.D₁.ι_comp_t_assoc` | another type | fresh 3 | open | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_1` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_10` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_11` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_12` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_13` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_2` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_3` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_4` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_5` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_6` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_7` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_8` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.Data.Num.ZNum | `ZNum.commRing._proof_9` | another type | fresh 4 | commands? | `463c3078` |
| Mathlib.GroupTheory.FreeAbelianGroup | `FreeAbelianGroup.distrib._proof_1` | another type | deriving 60 | commands? | `463c3078` |
| Mathlib.GroupTheory.FreeAbelianGroup | `FreeAbelianGroup.distrib._proof_2` | another type | deriving 60 | commands? | `463c3078` |
| Mathlib.LinearAlgebra.Matrix.Notation | `_private.Mathlib.LinearAlgebra.Matrix.Notation.0.Matrix.delabMatrixNotation._sparseCasesOn_7` | another type | fresh 1 | open | `463c3078` |
| Mathlib.LinearAlgebra.Matrix.Notation | `_private.Mathlib.LinearAlgebra.Matrix.Notation.0.Matrix.delabMatrixNotation.match_1` | another type | fresh 1 | match? | `463c3078` |
| Mathlib.NumberTheory.ModularForms.Bounds | `_private.Mathlib.NumberTheory.ModularForms.Bounds.0.qExpansion_coeff_isBigO_of_norm_isBigO._simp_1_2` | another type | fresh 1 | commands? | `463c3078` |
| Mathlib.Topology.Algebra.Module.Spaces.WeakBilin | `WeakBilin.instAddCommGroup._aux_1` | another type | deriving 60 | deriving? | `463c3078` |
| Mathlib.Topology.Algebra.Module.Spaces.WeakBilin | `WeakBilin.instAddCommGroup._aux_3` | another type | deriving 60 | deriving? | `463c3078` |
| Mathlib.Topology.Algebra.Module.Spaces.WeakBilin | `WeakBilin.instAddCommGroup._proof_5` | another type | deriving 60 | commands? | `463c3078` |
| Mathlib.Topology.Algebra.Module.Spaces.WeakBilin | `WeakBilin.instAddCommGroup._proof_6` | another type | deriving 60 | commands? | `463c3078` |
| Mathlib.Topology.Algebra.Module.Spaces.WeakBilin | `WeakBilin.instAddCommGroup._proof_7` | another type | deriving 60 | commands? | `463c3078` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_4` | another type | files that ever had one, fresh 2 | terms | `463c3078` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_5` | another type | files that ever had one, fresh 2 | terms | `463c3078` |
| Mathlib.Topology.Category.LightProfinite.Sequence | `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_6` | another type | files that ever had one, fresh 2 | terms | `463c3078` |
| Std.Http.Internal.IndexMultiMap | `Std.Internal.IndexMultiMap.instForInProdOfMonad` | order of universe parameters | deriving 60 | commands? | `463c3078` |

## No longer produced

The command fails, the kernel rejects it, or it is not reached. This is not a fix.

| Module | Declaration | Difference | Sample | Owner | Last measured | Now |
| --- | --- | --- | --- | --- | --- | --- |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec` | order of universe parameters | fresh 2 | inductive | `463c3078` | error: kernel rejected Turing.TM2to1.stmtStRec._sunfold: Error.TypeMismatch |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._f` | order of universe parameters | fresh 2 | inductive | `463c3078` | not reached |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._sunfold` | order of universe parameters | fresh 2 | inductive | `463c3078` | not reached |
| Mathlib.Computability.TuringMachine.StackTuringMachine | `Turing.TM2to1.stmtStRec._unsafe_rec` | order of universe parameters | fresh 2 | inductive | `463c3078` | not reached |

## Identical to Lean's now

| Module | Declaration | Difference | Sample | Owner | Last measured |
| --- | --- | --- | --- | --- | --- |
| Init.Data.Nat.Control | `_private.Init.Data.Nat.Control.0.Nat.forM._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_2` | not compared | frozen 80 | commands? | `463c3078` |
| Init.Data.Order.PackageFactories | `Std.LinearOrderPackage.ofOrd._proof_3` | not compared | frozen 80 | commands? | `463c3078` |
| Lean.Meta.Injective | `_private.Lean.Meta.Injective.0.Lean.Meta.mkHInjectiveTheoremValue?.match_3` | another type | files that ever had one, fresh 2 | match | `463c3078` |
| Mathlib.CategoryTheory.FiberedCategory.Cartesian | `CategoryTheory.Functor.IsCartesian.domainUniqueUpToIso._proof_2` | not compared | fresh 1 | commands? | `463c3078` |
| Mathlib.Data.Int.Init | `_private.Mathlib.Data.Int.Init.0.Int.inductionOn'_sub_one._proof_1_11` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.Data.Int.Init | `_private.Mathlib.Data.Int.Init.0.Int.inductionOn'_sub_one._proof_1_12` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.Data.Int.Init | `_private.Mathlib.Data.Int.Init.0.Int.inductionOn'_sub_one._proof_1_13` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.Data.Int.Init | `_private.Mathlib.Data.Int.Init.0.Int.inductionOn'_sub_one._proof_1_14` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.Data.Int.Init | `_private.Mathlib.Data.Int.Init.0.Int.inductionOn'_sub_one._proof_1_3` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.Data.Int.Init | `_private.Mathlib.Data.Int.Init.0.Int.inductionOn'_sub_one._proof_1_8` | another type | fresh 3 | commands? | `463c3078` |
| Mathlib.FieldTheory.IntermediateField.Algebraic | `Subalgebra.IsAlgebraic.toIntermediateField._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Lean.Expr.ExtraRecognizers | `_private.Mathlib.Lean.Expr.ExtraRecognizers.0.Lean.Expr.coeTypeSet?._sparseCasesOn_1` | not compared | frozen 80 | open | `463c3078` |
| Mathlib.LinearAlgebra.Multilinear.Basic | `MultilinearMap.compLinearMapₗ._proof_1` | not compared | fresh 1 | commands? | `463c3078` |
| Mathlib.LinearAlgebra.Multilinear.Basic | `MultilinearMap.compLinearMapₗ._proof_2` | not compared | fresh 1 | commands? | `463c3078` |
| Mathlib.LinearAlgebra.Orientation | `IsEmpty.oriented._proof_3` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_2` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_3` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_4` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.piCongrSet._proof_5` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSigmaSubtype._proof_4` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_2` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Logic.Equiv.Basic | `Equiv.sigmaSubtype._proof_3` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Order.OmegaCompletePartialOrder | `OmegaCompletePartialOrder.ContinuousHom.id_comp` | not compared | frozen 80 | open | `463c3078` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_2` | not compared | frozen 80 | commands? | `463c3078` |
| Mathlib.Order.PropInstances | `Prop.instDistribLattice._proof_3` | not compared | frozen 80 | commands? | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.consₘ.eq_1` | not compared | frozen 80 | open | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.containsₘ.eq_1` | not compared | frozen 80 | open | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.eraseₘaux.eq_1` | not compared | frozen 80 | open | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.get?ₘ.eq_1` | not compared | frozen 80 | open | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.getKey?ₘ.eq_1` | not compared | frozen 80 | open | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ._proof_1` | not compared | frozen 80 | commands? | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ._proof_2` | not compared | frozen 80 | commands? | `463c3078` |
| Std.Data.DHashMap.Internal.Model | `Std.DHashMap.Internal.Raw₀.replaceₘ.eq_1` | not compared | frozen 80 | open | `463c3078` |

## The columns

- "Order of universe parameters": the statement is Lean's, only the list of its universe parameters is ordered differently, so explicit universes `foo.{u, v}` mean something else.
- "Another type": the types still differ after the universe parameters are matched by position.
- "Not compared": the run is older than this column, and no later comparison covers the declaration.
- Runs that did not record the kind take it from a later comparison with `type_diff.py` on `f6e29561`.
- An owner with a question mark is a guess from the name or kind; the others are assigned.
