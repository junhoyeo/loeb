# What blocks the 100 fresh files

The 2,466 declarations of the [fresh sample](fresh.md) that do not match on `42c04a9`, by the first failure behind them.

| Part | Declarations |
| --- | --- |
| The 25 causes above | 1645 |
| 72 smaller causes | 540 |
| other body, accepted by Lean's kernel | 65 |
| no traced cause | 107 |
| file without a verdict | 109 |
| All that do not match | 2466 |

## The 25 largest causes

| Rank | Blocked | Of these by a link | Cause | Owner (first guess) | Example | Files (declarations) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 181 | instance 151 | unsupported: postponed elaboration | meta | `Mathlib.CategoryTheory.Monoidal.Cartesian.Mon:203` `Hom.monoid` | Mathlib.CategoryTheory.Monoidal.Cartesian.Mon (166), Mathlib.CategoryTheory.Bicategory.Kan.IsKan (9), Mathlib.RingTheory.Unramified.Pi (6) |
| 2 | 180 | variable 164 | error: compiled result has wrong type | mathlib-tactics | `Mathlib.Algebra.Homology.BifunctorAssociator:47` a `variable` command | Mathlib.Algebra.Homology.BifunctorAssociator (104), Mathlib.CategoryTheory.Monoidal.Cartesian.Mon (38), Mathlib.NumberTheory.ModularForms.Bounds (16), Mathlib.CategoryTheory.Sites.PreservesLimits (9), Mathlib.CategoryTheory.Abelian.Preradical.Radical (6), Mathlib.Algebra.Homology.LeftResolution.Transport (4), Mathlib.CategoryTheory.Discrete.SumsProducts (3) |
| 3 | 171 | 0 | unsupported: Lean.Parser.Tactic.Conv.normCast | tactics | `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn:418` `iteratedFDerivLM` | Mathlib.Analysis.Distribution.ContDiffMapSupportedIn (171) |
| 4 | 99 | variable 22, instance 2 | unsupported: attribute stacks | commands | `Mathlib.AlgebraicGeometry.Sites.Proetale:90` `ProEt` | Mathlib.AlgebraicGeometry.Sites.Proetale (39), Mathlib.CategoryTheory.FiberedCategory.Cartesian (36), Mathlib.AlgebraicGeometry.Morphisms.WeaklyEtale (13), Mathlib.RingTheory.LocalRing.LocalSubring (9), Mathlib.RingTheory.Finiteness.Finsupp (2) |
| 5 | 94 | 0 | unsupported: Lean.Parser.Tactic.match | match | `Init.Data.Nat.Lemmas:582` `mul_left_cancel` | Init.Data.Nat.Lemmas (72), Init.Data.List.Impl (15), Init.Data.Range.Polymorphic.UpwardEnumerable (7) |
| 6 | 86 | 0 | unsupported: decide configuration | tactics | `Mathlib.Topology.LocallyConstant.Basic:80` `iff_eventually_eq` | Mathlib.Topology.LocallyConstant.Basic (81), Mathlib.RingTheory.Flat.CategoryTheory (5) |
| 7 | 82 | instance 44 | unsupported: simproc: cancelIso | mathlib-tactics | `Mathlib.CategoryTheory.Monoidal.Cartesian.Mon:118` `CategoryTheory.MonObj.instIsMonHomMulOfIsCommMonObj` | Mathlib.CategoryTheory.Monoidal.Cartesian.Mon (74), Mathlib.AlgebraicTopology.SimplicialSet.PushoutProduct (8) |
| 8 | 79 | 0 | error: failed to synthesize instance | meta | `Mathlib.NumberTheory.PellMatiyasevic:261` `eq_pell_lem` | Mathlib.Algebra.Lie.BaseChange (23), Mathlib.NumberTheory.PellMatiyasevic (20), Mathlib.AlgebraicTopology.SimplexCategory.SemiSimplexCategory (18), Mathlib.Analysis.BoxIntegral.Partition.Basic (7), Mathlib.Data.Ordmap.Ordnode (4), Mathlib.Analysis.Distribution.ContDiffMapSupportedIn (3), Mathlib.Algebra.Opposites (2), Mathlib.RingTheory.Flat.CategoryTheory (1), Mathlib.AlgebraicGeometry.Sites.ElladicCohomology (1) |
| 9 | 60 | 0 | unsupported: enclosing declaration name for matcher | match | `Mathlib.LinearAlgebra.FreeProduct.Basic:93` `rel` | Mathlib.LinearAlgebra.FreeProduct.Basic (60) |
| 10 | 53 | instance 17 | error: unknown identifier: the recursive declaration itself | terms | `Init.Data.Nat.Lemmas:1764` `decidableBallLT` | Init.Data.Nat.Lemmas (53) |
| 11 | 50 | 0 | error: unknown identifier: field | terms | `Mathlib.Analysis.Normed.Module.Ball.Homeomorph:43` `OpenPartialHomeomorph.univUnitBall` | Mathlib.Analysis.Normed.Module.Ball.Homeomorph (38), Mathlib.RingTheory.LocalRing.LocalSubring (12) |
| 12 | 49 | 0 | unsupported: mutual declaration modifiers | commands | `Lean.Meta.WHNF:294` `isRecStuck?` | Lean.Meta.WHNF (27), Lean.Compiler.IR.EmitLLVM (22) |
| 13 | 44 | 0 | unsupported: compiled goal uses a definition of its own command | commands | `Mathlib.CategoryTheory.Discrete.SumsProducts:47` `sumEquiv` | Mathlib.CategoryTheory.Discrete.SumsProducts (37), Mathlib.Combinatorics.SimpleGraph.Triangle.Removal (7) |
| 14 | 44 | 0 | error: unsolved goals | tactics | `Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Basic:186` `Z_eq_zero_of_equiv` | Init.Data.Nat.Lemmas (11), Mathlib.LinearAlgebra.Matrix.Notation (8), Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Basic (7), Mathlib.LinearAlgebra.Multilinear.Basic (7), Mathlib.Algebra.Lie.Basis.Basic (6), Mathlib.Data.Int.GCD (5) |
| 15 | 43 | 0 | unsupported: heartbeat limit | meta | `Mathlib.AlgebraicGeometry.Sites.ElladicCohomology:75` `EllAdicCohomology` | Mathlib.AlgebraicGeometry.Sites.ElladicCohomology (25), Mathlib.Algebra.Lie.BaseChange (13), Mathlib.Algebra.Lie.TraceForm (5) |
| 16 | 41 | 0 | unsupported: Mathlib.Tactic.convert | mathlib-tactics | `Mathlib.Topology.LocallyConstant.Basic:526` `piecewise` | Mathlib.Analysis.BoxIntegral.Partition.Basic (21), Mathlib.Topology.LocallyConstant.Basic (19), Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Basic (1) |
| 17 | 41 | 0 | unsupported: dependent equation parameters | terms | `Init.Data.Nat.Lemmas:1834` `anyLTTR_loop_eq_true` | Init.Data.Nat.Lemmas (41) |
| 18 | 38 | name 22 | error: rewrite pattern not found | tactics | `Mathlib.NumberTheory.ModularForms.Bounds:50` `exists_bound_fundamental_domain_of_isBigO` | Mathlib.NumberTheory.ModularForms.Bounds (38) |
| 19 | 36 | name 1 | unsupported: file runtime: declaration mismatch | runtime | `Init.Data.List.Impl:606` `intercalate_eq_intercalateTR` | Init.Data.List.Impl (19), Mathlib.Algebra.Lie.TraceForm (6), Mathlib.Analysis.BoxIntegral.Partition.Basic (5), Mathlib.Algebra.Lie.Basis.Basic (2), Mathlib.Algebra.Vertex.HVertexOperator (2), Mathlib.Topology.LocallyConstant.Basic (1), Mathlib.NumberTheory.PellMatiyasevic (1) |
| 20 | 33 | 0 | unsupported: unresolved macro-scoped identifier | parser | `Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Basic:303` `polynomialX_eq` | Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Basic (32), Mathlib.NumberTheory.PellMatiyasevic (1) |
| 21 | 32 | 0 | unsupported: the parser stops here and the rest of the file is not read | parser | `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn:660` `seminorm_apply` | Mathlib.Analysis.Distribution.ContDiffMapSupportedIn (32) |
| 22 | 29 | 0 | unsupported: simproc: Int.reduceMod | mathlib-tactics | `Mathlib.Data.Int.GCD:110` `xgcdAux_P` | Mathlib.Data.Int.GCD (29) |
| 23 | 28 | name 24 | unsupported: simproc: Fin.reduceEq | mathlib-tactics | `Mathlib.AlgebraicTopology.SimplicialSet.KanComplex:56` `exists_lift_of_kanComplex` | Mathlib.AlgebraicTopology.SimplicialSet.KanComplex (25), Mathlib.LinearAlgebra.Multilinear.Basic (3) |
| 24 | 27 | 0 | unsupported: field abbreviation | terms | `Mathlib.Analysis.Calculus.ContDiff.Convolution:135` `hasFDerivAt_convolution_right_with_param` | Mathlib.Analysis.Calculus.ContDiff.Convolution (27) |
| 25 | 25 | 0 | unsupported: Mathlib.Tactic.RingNF.ringNF | mathlib-tactics | `Mathlib.NumberTheory.PellMatiyasevic:470` `pellZd_succ_succ` | Mathlib.NumberTheory.PellMatiyasevic (25) |

