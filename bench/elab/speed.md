# The speed of Löb against Lean

Every number here is of `loeb-elab`, the internal driver, and "Löb" means it. `loeb check`, the command for users, is
slower: see `speed-check.md`.

Bases 8e29d78 and 86ec84a (which maps files into memory), Lean 4.35.0, Mathlib v4.35.0, Blood 0.0.28
(`--release`). MacBook Pro with M1 Pro (10 cores, 32 GB), macOS 26.6.2. `A → B` means the first and the second base.

**Löb is not faster than Lean in general.** On 40 library files that it completes without
compiled tactics, it needs 0.89 → 0.87 of Lean's wall time, 0.76 → 0.75 of its CPU time and 1.02 → 1.02
of its instructions (geometric means, Lean as users run it), and 3.13 → 1.27 times its memory. With the
switches that take work away from Lean, the wall time is 0.94 → 0.93. A plain file of a user without
the `module` header takes 1.37 → 1.35 times as long as in Lean. As soon as a file needs `omega`,
`grind` or `nlinarith`, Löb is 16 to 27 times slower. Of 20 long files that it
completes, the 18 without such tactics need 0.52 of Lean's wall time, the two with them 8 and 32 times as much.

The newer base 084f0c6 was compared with 86ec84a command by command: see `speed-slower.md`.

## Which files allow a claim

`speed_sample.py` runs 180 files: the 80 of `library-sample.json` and 100 more of Lean (25), Std (25)
and Mathlib (50), drawn with the seed 270127 and frozen in `speed-sample.json`. A file qualifies when
`loeb-elab` finishes every command and every declaration has Lean's own term. That holds for 41 → 53
files. The tables compare the 41 of the first base: 40 without the machine for compiled tactics, and
`Mathlib.FieldTheory.IntermediateField.Algebraic` with it. All 41 still qualify on the second base. They
are short: they say more about the import than about the elaboration.

`loeb check`, the command for users, is stricter: on both bases it accepts only 13 of these 40 files. The
others stop with "not supported yet", most often at the check that a definition is computable. It rejects
`Lean.Namespace` at 20:1 ("type class instance expected"), which Lean accepts: a wrong verdict.

## How it is measured

`speed.py` runs the programs in turns, five times, after one run that is not counted and fills the
file cache. The tables show medians. The other engineers started no build or test, but the
owner's own programs ran. Between the fastest and the slowest of five runs, the instructions differ by
0.4% and the wall time by 5.2% (medians). In a tenth of the cases the wall time differs by over 10%, so
a ratio of wall times between 0.95 and 1.05 says nothing.

- *Lean* is `lean FILE`, for Mathlib with the options and linters of its lakefile.
- *Lean reduced* has `linter.all=false` and `compiler.postponeCompile=true`. The second acts only on
  files with the `module` header.
- *Footprint* is the peak memory of the process itself, without mapped files. *Resident* also has the
  pages of mapped files that were touched, which other processes share.
- The ratios are Löb divided by Lean, both measured with each base: below 1, Löb is faster.
- In the median, the import is 88% of the instructions of the reduced Lean and 71% of Löb's.

What is not equal work:

- Lean compiles definitions, runs linters and builds the info trees of the editor. No option stops the
  compiler for files without `module`. Löb does none of this.
- Lean uses several threads and Löb one. Compare the wall time for the user, the CPU time for the work.
- Löb's kernel also checks the imported declarations that a term depends on. Lean trusts them.
- `loeb-elab` prints every term as JSON and does not report the axioms and the unchecked imports.
- On both bases Löb scans every object of every imported `.olean` file. Lean reads what it needs.

## Files without compiled tactics

