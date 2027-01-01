# The speed of `loeb check` against `lean`

`loeb check FILE`, the command that users run, as it is shipped (`runtime/aot_build.sh`), on f52946ab
(`wip/new-kernel-rule`). Lean 4.35.0, Mathlib v4.35.0, Blood 0.0.28. MacBook Pro with M1 Pro (10 cores, 32 GB).
Every ratio is `loeb check` divided by `lean`: below 1, `loeb check` is faster. `speed.md` is about `loeb-elab`, an
internal driver, and its numbers do not hold for `loeb check`.

**`loeb check` is slower than `lean` in general.** These are ratios of the wall time:

| | Files | Ratio |
| --- | --- | --- |
| A | a small plain file, `examples/Tactic.lean` | 0.92 |
| B | with compiled tactics, the least: `Mathlib.Logic.Function.Const` | 3.62 |
| C | with compiled tactics, the most: `Lean.Data.Trie` | 28.78 |
| D | library files without compiled tactics, geometric mean | 1.44 |
| E | number of files in D | 61 |

- Only accepted files count: exit status 0 and `checked` in the output. That is 87 of the 180 files of the sample, all
  13 small files and 8 of the 20 long ones. `check-accept.md` says what stops the others.
- In D, the ratios go from 0.48 to 4.43, and 20 of the 61 files are at most 1.00. The CPU time is 1.31, the memory 1.27.
- The 29 files with compiled tactics have a geometric mean of 7.82 and take 3.98 times the memory, up to 7 GB.
- `speed/SharedName.lean`, a small plain file, takes 7.54 times as long as in Lean. The other ten are between 0.91 and 1.01.
- The long files were chosen because `loeb-elab` completes them. They are not in D and allow no claim about long files.

## Why small files of the library are slow

At the end, `loeb check` follows everything that the file rests on, to name the axioms and to count the imports that it
did not check again. Lean does this only for `#print axioms`. In a file with the `module` header, a theorem that
only names one constant takes longer than `True` from the same import:

| Named constant | Declarations in the report | `True` | The constant |
| --- | --- | --- | --- |
| `Nat.sum_four_squares` | 12408 | 1.15 s | 1.88 s |
| `Lean.Environment` | 3863 | 0.29 s | 0.67 s |

In D, the 33 files with fewer than 1000 such declarations have ratios around 1, the 20 files with over 3000 a geometric
mean of 2.53.

## Why some plain files are slow

A file without the `module` header sees the proofs of its imports, and the kernel checks them again, with everything
that they rest on. Lean trusts them. A plain file that only names one constant takes this CPU time:

| Named constant | `True` | The constant | The constant, with the `module` header |
| --- | --- | --- | --- |
| `String.length` | 0.1 s | 1.9 s | 0.3 s |
| `Lean.Meta.whnf` | 0.2 s | 4.5 s | not measured |

That is the cost of `SharedName.lean`, which is about `String.length`. All library files of the tables have the header. The times
of this section and the one before are the least or the last of two to four runs, on a machine that was not quiet.

## How it is measured

`speed_check.py measure` runs both programs in turns and swaps their order each time, from the start of the program to
its exit, after one run of each that does not count. The tables show medians of six runs, or of two for a file over
4 s. Nothing else heavy ran; runs that another build disturbed were repeated. Memory is the peak of the
resident memory, with the pages of mapped files. For Mathlib, macOS counts only the instructions of the first process, so they are missing.

A file of Mathlib gets `-D autoImplicit=false -D maxSynthPendingDepth=3` in both programs, and `--old` in `loeb check`.
Lean runs without the linters of Mathlib. It still compiles definitions, which `loeb check` does not do. Lean uses several threads.

## Small files

| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | Wall | CPU | Peak memory | Instructions |
| --- | --- | --- | --- | --- | --- | --- |
| Explicit.lean | 0.16 s, 0.16 s, 330 MB | 0.18 s, 0.17 s, 399 MB | 0.91 | 0.90 | 0.83 | 1.24 |
| Term.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 398 MB | 0.92 | 0.90 | 0.83 | 1.24 |
| Tactic.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.92 | 0.89 | 0.83 | 1.24 |
| Let.lean | 0.16 s, 0.16 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.92 | 0.91 | 0.83 | 1.24 |
| Implicit.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.92 | 0.91 | 0.83 | 1.24 |
| Dependencies.lean | 0.16 s, 0.15 s, 331 MB | 0.17 s, 0.17 s, 402 MB | 0.93 | 0.89 | 0.82 | 1.23 |
| Apply.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.93 | 0.90 | 0.83 | 1.24 |
| ImplicitBinder.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 398 MB | 0.93 | 0.91 | 0.83 | 1.24 |
| Simp.lean | 0.17 s, 0.17 s, 340 MB | 0.18 s, 0.18 s, 403 MB | 0.97 | 0.92 | 0.84 | 1.30 |
| Decide.lean | 0.18 s, 0.18 s, 336 MB | 0.18 s, 0.18 s, 403 MB | 1.01 | 0.97 | 0.83 | 1.32 |
| SharedName.lean | 1.31 s, 1.30 s, 502 MB | 0.17 s, 0.17 s, 401 MB | 7.54 | 7.65 | 1.25 | 9.68 |
| **Geometric mean** | | | 1.13 | 1.10 | 0.86 | 1.51 |

## Files with compiled tactics

| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | Wall | CPU | Peak memory | Instructions |
| --- | --- | --- | --- | --- | --- | --- |
| Mathlib.Logic.Function.Const | 2.46 s, 2.46 s, 2370 MB | 0.68 s, 0.86 s, 620 MB | 3.62 | 2.85 | 3.82 |  |
| Mathlib.GroupTheory.MonoidLocalization.Divisibility | 3.26 s, 3.26 s, 2845 MB | 0.81 s, 0.85 s, 754 MB | 4.04 | 3.83 | 3.77 |  |
| Mathlib.NumberTheory.Padics.PadicVal.Defs | 3.38 s, 3.38 s, 3008 MB | 0.78 s, 0.88 s, 779 MB | 4.32 | 3.83 | 3.86 |  |
| Mathlib.SetTheory.Cardinal.EventuallyConst | 3.80 s, 3.80 s, 3080 MB | 0.88 s, 1.07 s, 820 MB | 4.34 | 3.55 | 3.75 |  |
| Mathlib.Computability.RE | 4.09 s, 4.09 s, 3045 MB | 0.89 s, 1.39 s, 814 MB | 4.58 | 2.95 | 3.74 |  |
| Mathlib.MeasureTheory.Measure.OpenPos | 5.64 s, 5.64 s, 4266 MB | 1.21 s, 1.54 s, 1114 MB | 4.67 | 3.67 | 3.83 |  |
| Mathlib.Dynamics.Ergodic.AddCircle | 21.69 s, 18.09 s, 6189 MB | 4.38 s, 2.48 s, 1457 MB | 4.95 | 7.29 | 4.25 |  |
| Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear | 15.80 s, 15.79 s, 6991 MB | 2.93 s, 3.57 s, 1410 MB | 5.39 | 4.43 | 4.96 |  |
| Mathlib.MeasureTheory.Measure.Continuity | 6.86 s, 6.87 s, 4372 MB | 1.22 s, 1.67 s, 1113 MB | 5.63 | 4.12 | 3.93 |  |
| Mathlib.Computability.DFA | 5.60 s, 5.61 s, 3192 MB | 0.97 s, 1.40 s, 832 MB | 5.80 | 4.02 | 3.84 |  |
| Mathlib.NumberTheory.Transcendental.Liouville.Residual | 8.16 s, 8.17 s, 4962 MB | 1.39 s, 1.43 s, 1321 MB | 5.86 | 5.73 | 3.76 |  |
| Mathlib.Order.Interval.Set.Disjoint | 6.41 s, 6.42 s, 3154 MB | 1.08 s, 1.79 s, 641 MB | 5.92 | 3.58 | 4.92 |  |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 11.47 s, 11.49 s, 4683 MB | 1.93 s, 3.56 s, 1204 MB | 5.93 | 3.22 | 3.89 |  |
| Grind.lean | 1.11 s, 1.11 s, 848 MB | 0.18 s, 0.18 s, 407 MB | 6.29 | 6.07 | 2.09 | 9.82 |
| Mathlib.Probability.UniformOn | 8.67 s, 8.68 s, 4704 MB | 1.25 s, 1.71 s, 1156 MB | 6.92 | 5.08 | 4.07 |  |
| Mathlib.InformationTheory.KullbackLeibler.ChainRule | 16.10 s, 15.25 s, 6796 MB | 2.16 s, 2.45 s, 1519 MB | 7.46 | 6.23 | 4.48 |  |
| Mathlib.FieldTheory.Perfect | 13.39 s, 13.42 s, 5313 MB | 1.67 s, 2.44 s, 1220 MB | 8.01 | 5.50 | 4.35 |  |
| Mathlib.SetTheory.Cardinal.SchroederBernstein | 8.00 s, 8.01 s, 3175 MB | 0.97 s, 1.22 s, 747 MB | 8.24 | 6.59 | 4.25 |  |
| Mathlib.Basic.Finite.Prod | 7.30 s, 7.32 s, 3252 MB | 0.86 s, 1.11 s, 760 MB | 8.50 | 6.60 | 4.28 |  |
| Omega.lean | 1.82 s, 1.82 s, 901 MB | 0.20 s, 0.21 s, 406 MB | 9.25 | 8.57 | 2.22 | 13.07 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract | 1.59 s, 1.58 s, 678 MB | 0.16 s, 0.19 s, 172 MB | 9.91 | 8.43 | 3.95 | 12.02 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 12.94 s, 12.96 s, 4434 MB | 1.27 s, 2.33 s, 990 MB | 10.17 | 5.57 | 4.48 |  |
| Mathlib.Topology.Algebra.Order.Field | 14.04 s, 13.73 s, 4260 MB | 1.35 s, 2.30 s, 928 MB | 10.39 | 5.97 | 4.59 |  |
| Init.Omega.LinearCombo | 2.07 s, 2.07 s, 469 MB | 0.16 s, 0.25 s, 115 MB | 12.58 | 8.12 | 4.08 | 14.33 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate | 2.23 s, 2.22 s, 755 MB | 0.18 s, 0.29 s, 172 MB | 12.70 | 7.72 | 4.39 | 11.21 |
| Mathlib.Topology.Order.LocalExtr | 33.04 s, 31.01 s, 3418 MB | 1.87 s, 2.42 s, 818 MB | 17.67 | 12.82 | 4.18 |  |
| Init.Data.Nat.Div.Lemmas | 4.54 s, 4.54 s, 560 MB | 0.23 s, 0.51 s, 131 MB | 20.06 | 8.95 | 4.28 | 14.93 |
| Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra | 69.23 s, 63.12 s, 5943 MB | 2.64 s, 4.22 s, 1220 MB | 26.21 | 14.96 | 4.87 |  |
| Lean.Data.Trie | 4.79 s, 4.78 s, 722 MB | 0.17 s, 0.22 s, 163 MB | 28.78 | 21.62 | 4.42 | 34.40 |
| **Geometric mean** | | | 7.82 | 5.81 | 3.98 | 14.38 |

## Library files of the sample, without compiled tactics

| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | Wall | CPU | Peak memory | Instructions |
| --- | --- | --- | --- | --- | --- | --- |
| Init.Data.Order.PackageFactories | 0.20 s, 0.19 s, 134 MB | 0.41 s, 0.53 s, 130 MB | 0.48 | 0.36 | 1.03 | 0.49 |
| Lean.PrivateName | 0.04 s, 0.03 s, 27 MB | 0.05 s, 0.06 s, 73 MB | 0.69 | 0.56 | 0.37 | 0.79 |
| Std.Do.Internal | 0.04 s, 0.04 s, 53 MB | 0.06 s, 0.05 s, 84 MB | 0.72 | 0.72 | 0.63 | 0.89 |
| Lean.Compiler.LCNF.Simp.Config | 0.03 s, 0.03 s, 31 MB | 0.05 s, 0.05 s, 78 MB | 0.74 | 0.69 | 0.40 | 0.89 |
| Mathlib.Algebra.Group.WithOne.Map | 0.55 s, 0.54 s, 706 MB | 0.73 s, 0.76 s, 673 MB | 0.76 | 0.72 | 1.05 |  |
| Mathlib.Order.Monotone.Odd | 0.50 s, 0.50 s, 581 MB | 0.61 s, 0.65 s, 609 MB | 0.83 | 0.77 | 0.95 |  |
| Mathlib.Control.ULiftable | 0.65 s, 0.65 s, 823 MB | 0.73 s, 0.82 s, 686 MB | 0.88 | 0.78 | 1.20 |  |
| Mathlib.Basic.Nonempty | 0.33 s, 0.33 s, 385 MB | 0.38 s, 0.52 s, 453 MB | 0.89 | 0.64 | 0.85 |  |
| Mathlib.RingTheory.Ideal.Lattice | 0.76 s, 0.75 s, 866 MB | 0.85 s, 1.04 s, 805 MB | 0.89 | 0.72 | 1.08 |  |
| Mathlib.Deprecated.Aliases | 0.30 s, 0.29 s, 381 MB | 0.33 s, 0.32 s, 434 MB | 0.90 | 0.90 | 0.88 |  |
| Mathlib.Dynamics.FixedPoints.Defs | 0.39 s, 0.39 s, 468 MB | 0.44 s, 0.47 s, 488 MB | 0.90 | 0.83 | 0.96 |  |
| Std.Time.Time.Basic | 0.06 s, 0.06 s, 81 MB | 0.06 s, 0.06 s, 101 MB | 0.92 | 0.92 | 0.80 | 1.12 |
| Mathlib.Lean.Expr.ExtraRecognizers | 0.36 s, 0.35 s, 414 MB | 0.39 s, 0.39 s, 466 MB | 0.92 | 0.89 | 0.89 |  |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 0.74 s, 0.74 s, 930 MB | 0.80 s, 0.93 s, 761 MB | 0.92 | 0.79 | 1.22 |  |
| Mathlib.Control.Lawful | 0.33 s, 0.32 s, 385 MB | 0.35 s, 0.43 s, 447 MB | 0.93 | 0.76 | 0.86 |  |
| Mathlib.Logic.Function.CompTypeclasses | 0.33 s, 0.33 s, 394 MB | 0.35 s, 0.36 s, 451 MB | 0.95 | 0.91 | 0.87 |  |
| Std.Time | 0.09 s, 0.09 s, 128 MB | 0.10 s, 0.09 s, 144 MB | 0.96 | 0.97 | 0.89 | 1.21 |
| Lean.Data.Iterators.Producers | 0.06 s, 0.05 s, 79 MB | 0.06 s, 0.06 s, 92 MB | 0.97 | 0.97 | 0.86 | 1.17 |
| Init.Data.Queue | 0.08 s, 0.07 s, 67 MB | 0.08 s, 0.09 s, 107 MB | 0.98 | 0.85 | 0.62 | 1.21 |
| Mathlib.Util.CodeActions | 0.24 s, 0.23 s, 313 MB | 0.25 s, 0.24 s, 374 MB | 0.98 | 0.97 | 0.84 |  |
| Std.Sync.CancellationToken | 0.21 s, 0.21 s, 269 MB | 0.22 s, 0.25 s, 244 MB | 1.00 | 0.84 | 1.10 | 1.18 |
| Std.Data.TreeSet.Raw | 0.09 s, 0.09 s, 142 MB | 0.09 s, 0.08 s, 155 MB | 1.01 | 1.04 | 0.92 | 1.31 |
| Init.Data.Nat.Power2.Basic | 0.08 s, 0.08 s, 70 MB | 0.07 s, 0.09 s, 103 MB | 1.04 | 0.85 | 0.68 | 1.23 |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 0.36 s, 0.35 s, 385 MB | 0.34 s, 0.37 s, 452 MB | 1.05 | 0.95 | 0.85 |  |
| Init.Data.Range.Polymorphic.Stream | 0.08 s, 0.08 s, 84 MB | 0.08 s, 0.08 s, 107 MB | 1.05 | 0.93 | 0.79 | 1.27 |
| Lean.Declaration | 0.34 s, 0.33 s, 376 MB | 0.31 s, 0.49 s, 183 MB | 1.08 | 0.68 | 2.06 | 1.07 |
| Lean.PrettyPrinter.Delaborator | 0.14 s, 0.14 s, 205 MB | 0.12 s, 0.12 s, 199 MB | 1.14 | 1.17 | 1.03 | 1.48 |
| Init.Hints | 0.06 s, 0.06 s, 66 MB | 0.06 s, 0.05 s, 87 MB | 1.15 | 1.16 | 0.75 | 1.42 |
| Std.Internal.ForIn.Basic | 0.09 s, 0.09 s, 93 MB | 0.08 s, 0.09 s, 111 MB | 1.15 | 1.02 | 0.83 | 1.37 |
| Mathlib.ModelTheory.Algebra.Field.CharP | 1.25 s, 1.24 s, 1285 MB | 1.07 s, 1.15 s, 1009 MB | 1.16 | 1.08 | 1.27 |  |
| Lean.HeadIndex | 0.15 s, 0.15 s, 164 MB | 0.13 s, 0.16 s, 158 MB | 1.16 | 0.89 | 1.03 | 1.22 |
| Init.Data.String.Hashable | 0.08 s, 0.08 s, 82 MB | 0.07 s, 0.07 s, 108 MB | 1.18 | 1.12 | 0.76 | 1.46 |
| Std.Net | 0.08 s, 0.07 s, 107 MB | 0.07 s, 0.06 s, 104 MB | 1.19 | 1.19 | 1.03 | 1.47 |
| Lean.Meta.Tactic.BVDecide.Reflect | 0.23 s, 0.22 s, 329 MB | 0.19 s, 0.19 s, 303 MB | 1.20 | 1.19 | 1.09 | 1.62 |
| Std.Async.ContextAsync | 0.38 s, 0.37 s, 430 MB | 0.28 s, 0.35 s, 282 MB | 1.35 | 1.07 | 1.52 | 1.45 |
| Lean.ToLevel | 0.12 s, 0.12 s, 153 MB | 0.09 s, 0.08 s, 147 MB | 1.43 | 1.40 | 1.04 | 1.83 |
| Mathlib.LinearAlgebra.Matrix.Diagonal | 2.03 s, 2.02 s, 1799 MB | 1.32 s, 1.52 s, 1098 MB | 1.53 | 1.33 | 1.64 |  |
| Std.Sync.Basic | 0.10 s, 0.10 s, 109 MB | 0.06 s, 0.06 s, 104 MB | 1.55 | 1.55 | 1.05 | 1.83 |
| Std.Async.UDP | 0.23 s, 0.22 s, 267 MB | 0.15 s, 0.16 s, 170 MB | 1.57 | 1.38 | 1.58 | 1.84 |
| Std.Sync.StreamMap | 0.29 s, 0.28 s, 359 MB | 0.17 s, 0.20 s, 240 MB | 1.65 | 1.39 | 1.49 | 1.93 |
| Lean.Util.CollectLevelParams | 0.20 s, 0.20 s, 229 MB | 0.12 s, 0.13 s, 157 MB | 1.69 | 1.49 | 1.46 | 2.03 |
| Lean.Meta.Tactic.Grind.VarRename | 0.20 s, 0.20 s, 234 MB | 0.11 s, 0.12 s, 151 MB | 1.79 | 1.63 | 1.55 | 2.23 |
| Mathlib.Lean.Meta.RefinedDiscrTree | 0.68 s, 0.68 s, 706 MB | 0.37 s, 0.40 s, 456 MB | 1.82 | 1.67 | 1.55 |  |
| Mathlib.Lean.Meta | 0.77 s, 0.77 s, 689 MB | 0.42 s, 0.46 s, 460 MB | 1.86 | 1.67 | 1.50 |  |
| Mathlib.Probability.Kernel.SetIntegral | 2.56 s, 2.56 s, 2429 MB | 1.34 s, 1.35 s, 1390 MB | 1.92 | 1.90 | 1.75 |  |
| Lean.SubExpr | 0.48 s, 0.48 s, 469 MB | 0.24 s, 0.31 s, 209 MB | 2.05 | 1.53 | 2.24 | 2.29 |
| Std.Sat.AIG.CachedGates | 0.26 s, 0.25 s, 309 MB | 0.11 s, 0.12 s, 146 MB | 2.42 | 2.12 | 2.12 | 2.69 |
| Lean.Compiler.LCNF.Renaming | 0.44 s, 0.43 s, 447 MB | 0.16 s, 0.17 s, 199 MB | 2.70 | 2.51 | 2.25 | 3.16 |
| Std.Data.HashSet.RawDecidableEquiv | 0.22 s, 0.21 s, 254 MB | 0.08 s, 0.07 s, 124 MB | 2.82 | 2.87 | 2.05 | 3.61 |
| Lean.Namespace | 0.48 s, 0.47 s, 497 MB | 0.17 s, 0.17 s, 178 MB | 2.85 | 2.77 | 2.79 | 3.29 |
| Lean.InternalExceptionId | 0.25 s, 0.25 s, 310 MB | 0.09 s, 0.09 s, 129 MB | 2.88 | 2.63 | 2.39 | 3.50 |
| Std.Data.DTreeMap.Iterator | 0.28 s, 0.28 s, 311 MB | 0.10 s, 0.10 s, 160 MB | 2.89 | 2.73 | 1.94 | 3.59 |
| Lean.Language.Util | 0.51 s, 0.50 s, 496 MB | 0.16 s, 0.16 s, 196 MB | 3.09 | 3.15 | 2.54 | 3.76 |
| Lean.ProjFns | 0.43 s, 0.43 s, 431 MB | 0.14 s, 0.15 s, 180 MB | 3.12 | 2.76 | 2.40 | 3.72 |
| Lean.AutoDecl | 0.45 s, 0.44 s, 451 MB | 0.14 s, 0.14 s, 189 MB | 3.19 | 3.21 | 2.38 | 3.96 |
| Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas | 0.75 s, 0.75 s, 655 MB | 0.21 s, 0.21 s, 190 MB | 3.58 | 3.52 | 3.45 | 4.24 |
| Lean.AuxRecursor | 0.44 s, 0.44 s, 456 MB | 0.12 s, 0.14 s, 178 MB | 3.66 | 3.15 | 2.56 | 4.43 |
| Lean.OriginalConstKind | 0.39 s, 0.39 s, 420 MB | 0.10 s, 0.10 s, 171 MB | 3.78 | 3.74 | 2.45 | 4.85 |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0.69 s, 0.68 s, 704 MB | 0.17 s, 0.19 s, 237 MB | 4.12 | 3.68 | 2.97 | 4.47 |
| Lean.Meta.Tactic.Grind.Order | 0.63 s, 0.62 s, 641 MB | 0.14 s, 0.15 s, 208 MB | 4.35 | 4.05 | 3.08 | 4.99 |
| Lean.Modifiers | 0.43 s, 0.42 s, 427 MB | 0.10 s, 0.09 s, 167 MB | 4.43 | 4.48 | 2.56 | 5.52 |
| **Geometric mean** | | | 1.44 | 1.31 | 1.27 | 1.94 |

