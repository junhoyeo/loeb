# All modules of Lean 4.35.0 and Mathlib

Löb's kernel against the declarations of the 11,595 compiled modules of Lean 4.35.0, Mathlib and
its packages. It rejects none. 11,590 modules are complete, and 828,163 of 828,186 declarations
are accepted, with all 5,423 unsafe and partial ones. A reader limit keeps the other 23 from the kernel.

| Part | Modules | Run | Complete | Accepted | Rejected | Unsupported | Out of steps | Memory / time | Unsafe accepted | Partial accepted | Unsafe and partial left out | CPU h | CPU s per 1,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lean | 2,546 | 2,546 | 2,546 | 219,486 | 0 | 0 | 0 | 0 / 0 | 580 | 3,128 | 0 | 0.73 | 12.0 |
| Mathlib and packages | 9,049 | 9,049 | 9,044 | 608,677 | 0 | 23 | 0 | 0 / 0 | 247 | 1,468 | 0 | 4.23 | 25.0 |
| Init | 653 | 653 | 653 | 66,100 | 0 | 0 | 0 | 0 / 0 | 79 | 522 | 0 | 0.04 | 2.2 |
| Lake | 164 | 164 | 164 | 11,035 | 0 | 0 | 0 | 0 / 0 | 40 | 75 | 0 | 0.05 | 17.5 |
| Lean | 1,227 | 1,227 | 1,227 | 91,017 | 0 | 0 | 0 | 0 / 0 | 441 | 2,200 | 0 | 0.59 | 23.2 |
| Std | 494 | 494 | 494 | 51,032 | 0 | 0 | 0 | 0 / 0 | 16 | 317 | 0 | 0.05 | 3.2 |
| Aesop | 132 | 132 | 132 | 6,494 | 0 | 0 | 0 | 0 / 0 | 120 | 61 | 0 | 0.06 | 33.6 |
| Batteries | 195 | 195 | 195 | 10,795 | 0 | 0 | 0 | 0 / 0 | 50 | 262 | 0 | 0.04 | 13.9 |
| Cache | 18 | 18 | 18 | 816 | 0 | 0 | 0 | 0 / 0 | 0 | 7 | 0 | 0.00 | 9.2 |
| ImportGraph | 35 | 35 | 35 | 1,786 | 0 | 0 | 0 | 0 / 0 | 0 | 9 | 0 | 0.01 | 20.6 |
| LeanSearchClient | 4 | 4 | 4 | 202 | 0 | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 0.00 | 19.7 |
| Mathlib | 8,625 | 8,625 | 8,620 | 586,150 | 0 | 23 | 0 | 0 / 0 | 68 | 1,073 | 0 | 4.10 | 25.2 |
| Plausible | 13 | 13 | 13 | 620 | 0 | 0 | 0 | 0 / 0 | 2 | 11 | 0 | 0.00 | 26.0 |
| ProofWidgets | 13 | 13 | 13 | 1,179 | 0 | 0 | 0 | 0 / 0 | 5 | 8 | 0 | 0.01 | 21.8 |
| Qq | 14 | 14 | 14 | 635 | 0 | 0 | 0 | 0 / 0 | 2 | 37 | 0 | 0.01 | 40.7 |
| other tools | 8 | 8 | 8 | 302 | 0 | 0 | 0 | 0 / 0 | 4 | 14 | 0 | 0.00 | 32.0 |

A module is complete when the kernel accepted all its declarations and their number equals the
one in the header of the `.olean` file, which another program reads. The theorems and opaque
declarations of an import are trusted there, because the run of their own module checks them.
Lean has 2,546 modules here with `LeanExport` and its three parts, which are in the toolchain too.
Without these four it is 2,542 modules with 3,694 unsafe and partial declarations.

## Not complete

All five stop at the same limit: `module_expr` in `elab/module_expr.blood` refuses an expression
that is nested deeper than 512 ("deep compacted expression"). With this limit lifted, for a
measurement only, the kernel accepts all declarations of the five.

`4b45528` reads such expressions without recursion. With a normal build of `731088c`, which has it, all
five modules are complete. That build leaves out unsafe and partial declarations, here two partial
ones in ChevalleyComplexity, which the runs above accepted.

| Module | Declarations not checked |
| --- | ---: |
| Mathlib.CategoryTheory.Localization.Quadrifunctor | 2 |
| Mathlib.Data.Int.Fib.Lemmas | 2 |
| Mathlib.CategoryTheory.Triangulated.Triangulated | 8 |
| Mathlib.RingTheory.Spectrum.Prime.ChevalleyComplexity | 5 |
| Mathlib.Analysis.Complex.ExponentialBounds | 6 |

## Steps and memory

One more pass measured the steps of the kernel: all 11,595 modules, with the private parts of the
imports and 100,000,000 steps for a declaration. No declaration ran out of steps.

| More steps than | Declarations |
| ---: | ---: |
| 6,000,000 (the limit of `loeb check`) | 52, in 15 modules |
| 10,000,000 | 16 |
| 20,000,000 | 8 |
| 30,000,000 | 4 |
| 50,000,000 | 1 |

The eight largest, each in its own module:

