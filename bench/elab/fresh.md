# Fresh sample of 100 library files

The 80 files of [library.md](library.md) have guided the work, so they no longer estimate the whole library. These 100 files were drawn afterwards, and no survey of their declarations had been made before.

| Base | Files | Declarations | Matched | Share | Median per file | Complete files | Wrong types | Files at the memory limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `670a309` | 100 | 6932 | 4033 | 58.2% | 59.1% | 22 | 3 | 2 |
| `42c04a9` | 100 | 6932 | 4466 | 64.4% | 74.2% | 26 | 0 | 2 |

Strict comparison, the same harness for both rows, 900 s and 8 GB per file. Drawing the 100 files again from themselves gives a share between 54.3% and 73.3% in 95% of the draws: this is an estimate with a wide margin, not a measurement of the library.

## By library, on `42c04a9`

| Library | Files | Declarations | Matched | Share | Median per file | Complete files | Wrong types | Files at the memory limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Init | 7 | 1245 | 932 | 74.9% | 84.8% | 2 | 0 | 0 |
| Std | 3 | 30 | 12 | 40.0% | 40.0% | 0 | 0 | 0 |
| Lean | 14 | 903 | 810 | 89.7% | 91.4% | 5 | 0 | 0 |
| Mathlib | 76 | 4754 | 2712 | 57.0% | 65.2% | 19 | 0 | 2 |

## The draw

Seed 811947206, chosen after the 80 files were fixed and before any of these files was measured. `full_survey.py plan --sample 400 --seed 811947206` draws uniformly from all modules of Init, Std, Lean and Mathlib that have a source file and an .olean, without the 80 files and the six target files. The 100 files are the first 100 of that draw, kept in [library-fresh-100.json](library-fresh-100.json). Overlap with the 80 files: 0. Overlap with the six: 0.

The files are not unseen. 21 of them are named somewhere else in this repository: 17 only in lists and results of the parser tests, `Lean.Elab.Tactic.Classical` in the sample of the tactic tests, and `Mathlib.Data.Nat.Notation`, `Init.Dynamic` and `Lean.Meta.Constructions.CasesOnSameCtor` in scripts, tests or comments of the source. 7 are in `parser_tuned_files.json`, the files that the parser was tuned on. Without these 7, `42c04a9` matches 4,130 of 6,500 (63.5%) in 93 files; without all 21, 3,607 of 5,730 (62.9%) in 79 files. The parser alone has also run over every module of Init, Std and Mathlib (`parser_full_run.json`); that compares syntax, not declarations. Two files, `Mathlib.Topology.Gluing` and `Mathlib.CategoryTheory.Abelian.GrothendieckAxioms.Sheaf`, were named to the engineers after the run on `670a309`, because they used too much memory. They have no match on either base. From now on they are not fresh.

## How a file counts

- A declaration matches when type, metadata and value equal those of Lean, up to binder names and let flags. Another body that Lean's kernel accepts does not match.
- Matched and total are sums over all 100 files. The total has every declaration of a file: private, generated and not reached ones too.
- An empty file (5 here: `Mathlib.Data.FunLike.Graded`, `Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit`, `Mathlib.Data.Int.ConditionallyCompleteOrder`, `Init.Data.List.Scan`, `Lean.Elab.Tactic.Do.ProofMode`) adds 0 to matched and 0 to total. It is not in the median and never counts as complete.
- A file at the memory limit is stopped. It adds 0 to matched and all its declarations to the total (109 here).
- A file at the time limit, or one that the reference check cannot finish, counts the same way. There was none.
- A file in which Löb crashes keeps the matches of the commands before the crash; the rest counts as not matched. There was none.

## Reproduce

Commit `42c04a9f1aa109c1553551694a2feef86a3fa0fb`, Lean 4.35.0, Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`, Linux x86-64.

```sh
blood build loeb.elab.main --release -o .build/loeb-elab
S="python3 bench/elab/full_survey.py"; O=$PWD/.build/fresh
$S plan --mathlib "$MATHLIB" --out "$O" --base "$(git rev-parse HEAD)" --loeb-elab "$PWD/.build/loeb-elab" \
    --modules bench/elab/library-fresh-100.json --part-size 100