## Long library files, without compiled tactics

| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | Wall | CPU | Peak memory | Instructions |
| --- | --- | --- | --- | --- | --- | --- |
| Init.MetaTypes | 0.09 s, 0.09 s, 87 MB | 0.17 s, 0.22 s, 94 MB | 0.55 | 0.40 | 0.93 | 0.60 |
| Mathlib.Algebra.Ring.InjSurj | 1.11 s, 1.10 s, 953 MB | 1.60 s, 2.03 s, 585 MB | 0.69 | 0.54 | 1.63 |  |
| Init.Data.Iterators.Combinators.Monadic.FilterMap | 0.15 s, 0.15 s, 135 MB | 0.17 s, 0.23 s, 121 MB | 0.86 | 0.63 | 1.11 | 0.88 |
| Lean.Compiler.LCNF.JoinPoints | 0.66 s, 0.65 s, 613 MB | 0.67 s, 0.88 s, 234 MB | 0.97 | 0.74 | 2.62 | 0.90 |
| Lean.Elab.PreDefinition.PartialFixpoint.Induction | 0.76 s, 0.76 s, 683 MB | 0.77 s, 0.99 s, 310 MB | 1.00 | 0.76 | 2.20 | 0.94 |
| Lean.Elab.Parallel | 0.63 s, 0.62 s, 600 MB | 0.61 s, 0.82 s, 290 MB | 1.02 | 0.76 | 2.07 | 0.91 |
| Lean.Server.ProtocolOverview | 0.58 s, 0.57 s, 575 MB | 0.26 s, 0.28 s, 316 MB | 2.22 | 2.07 | 1.82 | 2.84 |
| **Geometric mean** | | | 0.96 | 0.74 | 1.67 | 1.03 |