| File | `loeb-elab` wall | Lean wall | Wall, ratio | CPU, ratio | Instructions, ratio | `loeb-elab` footprint | Lean footprint | `loeb-elab` resident | Lean resident |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Apply.lean | 0.255 → 0.246 s | 0.177 s | 1.34 → 1.39 | 1.35 → 1.38 | 1.85 → 1.75 | 435 → 134 MB | 78 MB | 465 → 168 MB | 399 MB |
| Dependencies.lean | 0.250 → 0.244 s | 0.183 s | 1.35 → 1.33 | 1.33 → 1.34 | 1.85 → 1.73 | 435 → 131 MB | 79 MB | 465 → 166 MB | 402 MB |
| Tactic.lean | 0.255 → 0.252 s | 0.184 s | 1.36 → 1.37 | 1.34 → 1.37 | 1.86 → 1.75 | 435 → 139 MB | 78 MB | 465 → 173 MB | 399 MB |
| Term.lean | 0.255 → 0.249 s | 0.189 s | 1.42 → 1.32 | 1.40 → 1.32 | 1.87 → 1.75 | 435 → 131 MB | 78 MB | 464 → 165 MB | 398 MB |
| Init.Data.Queue | 0.050 → 0.047 s | 0.080 s | 0.59 → 0.59 | 0.50 → 0.51 | 0.66 → 0.69 | 57 → 32 MB | 28 MB | 64 → 61 MB | 107 MB |
| Init.Data.Range.Polymorphic.Stream | 0.046 → 0.044 s | 0.077 s | 0.60 → 0.58 | 0.51 → 0.48 | 0.64 → 0.65 | 63 → 33 MB | 29 MB | 71 → 64 MB | 107 MB |
| Init.Data.String.Hashable | 0.052 → 0.049 s | 0.071 s | 0.69 → 0.68 | 0.64 → 0.63 | 0.79 → 0.81 | 65 → 32 MB | 29 MB | 73 → 65 MB | 108 MB |
| Init.Grind.Homo.Int8 | 0.061 → 0.059 s | 0.075 s | 0.79 → 0.78 | 0.77 → 0.77 | 0.93 → 0.94 | 88 → 37 MB | 32 MB | 99 → 84 MB | 113 MB |
| Init.Grind.Homo.UInt8 | 0.061 → 0.058 s | 0.075 s | 0.76 → 0.77 | 0.74 → 0.76 | 0.91 → 0.92 | 88 → 38 MB | 33 MB | 99 → 84 MB | 114 MB |
| Lean.AutoDecl | 0.203 → 0.190 s | 0.146 s | 1.36 → 1.30 | 1.34 → 1.29 | 1.72 → 1.73 | 191 → 81 MB | 48 MB | 217 → 164 MB | 189 MB |
| Lean.AuxRecursor | 0.189 → 0.185 s | 0.123 s | 1.47 → 1.51 | 1.23 → 1.30 | 1.81 → 1.85 | 188 → 80 MB | 45 MB | 225 → 169 MB | 178 MB |
| Lean.Compiler.LCNF.Simp.Config | 0.019 → 0.021 s | 0.053 s | 0.39 → 0.40 | 0.34 → 0.35 | 0.39 → 0.42 | 24 → 20 MB | 18 MB | 28 → 34 MB | 78 MB |
| Lean.HeadIndex | 0.112 → 0.106 s | 0.134 s | 0.81 → 0.79 | 0.61 → 0.62 | 0.81 → 0.81 | 134 → 55 MB | 41 MB | 155 → 119 MB | 158 MB |
| Lean.ImportingFlag | 0.063 → 0.059 s | 0.076 s | 0.79 → 0.78 | 0.69 → 0.70 | 0.88 → 0.89 | 71 → 37 MB | 30 MB | 88 → 74 MB | 111 MB |
| Lean.InternalExceptionId | 0.088 → 0.084 s | 0.088 s | 0.94 → 0.96 | 0.83 → 0.86 | 1.10 → 1.15 | 109 → 52 MB | 32 MB | 141 → 109 MB | 129 MB |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0.259 → 0.242 s | 0.161 s | 1.45 → 1.50 | 1.27 → 1.33 | 1.71 → 1.71 | 255 → 97 MB | 61 MB | 298 → 210 MB | 237 MB |
| Lean.Meta.Tactic.Grind.Order | 0.234 → 0.223 s | 0.140 s | 1.53 → 1.59 | 1.43 → 1.46 | 1.86 → 1.87 | 219 → 86 MB | 54 MB | 262 → 189 MB | 208 MB |
| Lean.Meta.Tactic.Grind.VarRename | 0.099 → 0.092 s | 0.110 s | 0.85 → 0.83 | 0.77 → 0.75 | 1.00 → 1.00 | 119 → 53 MB | 37 MB | 133 → 107 MB | 152 MB |
| Lean.Modifiers | 0.163 → 0.153 s | 0.097 s | 1.59 → 1.58 | 1.59 → 1.58 | 2.09 → 2.10 | 164 → 69 MB | 42 MB | 184 → 141 MB | 167 MB |
| Lean.Namespace | 0.197 → 0.180 s | 0.168 s | 1.11 → 1.07 | 1.06 → 1.04 | 1.30 → 1.31 | 174 → 78 MB | 46 MB | 195 → 152 MB | 178 MB |
| Lean.OriginalConstKind | 0.183 → 0.171 s | 0.103 s | 1.66 → 1.66 | 1.61 → 1.63 | 2.12 → 2.16 | 186 → 79 MB | 42 MB | 222 → 167 MB | 171 MB |
| Lean.ParserCompiler.Attribute | 0.235 → 0.223 s | 0.156 s | 1.41 → 1.43 | 1.31 → 1.34 | 1.75 → 1.79 | 238 → 93 MB | 52 MB | 291 → 204 MB | 203 MB |
| Lean.PrivateName | 0.022 → 0.021 s | 0.052 s | 0.38 → 0.40 | 0.29 → 0.31 | 0.38 → 0.40 | 16 → 16 MB | 15 MB | 20 → 26 MB | 72 MB |
| Lean.ProjFns | 0.182 → 0.167 s | 0.139 s | 1.20 → 1.21 | 1.04 → 1.06 | 1.49 → 1.50 | 167 → 71 MB | 45 MB | 188 → 145 MB | 180 MB |
| Lean.SubExpr | 0.243 → 0.226 s | 0.229 s | 0.95 → 0.99 | 0.70 → 0.72 | 1.07 → 1.09 | 225 → 100 MB | 59 MB | 266 → 196 MB | 209 MB |
| Lean.ToLevel | 0.094 → 0.085 s | 0.084 s | 1.00 → 1.00 | 0.96 → 0.98 | 1.21 → 1.20 | 128 → 49 MB | 36 MB | 148 → 112 MB | 147 MB |
| Mathlib.Basic.Nonempty | 0.247 → 0.238 s | 0.392 s | 0.63 → 0.61 | 0.33 → 0.32 | 0.57 → 0.56 | 368 → 106 MB | 139 MB | 415 → 245 MB | 457 MB |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 0.273 → 0.266 s | 0.368 s | 0.75 → 0.72 | 0.57 → 0.55 | 0.93 → 0.91 | 368 → 106 MB | 133 MB | 416 → 246 MB | 455 MB |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 0.749 → 0.676 s | 0.808 s | 0.92 → 0.84 | 0.68 → 0.62 | 0.95 → 0.90 | 1137 → 270 MB | 214 MB | 1394 → 811 MB | 764 MB |
| Mathlib.Control.ULiftable | 0.631 → 0.641 s | 0.863 s | 0.84 → 0.74 | 0.66 → 0.58 | 0.81 → 0.80 | 993 → 252 MB | 204 MB | 1232 → 740 MB | 689 MB |
| Mathlib.Dynamics.FixedPoints.Defs | 0.300 → 0.325 s | 0.527 s | 0.66 → 0.62 | 0.52 → 0.50 | 0.75 → 0.73 | 433 → 124 MB | 143 MB | 507 → 325 MB | 491 MB |
| Mathlib.Lean.Elab.Tactic.Basic | 0.323 → 0.358 s | 0.453 s | 0.83 → 0.79 | 0.77 → 0.72 | 1.02 → 1.00 | 392 → 132 MB | 136 MB | 440 → 285 MB | 462 MB |
| Mathlib.Lean.Meta.RefinedDiscrTree | 0.332 → 0.327 s | 0.389 s | 0.87 → 0.84 | 0.76 → 0.73 | 0.99 → 0.98 | 399 → 132 MB | 135 MB | 447 → 283 MB | 458 MB |
| Mathlib.Probability.Kernel.SetIntegral | 1.401 → 1.296 s | 1.362 s | 1.00 → 0.95 | 0.98 → 0.93 | 1.27 → 1.23 | 1647 → 438 MB | 352 MB | 1826 → 1115 MB | 1393 MB |
| Mathlib.RingTheory.Ideal.Lattice | 0.726 → 0.592 s | 0.883 s | 0.77 → 0.67 | 0.54 → 0.46 | 0.78 → 0.71 | 1029 → 222 MB | 225 MB | 1136 → 631 MB | 808 MB |
| Mathlib.Util.Tactic | 0.301 → 0.280 s | 0.366 s | 0.79 → 0.76 | 0.61 → 0.60 | 0.94 → 0.93 | 380 → 113 MB | 134 MB | 428 → 258 MB | 456 MB |
| Std.Async.ContextAsync | 0.245 → 0.236 s | 0.283 s | 0.82 → 0.83 | 0.65 → 0.66 | 0.89 → 0.90 | 312 → 108 MB | 82 MB | 349 → 236 MB | 282 MB |
| Std.Async.UDP | 0.093 → 0.104 s | 0.183 s | 0.62 → 0.57 | 0.52 → 0.50 | 0.68 → 0.68 | 110 → 50 MB | 52 MB | 129 → 98 MB | 170 MB |
| Std.Data.DTreeMap.Iterator | 0.148 → 0.143 s | 0.108 s | 1.39 → 1.32 | 1.28 → 1.25 | 1.71 → 1.72 | 155 → 70 MB | 42 MB | 169 → 140 MB | 160 MB |
| Std.Data.HashSet.RawDecidableEquiv | 0.084 → 0.082 s | 0.077 s | 1.04 → 1.06 | 1.04 → 1.06 | 1.33 → 1.39 | 101 → 47 MB | 32 MB | 113 → 93 MB | 123 MB |
| Std.Internal.ForIn.Basic | 0.059 → 0.057 s | 0.081 s | 0.69 → 0.70 | 0.59 → 0.61 | 0.77 → 0.79 | 69 → 38 MB | 31 MB | 76 → 70 MB | 111 MB |
| Std.Sat.AIG.CachedGates | 0.110 → 0.106 s | 0.106 s | 1.00 → 0.99 | 0.86 → 0.86 | 1.09 → 1.10 | 125 → 58 MB | 38 MB | 150 → 116 MB | 146 MB |
| Std.Sync.Basic | 0.052 → 0.049 s | 0.064 s | 0.78 → 0.76 | 0.76 → 0.76 | 0.88 → 0.89 | 68 → 34 MB | 29 MB | 85 → 68 MB | 104 MB |
| Std.Sync.StreamMap | 0.155 → 0.144 s | 0.176 s | 0.87 → 0.82 | 0.71 → 0.69 | 0.97 → 0.96 | 227 → 77 MB | 62 MB | 247 → 169 MB | 240 MB |

