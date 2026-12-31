# The speed of Löb against Lean

Base 8e29d78, Lean 4.35.0, Mathlib v4.35.0, Blood 0.0.28 (`--release`). MacBook Pro with M1 Pro
(10 cores, 32 GB), macOS 26.6.2.

**Löb is not faster than Lean in general.** On the 40 library files that it completes without
compiled tactics, it needs 0.89 of Lean's wall time, 0.76 of its CPU time and 1.02
of its instructions (geometric means, Lean as users run it), and 3.13 times its memory. With the
switches that take work away from Lean, the wall time is 0.94. A plain file of a user without
the `module` header takes 1.37 times as long as in Lean. As soon as a file needs `omega`,
`grind` or `nlinarith`, Löb is 17 to 26 times slower.

## Which files allow a claim

`speed_sample.py` runs 180 files: the 80 of `library-sample.json` and 100 more of Lean (25), Std (25)
and Mathlib (50), drawn with the seed 270127 and frozen in `speed-sample.json`. A file qualifies when
`loeb-elab` finishes every command and every declaration has Lean's own term. That holds for 41 files:
40 without the machine for compiled tactics, and `Mathlib.FieldTheory.IntermediateField.Algebraic`
with it. The files that qualify are short, because Löb does not finish the long ones yet: the result
says nothing about long files.

`loeb check`, the command for users, is stricter: it accepts only 13 of these 40 files. The others
stop with "not supported yet", most often at the check that a definition is computable. It rejects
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
- Memory is the peak footprint: the memory of the process itself, without mapped files.
- *Own instr.* compares the instructions after those of a file that has only the header. It is empty
  when Lean's part is below 2% of its run, where the noise is larger than the part. In the median, the
  header is 88% of Lean's instructions and 71% of Löb's: these files compare the import.

What is not equal work:

- Lean compiles definitions, runs linters and builds the info trees of the editor. No option stops the
  compiler for files without `module`. Löb does none of this.
- Lean uses several threads and Löb one. Compare the wall time for the user, the CPU time for the work.
- Löb's kernel also checks the imported declarations that a term depends on. Lean trusts them.
- `loeb-elab` prints every term as JSON. `loeb check` does not, and is as fast on these files.
- Löb scans every object of every imported `.olean` file. Lean maps the files and reads what it needs.

## Files without compiled tactics

Wall, CPU, Instr. and Own instr. are Löb divided by Lean reduced: below 1, Löb is faster.