## The build of `make build`

The same commit without Lean's code translated ahead of time, on the small files only. The tactics are as slow as in the shipped build.

### Small files

| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | Wall | CPU | Peak memory | Instructions |
| --- | --- | --- | --- | --- | --- | --- |
| Dependencies.lean | 0.16 s, 0.15 s, 331 MB | 0.17 s, 0.17 s, 402 MB | 0.92 | 0.89 | 0.82 | 1.22 |
| Apply.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.92 | 0.90 | 0.83 | 1.23 |
| ImplicitBinder.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 398 MB | 0.92 | 0.91 | 0.83 | 1.24 |
| Implicit.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 398 MB | 0.92 | 0.90 | 0.83 | 1.23 |
| Tactic.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.93 | 0.91 | 0.83 | 1.23 |
| Explicit.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 399 MB | 0.93 | 0.90 | 0.83 | 1.23 |
| Term.lean | 0.16 s, 0.15 s, 330 MB | 0.17 s, 0.17 s, 398 MB | 0.93 | 0.92 | 0.83 | 1.24 |
| Let.lean | 0.16 s, 0.16 s, 330 MB | 0.17 s, 0.17 s, 398 MB | 0.93 | 0.92 | 0.83 | 1.23 |
| Simp.lean | 0.17 s, 0.17 s, 340 MB | 0.18 s, 0.19 s, 403 MB | 0.95 | 0.91 | 0.84 | 1.29 |
| Decide.lean | 0.18 s, 0.17 s, 335 MB | 0.18 s, 0.18 s, 403 MB | 1.01 | 0.96 | 0.83 | 1.31 |
| SharedName.lean | 1.27 s, 1.27 s, 502 MB | 0.17 s, 0.17 s, 401 MB | 7.36 | 7.42 | 1.25 | 9.65 |
| **Geometric mean** | | | 1.13 | 1.10 | 0.86 | 1.50 |

### Files with compiled tactics

| File | `loeb check` wall, CPU, memory | `lean` wall, CPU, memory | Wall | CPU | Peak memory | Instructions |
| --- | --- | --- | --- | --- | --- | --- |
| Grind.lean | 1.17 s, 1.17 s, 847 MB | 0.18 s, 0.18 s, 407 MB | 6.62 | 6.36 | 2.08 | 10.68 |
| Omega.lean | 1.83 s, 1.82 s, 904 MB | 0.20 s, 0.21 s, 405 MB | 9.32 | 8.61 | 2.23 | 13.44 |
| **Geometric mean** | | | 7.85 | 7.40 | 2.15 | 11.98 |