## How to read it

- A count is the number of declarations that do not match because of this cause, each counted once. A fix reaches the declarations; whether they then match is not known, because a second failure can lie behind the first.
- The survey already puts a command that names a failed declaration under that failure. "Of these by a link" are follow-up errors that `library_causes.py` moved in addition. `variable`: the error names something that a failed `variable` command should have bound. `name`: it names an unmatched declaration of the same file. `instance`: an instance is missing that a failed command above declares; this link is probable, not proved.
- The owner follows the text of the message and is a first guess.
- "Other body" means that the type is Lean's and Lean's kernel accepts the value, but the value differs. "File without a verdict" are the two files at the memory limit, which `meta` has: the search for `HasCoproduct D.U` in Mathlib.Topology.Gluing and for `HasSeparator (Sheaf J A)` in Mathlib.CategoryTheory.Abelian.GrothendieckAxioms.Sheaf.

## Notes on single causes

- "postponed elaboration" is almost one place: `Hom.monoid` in Mathlib.CategoryTheory.Monoidal.Cartesian.Mon:203. The next lines make it an instance, and most of the file needs that instance.
- "compiled result has wrong type" stops six `variable` commands with Mathlib's `[Category* C]`. Everything that uses `C` afterwards fails as an unknown identifier. The message comes from `runtime/convert_tactic_adapter.lean`.
- `attribute stacks`: in three of its files the message has no name (`unsupported: attribute `). Commit 5d847608, which is in elab/base after `42c04a9`, accepts this attribute. The files were not measured again.
- "the recursive declaration itself": an instance defined by equations calls itself by its own name (Init.Data.Nat.Lemmas:1764).
- "unknown identifier: field" is the argument `field` of `simp [field, ...]`, a simproc of Mathlib.

## Reproduce

Run the 100 files as in [fresh.md](fresh.md), then:

```sh
python3 bench/elab/library_causes.py .build/fresh/part-00 --mathlib "$MATHLIB" --count 25
```