$S run --out "$O" --part 0 --jobs 8 --memory 15 --file-memory 8
$S status --out "$O"
```

## Files

| Module | Declarations | Matched on `670a309` | Matched on `42c04a9` | Note |
| --- | --- | --- | --- | --- |
| Init.Data.List.Impl | 286 | 223 | 223 |  |
| Init.Data.List.Scan | 0 | 0 | 0 | empty |
| Init.Data.Nat.Lemmas | 767 | 550 | 550 |  |
| Init.Data.Ord.String | 6 | 6 | 6 | complete |
| Init.Data.Range.Polymorphic.UpwardEnumerable | 155 | 142 | 142 |  |
| Init.Dynamic | 28 | 8 | 8 |  |
| Init.Grind.Homo.UInt16 | 3 | 3 | 3 | complete |
| Lean.Compiler.IR.EmitLLVM | 268 | 245 | 245 |  |
| Lean.Compiler.LCNF.ReduceJpArity | 11 | 11 | 11 | complete |
| Lean.Compiler.LCNF.SplitSCC | 10 | 1 | 1 |  |
| Lean.Data.Lsp.BasicAux | 74 | 74 | 74 | complete |
| Lean.Elab.Level | 48 | 47 | 47 |  |
| Lean.Elab.Tactic.Classical | 4 | 1 | 1 |  |
| Lean.Elab.Tactic.Do.ProofMode | 0 | 0 | 0 | empty |
| Lean.Elab.Tactic.FalseOrByContra | 14 | 11 | 11 |  |
| Lean.Meta.Constructions.CasesOnSameCtor | 14 | 14 | 14 | complete |
| Lean.Meta.Tactic.BVDecide.Prover.Basic | 45 | 37 | 37 |  |
| Lean.Meta.Tactic.Grind.Arith.Cutsat.VarRename | 19 | 19 | 19 | complete |
| Lean.Meta.WHNF | 192 | 147 | 147 |  |
| Lean.ScopedEnvExtension | 199 | 199 | 199 | complete |
| Lean.Util.Reprove | 5 | 4 | 4 |  |
| Mathlib.Algebra.Algebra.StrictPositivity | 26 | 26 | 26 | complete |
| Mathlib.Algebra.GroupWithZero.Action.Pi | 37 | 31 | 31 |  |
| Mathlib.Algebra.Homology.BifunctorAssociator | 104 | 0 | 0 |  |
| Mathlib.Algebra.Homology.LeftResolution.Transport | 4 | 0 | 0 |  |
| Mathlib.Algebra.Lie.BaseChange | 63 | 3 | 27 |  |
| Mathlib.Algebra.Lie.Basis.Basic | 92 | 54 | 58 |  |
| Mathlib.Algebra.Lie.TraceForm | 71 | 28 | 28 |  |
| Mathlib.Algebra.Opposites | 195 | 112 | 133 |  |
| Mathlib.Algebra.Order.Monoid.Basic | 24 | 11 | 24 | complete |
| Mathlib.Algebra.Order.Ring.Ordering.Defs | 83 | 81 | 82 |  |
| Mathlib.Algebra.Vertex.HVertexOperator | 36 | 17 | 32 |  |
| Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Basic | 173 | 71 | 72 |  |
| Mathlib.AlgebraicGeometry.Morphisms.WeaklyEtale | 27 | 0 | 14 |  |
| Mathlib.AlgebraicGeometry.Sites.ElladicCohomology | 30 | 0 | 4 |  |
| Mathlib.AlgebraicGeometry.Sites.Proetale | 57 | 0 | 18 |  |
| Mathlib.AlgebraicTopology.ModelCategory.Over | 37 | 37 | 37 | complete |
| Mathlib.AlgebraicTopology.SimplexCategory.SemiSimplexCategory | 45 | 22 | 22 |  |
| Mathlib.AlgebraicTopology.SimplicialSet.KanComplex | 28 | 3 | 3 |  |
| Mathlib.AlgebraicTopology.SimplicialSet.PushoutProduct | 15 | 3 | 7 |  |
| Mathlib.Analysis.Asymptotics.Theta | 99 | 97 | 97 |  |
| Mathlib.Analysis.BoxIntegral.Partition.Basic | 221 | 160 | 164 |  |
| Mathlib.Analysis.Calculus.ContDiff.CPolynomial | 5 | 5 | 5 | complete |
| Mathlib.Analysis.Calculus.ContDiff.Convolution | 33 | 0 | 0 |  |
| Mathlib.Analysis.Calculus.FDeriv.Comp | 39 | 28 | 28 |  |
| Mathlib.Analysis.Distribution.ContDiffMapSupportedIn | 338 | 123 | 124 |  |
| Mathlib.Analysis.Normed.Module.Ball.Homeomorph | 46 | 3 | 7 |  |
| Mathlib.Analysis.SpecialFunctions.Trigonometric.Chebyshev.Extremal | 55 | 30 | 46 |  |
| Mathlib.CategoryTheory.Abelian.GrothendieckAxioms.Indization | 3 | 2 | 2 |  |
| Mathlib.CategoryTheory.Abelian.GrothendieckAxioms.Sheaf | 7 | 0 | 0 | memory limit |
| Mathlib.CategoryTheory.Abelian.Preradical.Radical | 6 | 0 | 0 |  |
| Mathlib.CategoryTheory.Bicategory.Kan.IsKan | 52 | 40 | 43 |  |
| Mathlib.CategoryTheory.Center.Localization | 10 | 10 | 10 | complete |
| Mathlib.CategoryTheory.Discrete.SumsProducts | 40 | 0 | 0 |  |
| Mathlib.CategoryTheory.FiberedCategory.Cartesian | 64 | 13 | 25 |  |
| Mathlib.CategoryTheory.Monoidal.Cartesian.Mon | 320 | 4 | 12 |  |
| Mathlib.CategoryTheory.PEmpty | 13 | 13 | 13 | complete |
| Mathlib.CategoryTheory.Sites.PreservesLimits | 9 | 0 | 0 |  |
| Mathlib.Combinatorics.Digraph.Basic | 107 | 102 | 107 | complete |
| Mathlib.Combinatorics.SimpleGraph.Triangle.Removal | 28 | 10 | 11 |  |
| Mathlib.Computability.MyhillNerode | 23 | 23 | 23 | complete |
| Mathlib.Data.FunLike.Graded | 0 | 0 | 0 | empty |
| Mathlib.Data.Int.ConditionallyCompleteOrder | 0 | 0 | 0 | empty |
| Mathlib.Data.Int.GCD | 77 | 34 | 34 |  |
| Mathlib.Data.Int.Order.Units | 12 | 12 | 12 | complete |
| Mathlib.Data.Nat.Notation | 3 | 3 | 3 | complete |
| Mathlib.Data.Num.Prime | 41 | 36 | 36 |  |
| Mathlib.Data.Ordmap.Ordnode | 395 | 365 | 365 |  |
| Mathlib.Data.QPF.Multivariate.Constructions.Const | 12 | 12 | 12 | complete |
| Mathlib.Geometry.Euclidean.Volume.Def | 6 | 6 | 6 | complete |
| Mathlib.GroupTheory.Abelianization.Finite | 2 | 2 | 2 | complete |
| Mathlib.GroupTheory.GroupAction.IterateAct | 66 | 62 | 66 | complete |
| Mathlib.LinearAlgebra.DirectSum.Finite | 2 | 2 | 2 | complete |
| Mathlib.LinearAlgebra.FreeProduct.Basic | 69 | 9 | 9 |  |
| Mathlib.LinearAlgebra.Matrix.Notation | 91 | 35 | 35 |  |
| Mathlib.LinearAlgebra.Matrix.Permutation | 23 | 22 | 23 | complete |
| Mathlib.LinearAlgebra.Multilinear.Basic | 340 | 213 | 305 |  |
| Mathlib.NumberTheory.DiophantineApproximation.ContinuedFractions | 2 | 2 | 2 | complete |
| Mathlib.NumberTheory.ModularForms.Bounds | 57 | 3 | 3 |  |
| Mathlib.NumberTheory.PellMatiyasevic | 171 | 11 | 70 |  |
| Mathlib.Order.ConditionallyCompleteLattice.Finset | 86 | 5 | 83 |  |
| Mathlib.RingTheory.Congruence.BigOperators | 32 | 32 | 32 | complete |
| Mathlib.RingTheory.Finiteness.Finsupp | 20 | 7 | 7 |  |
| Mathlib.RingTheory.Flat.CategoryTheory | 10 | 4 | 4 |  |
| Mathlib.RingTheory.KrullDimension.PID | 3 | 2 | 2 |  |
| Mathlib.RingTheory.LocalProperties.InjectiveDimension | 28 | 6 | 6 |  |
| Mathlib.RingTheory.LocalRing.LocalSubring | 66 | 39 | 42 |  |
| Mathlib.RingTheory.Polynomial.Eisenstein.Criterion | 16 | 0 | 0 |  |
| Mathlib.RingTheory.Polynomial.ScaleRoots | 62 | 59 | 59 |  |
| Mathlib.RingTheory.Unramified.Pi | 6 | 0 | 0 |  |
| Mathlib.Tactic.ApplyAt | 7 | 0 | 0 |  |
| Mathlib.Tactic.ClickSuggestions.TryPremises | 56 | 50 | 50 |  |
| Mathlib.Topology.Algebra.Order.ArchimedeanDiscrete | 29 | 9 | 27 |  |
| Mathlib.Topology.Connected.Separation | 1 | 0 | 0 |  |
| Mathlib.Topology.Gluing | 102 | 0 | 0 | memory limit |
| Mathlib.Topology.LocallyConstant.Basic | 192 | 71 | 76 |  |
| Mathlib.Topology.MetricSpace.Ultra.Pi | 4 | 4 | 4 | complete |
| Std.Data.TreeMap.Iterator | 10 | 4 | 4 |  |
| Std.Sat.AIG.Cached | 20 | 8 | 8 |  |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit | 0 | 0 | 0 | empty |
