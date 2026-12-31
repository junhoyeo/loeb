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

## Not complete

All five stop at the same limit: `module_expr` in `elab/module_expr.blood` refuses an expression
that is nested deeper than 512 ("deep compacted expression"). With this limit lifted, for a
measurement only, the kernel accepts all declarations of the five.

| Module | Declarations not checked |
| --- | ---: |
| Mathlib.CategoryTheory.Localization.Quadrifunctor | 2 |
| Mathlib.Data.Int.Fib.Lemmas | 2 |
| Mathlib.CategoryTheory.Triangulated.Triangulated | 8 |
| Mathlib.RingTheory.Spectrum.Prime.ChevalleyComplexity | 5 |
| Mathlib.Analysis.Complex.ExponentialBounds | 6 |

## Steps and memory

The kernel gets 6,000,000 steps for a declaration. 15 modules have declarations that need more,
and ran again with 100,000,000. This is not the largest number of Lean and Mathlib: the first pass
reads only the public part of the imports, where fewer definitions unfold.
`PresheafOfModules.freeObj._proof_2` needs 1,395,883 steps there and 45,589,145 with the private
parts. A run of all modules with the private parts is under way.

Eight modules need more than 3 GB:

| Module | Peak, MiB |
| --- | ---: |
| Mathlib.NumberTheory.NumberField.Cyclotomic.Ideal | 4,577 |
| Mathlib.NumberTheory.FLT.Three | 4,257 |
| Mathlib.NumberTheory.NumberField.Cyclotomic.Three | 4,190 |
| Mathlib.NumberTheory.NumberField.CMField | 3,910 |
| Mathlib.NumberTheory.Height.NumberField | 3,802 |
| Mathlib.NumberTheory.NumberField.Ideal.Asymptotics | 3,739 |
| Mathlib.AlgebraicGeometry.Sites.ElladicCohomology | 3,797 |
| Mathlib.NumberTheory.NumberField.Units.DirichletTheorem | 3,442 |

## How it ran

Six passes, each over what the one before it left: `--public` over all modules, the private parts
of the imports, the modules with unsafe or partial declarations, those with mutual inductive types
(after `2de06a2`), more memory, more steps. The CPU time is the sum of the passes.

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