Löb / lean, geometric mean: wall_s 0.92 → 0.91 (27 → 28 of 44 below 1); cpu_s 0.80 → 0.80 (29 → 29 of 44 below 1); instructions 1.07 → 1.07 (23 → 22 of 44 below 1); footprint 3.30 → 1.31 (0 → 8 of 44 below 1); resident 0.98 → 0.69 (19 → 41 of 44 below 1).

Löb / lean_reduced, geometric mean: wall_s 0.97 → 0.96 (25 → 26 of 44 below 1); cpu_s 0.91 → 0.91 (28 → 29 of 44 below 1); instructions 1.20 → 1.20 (15 → 15 of 44 below 1); footprint 3.35 → 1.33 (0 → 8 of 44 below 1); resident 1.00 → 0.71 (18 → 40 of 44 below 1).

## Files with `omega`, `grind`, `simp`, `decide`

Four small files of five theorems each, and the one Mathlib file that qualifies on both bases, whose only heavy proof is
one `nlinarith`. Löb runs `simp` and `decide` itself; the other tactics start the machine.

| File | `loeb-elab` wall | Lean wall | Wall, ratio | CPU, ratio | Instructions, ratio | `loeb-elab` footprint | Lean footprint | `loeb-elab` resident | Lean resident |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 35.733 → 34.657 s | 2.025 s | 17.52 → 17.11 | 9.62 → 9.35 | 13.96 → 13.48 | 6289 → 4710 MB | 336 MB | 6582 → 6700 MB | 1205 MB |
| Decide.lean | 0.265 → 0.257 s | 0.184 s | 1.44 → 1.39 | 1.38 → 1.34 | 1.88 → 1.78 | 441 → 134 MB | 80 MB | 471 → 175 MB | 403 MB |
| Grind.lean | 3.268 → 2.810 s | 0.177 s | 16.84 → 15.91 | 16.31 → 15.32 | 29.31 → 24.80 | 1625 → 895 MB | 81 MB | 1654 → 1641 MB | 407 MB |
| Omega.lean | 5.538 → 5.136 s | 0.194 s | 26.08 → 26.50 | 24.16 → 24.38 | 35.25 → 36.37 | 1684 → 959 MB | 82 MB | 1713 → 1714 MB | 406 MB |
| Simp.lean | 0.260 → 0.252 s | 0.177 s | 1.43 → 1.42 | 1.40 → 1.37 | 1.91 → 1.78 | 444 → 139 MB | 80 MB | 474 → 181 MB | 403 MB |