| File | Löb wall, CPU | Lean wall, CPU | Lean reduced wall, CPU | Instructions Löb / Lean / reduced | Memory Löb / Lean | Wall | CPU | Instr. | Own instr. | `loeb check` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Apply.lean | 0.255 s, 0.250 s | 0.190 s, 0.185 s | 0.187 s, 0.185 s | 2.43 / 1.31 / 1.30 G | 435 / 78 MB | 1.36 | 1.35 | 1.86 |  | accepted |
| Dependencies.lean | 0.250 s, 0.244 s | 0.185 s, 0.183 s | 0.186 s, 0.186 s | 2.43 / 1.31 / 1.32 G | 435 / 79 MB | 1.34 | 1.31 | 1.84 |  | accepted |
| Tactic.lean | 0.255 s, 0.248 s | 0.188 s, 0.186 s | 0.188 s, 0.185 s | 2.43 / 1.30 / 1.30 G | 435 / 78 MB | 1.36 | 1.34 | 1.86 |  | accepted |
| Term.lean | 0.255 s, 0.249 s | 0.180 s, 0.178 s | 0.185 s, 0.182 s | 2.43 / 1.30 / 1.30 G | 435 / 78 MB | 1.38 | 1.37 | 1.86 |  | accepted |
| Init.Data.Queue | 0.050 s, 0.047 s | 0.085 s, 0.094 s | 0.082 s, 0.085 s | 0.45 / 0.68 / 0.63 G | 57 / 27 MB | 0.61 | 0.56 | 0.71 | 1.03 | unfinished |
| Init.Data.Range.Polymorphic.Stream | 0.046 s, 0.043 s | 0.077 s, 0.085 s | 0.078 s, 0.079 s | 0.41 / 0.65 / 0.61 G | 63 / 29 MB | 0.59 | 0.55 | 0.68 | 0.38 | accepted |
| Init.Data.String.Hashable | 0.052 s, 0.049 s | 0.075 s, 0.077 s | 0.074 s, 0.074 s | 0.46 / 0.58 / 0.57 G | 65 / 29 MB | 0.69 | 0.66 | 0.81 | 1.93 | unfinished |
| Init.Grind.Homo.Int8 | 0.061 s, 0.058 s | 0.077 s, 0.074 s | 0.078 s, 0.075 s | 0.56 / 0.60 / 0.60 G | 88 / 32 MB | 0.79 | 0.77 | 0.93 | 0.99 | unfinished |
| Init.Grind.Homo.UInt8 | 0.061 s, 0.058 s | 0.080 s, 0.078 s | 0.081 s, 0.079 s | 0.57 / 0.62 / 0.62 G | 88 / 33 MB | 0.75 | 0.73 | 0.92 | 0.79 | unfinished |
| Lean.AutoDecl | 0.203 s, 0.198 s | 0.150 s, 0.147 s | 0.135 s, 0.132 s | 1.96 / 1.14 / 0.99 G | 191 / 48 MB | 1.51 | 1.50 | 1.99 | 4.85 | unfinished |
| Lean.AuxRecursor | 0.189 s, 0.184 s | 0.129 s, 0.150 s | 0.120 s, 0.130 s | 1.84 / 1.02 / 0.91 G | 188 / 45 MB | 1.57 | 1.41 | 2.03 | 5.45 | unfinished |
| Lean.Compiler.LCNF.Simp.Config | 0.019 s, 0.017 s | 0.050 s, 0.050 s | 0.050 s, 0.050 s | 0.16 / 0.40 / 0.40 G | 24 / 18 MB | 0.39 | 0.35 | 0.40 | 0.53 | accepted |
| Lean.HeadIndex | 0.112 s, 0.107 s | 0.138 s, 0.176 s | 0.136 s, 0.158 s | 1.03 / 1.27 / 1.13 G | 134 / 41 MB | 0.82 | 0.68 | 0.91 | 0.52 | unfinished |
| Lean.ImportingFlag | 0.063 s, 0.059 s | 0.079 s, 0.086 s | 0.077 s, 0.080 s | 0.57 / 0.65 / 0.62 G | 71 / 30 MB | 0.82 | 0.74 | 0.93 | 1.19 | unfinished |
| Lean.InternalExceptionId | 0.088 s, 0.084 s | 0.093 s, 0.100 s | 0.091 s, 0.094 s | 0.82 / 0.74 / 0.70 G | 109 / 32 MB | 0.96 | 0.90 | 1.18 | 2.13 | unfinished |
| Lean.Meta.Tactic.Grind.Arith.Linear | 0.259 s, 0.251 s | 0.178 s, 0.197 s | 0.169 s, 0.173 s | 2.52 / 1.47 / 1.31 G | 255 / 62 MB | 1.53 | 1.45 | 1.92 | 3.17 | unfinished |
| Lean.Meta.Tactic.Grind.Order | 0.234 s, 0.232 s | 0.153 s, 0.163 s | 0.145 s, 0.144 s | 2.29 / 1.23 / 1.10 G | 219 / 55 MB | 1.62 | 1.61 | 2.09 | 4.98 | unfinished |
| Lean.Meta.Tactic.Grind.VarRename | 0.099 s, 0.097 s | 0.116 s, 0.125 s | 0.102 s, 0.105 s | 0.93 / 0.93 / 0.76 G | 119 / 37 MB | 0.98 | 0.93 | 1.22 | 1.98 | unfinished |
| Lean.Modifiers | 0.163 s, 0.158 s | 0.102 s, 0.100 s | 0.102 s, 0.098 s | 1.61 / 0.77 / 0.76 G | 164 / 42 MB | 1.61 | 1.61 | 2.13 | 29.78 | unfinished |
| Lean.Namespace | 0.197 s, 0.192 s | 0.177 s, 0.181 s | 0.125 s, 0.128 s | 1.87 / 1.44 / 0.94 G | 174 / 46 MB | 1.57 | 1.50 | 1.99 | 4.67 | rejected |
| Lean.OriginalConstKind | 0.183 s, 0.177 s | 0.110 s, 0.110 s | 0.109 s, 0.106 s | 1.77 / 0.84 / 0.79 G | 186 / 42 MB | 1.68 | 1.67 | 2.25 | 16.29 | unfinished |
| Lean.ParserCompiler.Attribute | 0.235 s, 0.231 s | 0.167 s, 0.176 s | 0.132 s, 0.135 s | 2.29 / 1.31 / 0.99 G | 238 / 52 MB | 1.78 | 1.70 | 2.32 | 7.34 | unfinished |
| Lean.PrivateName | 0.022 s, 0.019 s | 0.056 s, 0.067 s | 0.054 s, 0.060 s | 0.17 / 0.44 / 0.42 G | 16 / 15 MB | 0.40 | 0.32 | 0.41 | 0.82 | accepted |
| Lean.ProjFns | 0.182 s, 0.176 s | 0.151 s, 0.169 s | 0.140 s, 0.148 s | 1.75 / 1.18 / 1.02 G | 167 / 46 MB | 1.30 | 1.19 | 1.71 | 2.94 | unfinished |
| Lean.SubExpr | 0.243 s, 0.240 s | 0.255 s, 0.344 s | 0.227 s, 0.270 s | 2.29 / 2.14 / 1.65 G | 225 / 59 MB | 1.07 | 0.89 | 1.39 | 1.47 | unfinished |
| Lean.ToLevel | 0.094 s, 0.089 s | 0.093 s, 0.093 s | 0.094 s, 0.092 s | 0.84 / 0.69 / 0.68 G | 128 / 37 MB | 1.00 | 0.96 | 1.22 | 1.59 | unfinished |
| Mathlib.Basic.Nonempty | 0.247 s, 0.242 s | 0.395 s, 0.734 s | 0.359 s, 0.428 s | 2.45 / 4.25 / 2.97 G | 368 / 139 MB | 0.69 | 0.56 | 0.82 | 0.26 | accepted |
| Mathlib.CategoryTheory.ConcreteCategory.Bundled | 0.273 s, 0.270 s | 0.364 s, 0.473 s | 0.340 s, 0.344 s | 2.80 / 3.02 / 2.64 G | 368 / 133 MB | 0.80 | 0.79 | 1.06 | 3.44 | accepted |
| Mathlib.CategoryTheory.ObjectProperty.ContainsZero | 0.749 s, 0.743 s | 0.815 s, 1.096 s | 0.812 s, 0.848 s | 7.20 / 7.57 / 6.53 G | 1137 / 214 MB | 0.92 | 0.88 | 1.10 | 4.50 | accepted |
| Mathlib.Control.ULiftable | 0.631 s, 0.628 s | 0.751 s, 0.950 s | 0.708 s, 0.740 s | 6.25 / 7.73 / 6.07 G | 993 / 203 MB | 0.89 | 0.85 | 1.03 | 3.27 | accepted |
| Mathlib.Dynamics.FixedPoints.Defs | 0.300 s, 0.296 s | 0.455 s, 0.570 s | 0.432 s, 0.437 s | 2.96 / 3.93 / 3.47 G | 433 / 142 MB | 0.69 | 0.68 | 0.85 | 1.11 | accepted |
| Mathlib.Lean.Elab.Tactic.Basic | 0.323 s, 0.319 s | 0.390 s, 0.415 s | 0.386 s, 0.391 s | 3.33 / 3.27 / 3.04 G | 392 / 135 MB | 0.83 | 0.82 | 1.09 | 2.01 | unfinished |
| Mathlib.Lean.Meta.RefinedDiscrTree | 0.332 s, 0.327 s | 0.381 s, 0.432 s | 0.357 s, 0.363 s | 3.38 / 3.41 / 2.80 G | 399 / 135 MB | 0.93 | 0.90 | 1.21 | 3.79 | unfinished |
| Mathlib.Probability.Kernel.SetIntegral | 1.401 s, 1.394 s | 1.394 s, 1.421 s | 1.372 s, 1.369 s | 13.44 / 10.61 / 10.31 G | 1647 / 352 MB | 1.02 | 1.02 | 1.30 |  | accepted |
| Mathlib.RingTheory.Ideal.Lattice | 0.726 s, 0.722 s | 0.939 s, 1.333 s | 0.908 s, 0.993 s | 6.74 / 8.67 / 7.20 G | 1029 / 226 MB | 0.80 | 0.73 | 0.94 | 3.00 | accepted |
| Mathlib.Util.Tactic | 0.301 s, 0.293 s | 0.382 s, 0.477 s | 0.362 s, 0.369 s | 2.88 / 3.05 / 2.62 G | 380 / 134 MB | 0.83 | 0.79 | 1.10 | 4.82 | unfinished |
| Std.Async.ContextAsync | 0.245 s, 0.240 s | 0.297 s, 0.369 s | 0.234 s, 0.259 s | 2.46 / 2.76 / 1.86 G | 312 / 82 MB | 1.04 | 0.93 | 1.32 | 1.39 | unfinished |
| Std.Async.UDP | 0.093 s, 0.090 s | 0.151 s, 0.172 s | 0.132 s, 0.142 s | 0.87 / 1.28 / 1.05 G | 110 / 52 MB | 0.71 | 0.63 | 0.83 | 0.72 | unfinished |
| Std.Data.DTreeMap.Iterator | 0.148 s, 0.144 s | 0.107 s, 0.112 s | 0.108 s, 0.110 s | 1.40 / 0.82 / 0.80 G | 155 / 43 MB | 1.37 | 1.31 | 1.75 | 6.45 | unfinished |
| Std.Data.HashSet.RawDecidableEquiv | 0.084 s, 0.081 s | 0.081 s, 0.078 s | 0.079 s, 0.077 s | 0.83 / 0.63 / 0.62 G | 101 / 32 MB | 1.06 | 1.05 | 1.35 | 5.87 | unfinished |
| Std.Internal.ForIn.Basic | 0.059 s, 0.056 s | 0.086 s, 0.095 s | 0.087 s, 0.095 s | 0.55 / 0.72 / 0.70 G | 69 / 31 MB | 0.68 | 0.59 | 0.78 | 1.04 | accepted |
| Std.Sat.AIG.CachedGates | 0.110 s, 0.106 s | 0.110 s, 0.124 s | 0.104 s, 0.108 s | 1.07 / 0.98 / 0.84 G | 125 / 38 MB | 1.06 | 0.98 | 1.28 | 1.49 | accepted |
| Std.Sync.Basic | 0.052 s, 0.049 s | 0.067 s, 0.064 s | 0.066 s, 0.063 s | 0.48 / 0.54 / 0.54 G | 68 / 29 MB | 0.79 | 0.77 | 0.88 |  | accepted |
| Std.Sync.StreamMap | 0.155 s, 0.150 s | 0.179 s, 0.212 s | 0.174 s, 0.186 s | 1.46 / 1.50 / 1.28 G | 227 / 62 MB | 0.89 | 0.81 | 1.14 | 0.68 | unfinished |

