# Files of Mathlib that Löb rejects

Lean accepts these files, so each is a wrong verdict, worse than "not supported yet". 300 files drawn with a
seed (`mathlib-sample-300.json`), each checked alone with Mathlib's options on dc8ccc4. **35 are rejected, all with
exit status 1.** `mathlib-rejected.json` has the position, the whole error and the source line of each.

An earlier run on 47e03cd rejected 39. Two of the other four are accepted now
(`Mathlib.RingTheory.MvPowerSeries.Ideal`, `Mathlib.CategoryTheory.Preadditive.Yoneda.Projective`),
`Mathlib.NumberTheory.RamificationInertia.Ramification` ends with status 3 at the heartbeat limit, and
`Mathlib.Condensed.Module` took over 90 s. The files that were not rejected then were not checked again.

| First error | Files |
| --- | ---: |
| compiled result has wrong type | 18 |
| unknown identifier | 4 |
| unsolved goals | 3 |
| simp made no progress | 3 |
| incomplete compiled result | 2 |
| wildcard alternative with variables | 1 |
| failed to synthesize instance | 1 |
| rewrite pattern not found | 1 |
| type mismatch after simplification | 1 |
| application conclusion does not unify with target | 1 |

## `Category*`: 17 files

17 of the 18 files with "compiled result has wrong type" stop at the term `Category* C` of
`Mathlib.Tactic.CategoryTheory.CategoryStar`, an `elab` that makes a new universe parameter. This is enough:

```lean
import Mathlib.CategoryTheory.Category.Basic
import Mathlib.Tactic.CategoryTheory.CategoryStar
open CategoryTheory
variable {C : Type*} [Category* C]
```

Lean accepts it, Löb rejects it at 4:23. The message is from `runtime/convert_tactic_adapter.lean`: it compares the
type of the result with the expected type. The 18th file stops at `CMDiff n toEquiv`.

## compiled result has wrong type

- `Mathlib.Algebra.Homology.CommSq` 40:23: `variable {C : Type*} [Category* C] [Preadditive C]`
- `Mathlib.Algebra.Homology.Embedding.Splitting` 23:23: `variable {C : Type*} [Category* C] [Preadditive C] [HasZeroObject C]`
- `Mathlib.Algebra.Homology.HomologicalComplexAbelian` 28:46: `variable {C ι : Type*} {c : ComplexShape ι} [Category* C]`
- `Mathlib.Algebra.Homology.HomotopyCategory.ShortExact` 32:23: `variable {C : Type*} [Category* C] [Abelian C]`
- `Mathlib.AlgebraicTopology.DoldKan.Normalized` 46:23: `variable {A : Type*} [Category* A] [Abelian A] {X : SimplicialObject A}`
- `Mathlib.CategoryTheory.EffectiveEpi.Preserves` 31:23: `variable {C : Type*} [Category* C]`
- `Mathlib.CategoryTheory.Limits.FunctorCategory.Finite` 24:23: `variable {C : Type*} [Category* C] {K : Type*} [Category* K]`
- `Mathlib.CategoryTheory.Localization.Adjunction` 34:33: `variable {C₁ C₂ D₁ D₂ : Type*} [Category* C₁] [Category* C₂] [Category* D₁] [Category* D₂]`
- `Mathlib.CategoryTheory.Monoidal.Closed.FunctorCategory.Groupoid` 28:53: `variable {D : Type u} {C : Type*} [Groupoid.{v} D] [Category* C]`
- `Mathlib.CategoryTheory.Sites.Coherent.ExtensiveColimits` 33:27: `variable {A C J : Type*} [Category* A] [Category* C] [Category* J]`
- `Mathlib.CategoryTheory.Sites.DenseSubsite.SheafEquiv` 35:25: `variable {C D : Type*} [Category* C] [Category* D]`
- `Mathlib.CategoryTheory.Sites.Hypercover.SheafOfTypes` 38:23: `variable {C : Type*} [Category* C]`
- `Mathlib.CategoryTheory.Sites.Precoverage` 46:36: `structure Precoverage (C : Type*) [Category* C] where`
- `Mathlib.CategoryTheory.Sites.Precoverage.Generates` 37:53: `variable {C : Type u} [Category.{v} C] {A : Type*} [Category* A]`
- `Mathlib.CategoryTheory.Triangulated.Opposite.Pretriangulated` 47:23: `variable (C : Type*) [Category* C] [HasShift C ℤ] [HasZeroObject C] [Preadditive C]`
- `Mathlib.CategoryTheory.Triangulated.TStructure.SpectralObject` 38:23: `variable {C : Type*} [Category* C] [Preadditive C] [HasZeroObject C] [HasShift C ℤ]`
- `Mathlib.Geometry.Manifold.Diffeomorph` 83:31: `protected contMDiff_toFun : CMDiff n toEquiv`
- `Mathlib.Topology.Sheaves.Limits` 26:54: `variable {C : Type u} [Category.{v} C] {J : Type w} [Category* J]`

## unknown identifier

- `Mathlib.Analysis.SpecialFunctions.Trigonometric.Complex` 66:9: `simp [field, mul_comm, eq_comm]`
- `Mathlib.Combinatorics.Quiver.Symmetric` 81:50: `map_reverse' : ∀ {u v : U} (e : u ⟶ v), φ.map (reverse e) = reverse (φ.map e)`
- `Mathlib.Data.Nat.Factorization.Basic` 179:50: `rw [← Finsupp.le_def, factorization_le_iff_dvd hb ha] at hab`
- `Mathlib.MeasureTheory.Integral.MeanInequalities` 361:15: `simp [field, p2, q2, Real.conjExponent]`

## simp made no progress

- `Mathlib.Analysis.InnerProductSpace.Projection.Submodule` 83:17: `_ = K := by simp [orthogonal_orthogonal, hK]`
- `Mathlib.Data.Int.WithZero` 81:5: `· simp`
- `Mathlib.Topology.EMetricSpace.Paracompact` 77:5: `simp only [hD]`

## unsolved goals

- `Mathlib.Combinatorics.Enumerative.Bell` 207:3: `rw [Nat.bell]`
- `Mathlib.Combinatorics.Quiver.Path.Weight` 63:3: `simp [weight]`
- `Mathlib.SetTheory.ZFC.Ordinal` 283:3: `rw [toPSet]`

## incomplete compiled result

- `Mathlib.RingTheory.WittVector.Identities` 47:3: `ghost_calc x`
- `Mathlib.Topology.Category.Profinite.Nobeling.Span` 55:10: `exact (congr($(Products.evalFacProp C (· ∈ s) (Products.prop_of_isGood C (· ∈ s) hl)) _)).`

## application conclusion does not unify with target

- `Mathlib.Order.KrullDimension` 129:3: `apply Equiv.iSup_congr ⟨RelSeries.reverse, RelSeries.reverse, fun _ ↦ RelSeries.reverse_re`

## failed to synthesize instance

- `Mathlib.Topology.MetricSpace.Polish` 297:1: `theorem IsClopenable.iUnion [t : TopologicalSpace α] [PolishSpace α] {s : ℕ → Set α}`

## rewrite pattern not found

- `Mathlib.Analysis.Convex.Combination` 228:17: `rw [finsum, dite_eq_right H] at h₁`

## type mismatch after simplification

- `Mathlib.Topology.Category.TopCat.GrothendieckTopology` 108:7: `simpa using! congr($this ⟨(xi, xj), hi ▸ hj.symm⟩)`

## wildcard alternative with variables

- `Mathlib.RingTheory.DividedPowerAlgebra.Init` 136:44: `induction f using Quot.induction_on with | _ F`