Löb / lean, geometric mean: wall_s 6.92 → 6.78 (0 → 0 of 5 below 1); cpu_s 5.93 → 5.77 (0 → 0 of 5 below 1); instructions 8.76 → 8.26 (0 → 0 of 5 below 1); footprint 11.85 → 5.54 (0 → 0 of 5 below 1); resident 2.64 → 1.79 (0 → 2 of 5 below 1).

Löb / lean_reduced, geometric mean: wall_s 7.10 → 6.82 (0 → 0 of 5 below 1); cpu_s 6.15 → 5.87 (0 → 0 of 5 below 1); instructions 9.09 → 8.37 (0 → 0 of 5 below 1); footprint 11.90 → 5.56 (0 → 0 of 5 below 1); resident 2.65 → 1.79 (0 → 2 of 5 below 1).

No ratio for speed/CompiledTactics.lean, which both reject: `loeb-elab` gives no position, so it is not
known that both did the same work. Löb took 4.59 → 4.26 s, 1745 → 1016 MB.

## Long files

20 files of more than 500 lines that `loeb-elab` completes on 86ec84a, each with Lean's own terms, measured on 86ec84a like
the files above. They are the first 20 that qualify out of 1175 tried (of 1593 files of that length), taken in turns from
Init, Std, Lean and Mathlib. So they are files that Löb can do, not a sample of all long files: only
2 of the 18 without compiled tactics are from Mathlib, and many have short commands or much text.