Löb / lean, geometric mean: wall_s 0.92 (0.38 to 1.66, 27 of 44 below 1); cpu_s 0.80 (0.29 to 1.61, 29 of 44 below 1); instructions 1.07 (0.38 to 2.12, 23 of 44 below 1); footprint 3.30 (1.07 to 5.60, 0 of 44 below 1).

Löb / lean_reduced, geometric mean: wall_s 0.97 (0.39 to 1.78, 25 of 44 below 1); cpu_s 0.91 (0.32 to 1.70, 28 of 44 below 1); instructions 1.20 (0.40 to 2.32, 15 of 44 below 1); footprint 3.35 (1.10 to 5.60, 0 of 44 below 1).

## Files with `omega`, `grind`, `simp`, `decide`

Four small files of five theorems each, and the one Mathlib file that qualifies, whose only heavy proof is
one `nlinarith`. Löb runs `simp` and `decide` itself; the other tactics start the machine.

| File | Löb wall, CPU | Lean wall, CPU | Lean reduced wall, CPU | Instructions Löb / Lean / reduced | Memory Löb / Lean | Wall | CPU | Instr. | Own instr. | `loeb check` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mathlib.FieldTheory.IntermediateField.Algebraic | 35.733 s, 35.719 s | 2.040 s, 3.712 s | 2.012 s, 3.529 s | 414.86 / 29.71 / 28.10 G | 6289 / 337 MB | 17.76 | 10.12 | 14.76 | 21.33 | not run |
| Decide.lean | 0.265 s, 0.259 s | 0.184 s, 0.187 s | 0.186 s, 0.189 s | 2.61 / 1.39 / 1.39 G | 441 / 80 MB | 1.43 | 1.38 | 1.88 | 2.00 | accepted |
| Grind.lean | 3.268 s, 3.263 s | 0.194 s, 0.200 s | 0.180 s, 0.185 s | 40.24 / 1.37 / 1.35 G | 1625 / 81 MB | 18.10 | 17.65 | 29.73 | 696.40 | accepted |
| Omega.lean | 5.538 s, 5.531 s | 0.212 s, 0.229 s | 0.203 s, 0.217 s | 63.52 / 1.80 / 1.61 G | 1684 / 83 MB | 27.34 | 25.45 | 39.38 | 195.36 | accepted |
| Simp.lean | 0.260 s, 0.259 s | 0.182 s, 0.185 s | 0.182 s, 0.184 s | 2.59 / 1.36 / 1.36 G | 444 / 80 MB | 1.43 | 1.41 | 1.91 | 2.92 | accepted |