| Steps | Declaration | Module |
| ---: | --- | --- |
| 51,933,606 | `CategoryTheory.instIsIsoIndCoimageImageComparison` | Mathlib.CategoryTheory.Abelian.Indization |
| 45,589,145 | `PresheafOfModules.freeObj._proof_2` | Mathlib.Algebra.Category.ModuleCat.Presheaf.Free |
| 41,186,533 | `AlgebraicGeometry.Proj.awayι_comp_map` | Mathlib.AlgebraicGeometry.ProjectiveSpectrum.Functor |
| 32,104,419 | `Polynomial.iterate_derivative_derivative_mul_X` | Mathlib.Algebra.Polynomial.Derivative |
| 27,809,640 | `CategoryTheory.Sheaf.H.longSequence_exact` | Mathlib.CategoryTheory.Sites.SheafCohomology.ExactSequences |
| 25,805,728 | `MayerVietorisSquare.biprodAddEquiv_symm_biprodIsoProd_hom_toBiprod_apply` | Mathlib.CategoryTheory.Sites.SheafCohomology.MayerVietoris |
| 21,104,568 | `MayerVietorisSquare.sequenceIso._proof_5` | Mathlib.CategoryTheory.Sites.SheafCohomology.MayerVietoris |
| 21,098,370 | `MayerVietorisSquare.sequenceIso._proof_2` | Mathlib.CategoryTheory.Sites.SheafCohomology.MayerVietoris |

The names that start with `MayerVietorisSquare` are in `CategoryTheory.GrothendieckTopology`.
The number depends on what the kernel sees of the imports. With only the public parts
`PresheafOfModules.freeObj._proof_2` needs 1,395,883 steps.

42 modules needed more than 3 GB. The largest was Mathlib.NumberTheory.NumberField.Cyclotomic.Galois
with 4,356 MiB, and the limit was 5,120 MiB.

The binary of this pass is for measurement only, and no branch has it: commit `4e2f80d` with a
counter, and with the reader limit of the last section lifted. It accepted all 828,186 declarations
in 14.3 hours of CPU. SHA-256: `a5f8e7fa14d84fbedbef614e8f96325689501222a300a858872ca211e687a722`.

## How it ran

Six passes, each over what the one before it left: `--public` over all modules, the private parts
of the imports, the modules with unsafe or partial declarations, those with mutual inductive types
(after `2de06a2`), more memory, more steps. The CPU time is the sum of the passes, without the one that measured steps.

| Passes | Commit of the binary | SHA-256 |
| --- | --- | --- |
| 1 and 2 | `ae3023781c3d98d46e7770e4b4593fa683464648` | `39f5864c5344f6edaa684acc064e60946629c633865878a5f765798666fe0d7c` |
| 3 to 6 | `4e2f80d539ca952a48c06868d152a867c7600548` | `8fa320c6de101e9b7475d41ae4aa5c9249563b47b34868925bb5c17ab87a576c` |

The second binary has the kernel of `kernel/safety`, which is not reviewed yet, and is on the branch
`verify/replay-unsafe`. The first pass alone reported rejections in 101 modules, because the public
part of an import hides definitions that a private declaration needs. The second pass accepted all of these modules.

`leanchecker` of Lean 4.35.0 on 50 random modules that no other module imports, 4,091 declarations:
121 s of CPU, and 124 s in the passes here. `lean_probe`, a second program with the same kernel,
accepted the same number of safe declarations in all 240 modules that both completed.

## Unsafe and partial declarations

5,423 declarations are unsafe or partial. The first two passes left them out, and the third one
checked them with the kernel of `kernel/safety`:

| | Declarations | Partial | Unsafe |
| --- | ---: | ---: | ---: |
| Lean (2,546 modules) | 219,486 | 3,128 | 580 |
| Mathlib and packages (9,049 modules) | 608,700 | 1,468 | 247 |
| Total | 828,186 | 4,596 | 827 |

Lean's kernel type-checks them when a file is compiled (`environment.cpp`, v4.35.0). `leanchecker`
skips them (`Lean/Replay.lean`), so it is no reference for them.
All partial ones are definitions, 4,538 of them `_unsafe_rec`. The unsafe ones are 765
definitions, 16 opaque declarations, 8 axioms, and 8 inductive types with 11 constructors and
19 recursors.

The kernel needed three rules for them:

| What the kernel needs | Lean | Declarations that need it |
| --- | --- | ---: |
| The body is checked when the header is already in the environment, for one definition or for a block | `add_definition` for unsafe ones, `add_mutual` | 4,645 (4,596 partial, 49 unsafe), 832 of them with several names in `DefinitionVal.all` |
| A safety for each declaration and for the check: a safe declaration must not use an unsafe or partial one, a partial one must not use an unsafe one | `infer_constant` | all; 770 definitions mention another unsafe or partial declaration |
| Unsafe inductive types, without the check of positivity | `add_inductive`, `m_is_unsafe` | 38 (8 types, 11 constructors, 19 recursors) |

Only 40 need nothing but the mark (16 definitions, 16 opaque declarations and 8 axioms).

```sh
python3 bench/replay/all_run.py .build/data/plan.json --files > .build/data/files.txt
lean --run bench/replay/all_unsafe.lean .build/data/files.txt > .build/data/unsafe.jsonl
```