Without compiled tactics (18 files, in sum 4.8 s against 9.4 s):

| File | Lines | Wall, `loeb-elab` / Lean | Ratio | Ratio, Lean reduced | CPU | Footprint |
| --- | --- | --- | --- | --- | --- | --- |
| Std.Time.Format.Modifier | 809 | 0.17 / 0.87 s | 0.20 | 0.49 | 0.16 | 1.02 |
| Init.Prelude | 6160 | 0.29 / 1.05 s | 0.27 | 0.29 | 0.15 | 1.12 |
| Init.Data.SInt.Basic | 2021 | 0.09 / 0.31 s | 0.30 | 0.32 | 0.18 | 0.72 |
| Init.Data.UInt.Basic | 1006 | 0.07 / 0.20 s | 0.35 | 0.36 | 0.23 | 0.82 |
| Lean.Compiler.LCNF.Simp.ConstantFold | 705 | 0.39 / 0.93 s | 0.42 | 0.62 | 0.29 | 1.52 |
| Std.Http.Protocol.H1.Parser | 548 | 0.28 / 0.67 s | 0.42 | 0.83 | 0.34 | 1.26 |
| Init.MetaTypes | 524 | 0.08 / 0.17 s | 0.45 | 0.56 | 0.32 | 2.47 |
| Lean.Compiler.LCNF.JoinPoints | 675 | 0.33 / 0.67 s | 0.50 | 0.75 | 0.38 | 1.90 |
| Lean.Elab.PreDefinition.PartialFixpoint.Induction | 543 | 0.40 / 0.76 s | 0.52 | 0.76 | 0.40 | 1.49 |
| Lean.Elab.Parallel | 664 | 0.34 / 0.61 s | 0.56 | 0.95 | 0.42 | 1.45 |
| Init.Data.Float.Float | 547 | 0.07 / 0.12 s | 0.61 | 0.62 | 0.47 | 1.01 |
| Init.Data.Float.Float32 | 563 | 0.07 / 0.12 s | 0.61 | 0.63 | 0.47 | 1.01 |
| Mathlib.Algebra.Ring.InjSurj | 523 | 1.00 / 1.60 s | 0.62 | 0.64 | 0.42 | 2.45 |
| Init.Data.Iterators.Combinators.Monadic.FilterMap | 554 | 0.11 / 0.17 s | 0.66 | 0.66 | 0.47 | 2.22 |
| Std.Data.TreeSet.Basic | 538 | 0.14 / 0.19 s | 0.74 | 0.87 | 0.50 | 1.57 |
| Mathlib.Tactic.CategoryTheory.Coherence.Datatypes | 504 | 0.44 / 0.57 s | 0.78 | 0.82 | 0.43 | 1.08 |
| Std.Data.ExtTreeSet.Basic | 570 | 0.17 / 0.19 s | 0.91 | 0.98 | 0.56 | 1.71 |
| Lean.Server.ProtocolOverview | 512 | 0.35 / 0.25 s | 1.37 | 1.47 | 1.28 | 1.35 |
| **Geometric mean** | | | 0.52 | 0.65 | 0.36 | 1.37 |