Löb / lean, geometric mean: wall_s 6.92 (1.43 to 26.08, 0 of 5 below 1); cpu_s 5.93 (1.38 to 24.16, 0 of 5 below 1); instructions 8.76 (1.88 to 35.25, 0 of 5 below 1); footprint 11.85 (5.49 to 20.38, 0 of 5 below 1).

Löb / lean_reduced, geometric mean: wall_s 7.10 (1.43 to 27.34, 0 of 5 below 1); cpu_s 6.15 (1.38 to 25.45, 0 of 5 below 1); instructions 9.09 (1.88 to 39.38, 0 of 5 below 1); footprint 11.90 (5.50 to 20.45, 0 of 5 below 1).

No ratio for speed/CompiledTactics.lean: {'loeb_elab': ['rejected'], 'loeb': ['rejected', 10], 'lean': ['rejected', 10], 'lean_reduced': ['rejected', 10], 'loeb_header': ['accepted'], 'lean_header': ['accepted']}

## Time per declaration

`speed_commands.py find` compares every command of 184 of the 186 files (the 180 and the six target files; two take
over 120 s) whose declarations are all Lean's own terms: 3990 commands. Löb is faster on 3658
of them, in sum 10.2 s against 44.5 s, and slower on 332, in sum 171.6 s against
7.5 s. These are single runs with other work on the machine, and Lean's profiler adds time to small
commands, so read them as an order of size. The 20 below were timed again in a quiet period, the least of three runs.