With compiled tactics (2 files, in sum 57.9 s against 3.6 s):

| File | Lines | Wall, `loeb-elab` / Lean | Ratio | Ratio, Lean reduced | CPU | Footprint |
| --- | --- | --- | --- | --- | --- | --- |
| Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv | 781 | 18.90 / 2.34 s | 8.06 | 8.20 | 3.74 | 14.64 |
| Mathlib.Topology.Order.LocalExtr | 577 | 39.02 / 1.24 s | 31.53 | 34.56 | 13.12 | 13.72 |
| **Geometric mean** | | | 15.94 | 16.83 | 7.01 | 14.18 |

## The import alone

`speed_imports.py`, medians of nine runs. A `module` file is the header of that Mathlib file, without a
command. Every cell is Löb 86ec84a / Löb 5b49d4a / Lean. 5b49d4a (`elab/perf`) checks an object of an imported file when it is
read, not all objects before; the difference also has everything else between the two commits.

| Header | CPU | Wall | Instructions | Footprint | Resident |
| --- | --- | --- | --- | --- | --- |
| module, Mathlib.Analysis.Calculus.TangentCone.Basic | 0.64 / 0.46 / 1.00 s | 0.65 / 0.47 / 1.00 s | 5.98 / 4.42 / 7.88 G | 220 / 187 / 264 MB | 657 / 693 / 971 MB |
| module, Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 0.62 / 0.44 / 0.94 s | 0.62 / 0.45 / 0.95 s | 5.77 / 4.14 / 7.13 G | 221 / 184 / 249 MB | 641 / 678 / 932 MB |
| module, Mathlib.Topology.Algebra.Order.Field | 0.63 / 0.47 / 0.99 s | 0.63 / 0.48 / 1.00 s | 5.50 / 3.98 / 6.92 G | 209 / 177 / 233 MB | 609 / 642 / 872 MB |
| module, Mathlib.Logic.Relation | 0.28 / 0.21 / 0.42 s | 0.28 / 0.22 / 0.43 s | 2.48 / 1.89 / 2.90 G | 110 / 83 / 133 MB | 274 / 287 / 453 MB |
| plain, Mathlib.Analysis.Calculus.TangentCone.Basic | 1.43 / 0.71 / 1.27 s | 1.44 / 0.72 / 1.28 s | 12.13 / 6.08 / 8.94 G | 367 / 248 / 282 MB | 539 / 958 / 1817 MB |
| plain, Mathlib.Logic.Relation | 0.66 / 0.31 / 0.52 s | 0.67 / 0.32 / 0.53 s | 5.65 / 2.74 / 3.55 G | 218 / 116 / 140 MB | 290 / 431 / 844 MB |
| plain, no import | 0.26 / 0.14 / 0.19 s | 0.26 / 0.14 / 0.19 s | 2.26 / 1.30 / 1.28 G | 135 / 61 / 77 MB | 168 / 182 / 394 MB |

Geometric mean against Lean: CPU 0.86 → 0.53, instructions 1.07 → 0.68, footprint 1.10 → 0.76, resident 0.51 → 0.61.

The same on 084f0c6, in a run of its own. Every cell is Löb 86ec84a / Löb 084f0c6 / Lean.

| Header | CPU | Wall | Instructions | Footprint | Resident |
| --- | --- | --- | --- | --- | --- |
| module, Mathlib.Analysis.Calculus.TangentCone.Basic | 0.66 / 0.48 / 1.04 s | 0.67 / 0.49 / 1.05 s | 5.97 / 4.37 / 7.69 G | 217 / 205 / 264 MB | 654 / 711 / 971 MB |
| module, Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 0.65 / 0.47 / 0.97 s | 0.65 / 0.47 / 0.97 s | 5.77 / 4.22 / 7.13 G | 223 / 203 / 249 MB | 643 / 697 / 932 MB |
| module, Mathlib.Topology.Algebra.Order.Field | 0.61 / 0.44 / 0.92 s | 0.61 / 0.45 / 0.92 s | 5.49 / 4.04 / 6.90 G | 207 / 193 / 233 MB | 607 / 658 / 871 MB |
| module, Mathlib.Logic.Relation | 0.27 / 0.20 / 0.40 s | 0.27 / 0.21 / 0.40 s | 2.47 / 1.90 / 2.89 G | 109 / 90 / 132 MB | 272 / 293 / 453 MB |
| plain, Mathlib.Analysis.Calculus.TangentCone.Basic | 1.47 / 0.70 / 1.26 s | 1.48 / 0.71 / 1.27 s | 12.11 / 6.23 / 8.93 G | 367 / 289 / 282 MB | 539 / 1005 / 1816 MB |
| plain, Mathlib.Logic.Relation | 0.65 / 0.30 / 0.50 s | 0.66 / 0.31 / 0.50 s | 5.65 / 2.77 / 3.54 G | 214 / 131 / 140 MB | 287 / 449 / 844 MB |
| plain, no import | 0.25 / 0.14 / 0.18 s | 0.25 / 0.14 / 0.18 s | 2.26 / 1.31 / 1.28 G | 131 / 69 / 77 MB | 164 / 189 / 394 MB |

Geometric mean against Lean: CPU 0.88 → 0.54, footprint of 084f0c6 0.84, resident 0.63, instructions 0.69. The footprint
grew since 5b49d4a; the cause is not known.

## The commands on which Löb is slower, by cause

`speed_commands.py find` compares every command of the 180 files and the six target files whose
declarations are all Lean's own terms. Two files take too long and are missing. Löb is faster on
3658 of 3990 → 4192 of 4676 commands, in sum 10.2 s against 44.5 s → 12.2 s against 41.1 s.

The table has the 332 commands that were slower on 8e29d78. A command belongs to the part that takes most
of its time on 86ec84a, measured with timers in the driver (`speed_trace.py`). The times of 8e29d78 are single runs
on a busy machine, those of 86ec84a and Lean single runs in a quiet period, so a part of the difference is the
noise. Lean's time is without parsing, compilation and linters.

| Cause | Commands | Löb 8e29d78 | Löb 86ec84a | Lean | Still slower | Where |
| --- | --- | --- | --- | --- | --- | --- |
| The start of the machine for compiled tactics | 9 | 73.10 s | 55.37 s | 0.22 s | 9 | first `omega`, `grind`, `nlinarith` … of a file |
| The machine repeats the earlier commands of the file | 3 | 54.19 s | 40.22 s | 0.45 s | 3 | definitions and instances, see cost 1 |
| Compiled tactics in the interpreter | 9 | 17.80 s | 14.60 s | 0.45 s | 9 | every later such tactic |
| A new kernel for each declaration in the machine | 1 | 0.18 s | 0.14 s | 0.03 s | 1 | see cost 3 |
| The kernel on imported declarations | 170 | 9.74 s | 6.69 s | 2.03 s | 144 | the first `def`, `builtin_initialize` or theorem that uses a large type |
| Compiled code of macros, decoded at the first use | 34 | 6.81 s | 5.73 s | 0.69 s | 34 | the first operator or notation of a file |
| Löb's own elaboration | 103 | 9.78 s | 1.85 s | 1.61 s | 28 | 7 of the 28 that are still slower are `structure`, half of the time that is lost |
| The kernel on the new declaration | 3 | 0.04 s | 0.03 s | 0.05 s | 0 |  |
| **All** | 332 | 171.65 s | 124.63 s | 5.51 s | 228 | |