Lean's time is without parsing, compilation and linters. *VM start* marks the first command of a file that
needs the machine: it pays the start and the repetition of all commands before it.

| Declaration | Line | Löb | of it kernel | Lean | Ratio | |
| --- | --- | --- | --- | --- | --- | --- |
| `IntermediateField.eq_of_le_of_finrank_le''` (Mathlib.FieldTheory.IntermediateField.Algebraic) | 87 | 32109 ms | 23 ms | 343.6 ms | 93 | VM start |
| `Filter.Tendsto.atTop_mul_pos` (Mathlib.Topology.Algebra.Order.Field) | 36 | 8348 ms | 26 ms | 39.4 ms | 212 | VM start |
| `tangentConeAt_mono._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic) | 31 | 8210 ms | 15 ms | 24.7 ms | 333 | VM start |
| `List.length_eq_succ_iff._proof_1_1` (Mathlib.Data.List.Basic) | 97 | 7384 ms | 26 ms | 27.4 ms | 270 | VM start |
| `Equiv.finite_right` (Mathlib.Basic.Finite.Prod) | 62 | 6859 ms | 0 ms | 5.3 ms | 1282 | VM start |
| `OmegaCompletePartialOrder.Chain.instFunLikeNat._proof_1` (Mathlib.Order.OmegaCompletePartialOrder) | 79 | 6803 ms | 1 ms | 29.5 ms | 231 | VM start |
| `Function.hfunext._proof_1_1` (Mathlib.Logic.Function.Basic) | 121 | 5896 ms | 1 ms | 14.4 ms | 410 | VM start |
| `Std.Refl.rel_of_ne_imp._proof_1_1` (Mathlib.Logic.Relation) | 67 | 4626 ms | 0 ms | 8.2 ms | 561 | VM start |
| `Lean.Grind.leftInv.congr_simp` (Mathlib.Logic.Function.Basic) | 247 | 3091 ms | 2 ms | 45.4 ms | 68 |  |
| `tangentConeAt_mono_field._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic) | 37 | 2440 ms | 9 ms | 66.9 ms | 36 |  |
| `List.length_eq_two'._proof_1_1` (Mathlib.Data.List.Basic) | 121 | 2426 ms | 13 ms | 69.4 ms | 35 |  |
| `Set.fintypeProd._proof_1` (Mathlib.Basic.Finite.Prod) | 90 | 2289 ms | 2 ms | 12.1 ms | 190 |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastReplicate.aux1._proof_1_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate) | 33 | 2285 ms | 9 ms | 9.3 ms | 246 | VM start |
| `Nat.mod_add_mod_lt._proof_1_1` (Init.Data.Nat.Div.Lemmas) | 26 | 2155 ms | 13 ms | 15.0 ms | 144 | VM start |
| `Finite.Set.finite_prod` (Mathlib.Basic.Finite.Prod) | 121 | 1241 ms | 1 ms | 7.8 ms | 160 |  |
| `List.or_exists_of_exists_mem_cons._proof_1_1` (Mathlib.Data.List.Basic) | 166 | 1002 ms | 0 ms | 10.6 ms | 94 |  |
| `Nat.mod_add_mod_eq._proof_1_1` (Init.Data.Nat.Div.Lemmas) | 31 | 873 ms | 10 ms | 47.0 ms | 19 |  |
| `Set.Finite.prod` (Mathlib.Basic.Finite.Prod) | 150 | 647 ms | 0 ms | 6.8 ms | 94 |  |
| `List.exists_mem_cons_iff._proof_1_1` (Mathlib.Data.List.Basic) | 169 | 508 ms | 1 ms | 19.8 ms | 26 |  |
| `List.concat_eq_reverse_cons._proof_1_1` (Mathlib.Data.List.Basic) | 286 | 414 ms | 0 ms | 7.9 ms | 53 |  |

Without the machine, two causes stand out. `builtin_initialize` takes about 200 ms against 2 ms (loaded), because the
kernel checks all imported inductive types behind `IO`; this slows down the files of `Lean`. The first
operator of a file loads the compiled code of its macro (`rt_load`): 262 ms in
`Mathlib.InformationTheory.Coding.KraftMcMillan`.

## The ten largest costs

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
4. Map the `.olean` files, and check an object when it is read.