- 22 of the 332 commands use the machine. They have 92% of the time that Löb loses.
- 75 of the 103 in "Löb's own elaboration" are now as fast as in Lean. Three of them, in
  `Mathlib.Basic.Finite.Prod`, went from 5.6 s to 28 ms together.
- A `structure` costs 40 to 120 ms against 9 to 24 ms. In `Mathlib.Testing.Plausible.Functions` nearly all of it is
  the first search for a `SizeOf` instance: `insert_instance_path` (`elab/instances_tree.blood`) sorts the instances of the class by insertion, and
  `instance_name_lt` computes the hash of both names again for each comparison.
- On 86ec84a more files get past their first compiled tactic, so the list of slower commands grew from 332 to 484. In sum
  they take 573 s against 14 s in Lean, 163 of them use the machine and take 549 s of it.

## The ten largest costs

Measured on 8e29d78. Cost 8 is gone on 86ec84a. 5b49d4a (`elab/perf`) removes cost 7.

`/usr/bin/sample` at 1 ms, on a build with `--symbols`. *Native* is the sum over the ten slowest
files without the machine (4.3 s). *Algebraic* is the Mathlib file above (35 s), *omega* the small file
`speed/Omega.lean` (4.8 s). The shares of nested functions overlap.

| | Cost | Where | Measured |
| --- | --- | --- | --- |
| 1 | Lean's elaborator repeats every definition and instance inside the machine | `fr_commit` with `fr_direct` = 0 (`runtime/file_runtime.blood`) | Algebraic: 34 s of 50 s (traced once on a loaded machine, 36 s when quiet); one `instance` up to 9.2 s. A theorem goes in directly, in 0.2 to 0.3 s |
| 2 | The start of the machine | `fr_start`: `beginFile` imports the header again in Lean's code, then `rt_import` and `Vm.initialize` | omega: 2.9 s (header 1.0, initialization 1.4, IR 0.5). Algebraic: 10.8 s (8.3, 1.8, 0.7). Lean needs 0.2 s for the whole of `Omega.lean` |
| 3 | A new kernel for every `addDecl` in the machine | `add_value` (`runtime/lean_add_decl.blood`): `State.new()`, `kernel_load_names`, then `command_admit_tree` over all dependencies | omega: 33% of the run. That is 1.6 s for five proofs, each checked twice this way before the real check. Lean checks one in 4 to 5 ms |
| 4 | Buffers of the interpreter | `std.rt.buf_grow_val`, `buf_free_bytes`, `buf_resize_aligned`. Each call reads a thread-local counter (`_tlv_get_addr`). A `Frame` owns three containers, and `put` extends `vars` one value at a time | Algebraic: `_tlv_get_addr` alone 10.7%, with the buffer functions 17% |
| 5 | The dispatch of the interpreter | `run_step` and `run_until_extern` (`runtime/vm.blood`), self time | Algebraic: 35%, omega: 18% |
| 6 | Lookups of declarations and steps in hash maps | `std.seek` below `ir_step`, `ir_decl` and `call_extern` | Algebraic: 5.5% |
| 7 | The scan of every imported object | `module_object_starts` (`elab/module_image.blood`) | native: 16%, `speed/Simp.lean`: 23%. It touches every page, so it also costs memory |
| 8 | Reading whole files | `std.os.read_file` in `module_load_part`, `mapped_open` for the IR, `openat` for each file | native: 19%, `speed/Simp.lean`: 38%. `module_load_part` copies the file into the heap: 355 MB for `import Init` in a file without `module`, of 444 MB in all |
| 9 | Syntax of the imports, prepared for every file | `parser_prepare_imports`: `parser_load_descr` 14%, `rt_prepare_macros` 13% | native: 32% |
| 10 | The kernel on imported declarations | `command_admit_tree`, of it `bridge_inductive` 12% | native: 25% |

Smaller, but easy to see: `module_snapshot` copies the whole `State` for each command that can fall
back to the machine, 7.7% of `Mathlib.RingTheory.Ideal.Lattice`.

What the numbers suggest, in the order of the gain:

1. Add instances and definitions directly, as theorems, and compile their code only when the machine
   calls it.
2. Keep one kernel per machine and roll it back, instead of one per `addDecl`.
3. Start the machine from the environment that Löb has already imported.
4. Keep the hash of a name for the order of instances (see the `structure` declarations above).
