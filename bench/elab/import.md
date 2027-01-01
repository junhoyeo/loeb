# The cost of the import, Löb against Lean

CPU time of files that have only a header, as `user+system` in seconds. Lean 4.35.0, Mathlib v4.35.0,
Blood 0.0.28 (`--release`), 2027-01-01. The machines were busy with other jobs, so small differences mean
nothing. Measure again on a quiet machine before you quote a number outside of this repository.

A `module` header is the source of that Mathlib file up to its last import. A plain file has one import and no
`module`, and sees the private parts of all modules. The programs ran in turns; the medians count.

**What these numbers leave out:** a file that runs a tactic written in Lean also needs the start of the
machine for compiled code, which costs seconds. See [speed.md](speed.md).

## `loeb check`, the command for users

Commit 731088c3, the candidate for main. It does not have the table of constants by saved hash (719ff1d3).

| Header | Server: `loeb check` | `lean` | Mac: `loeb check` | `lean` |
| --- | --- | --- | --- | --- |
| Analysis.Calculus.TangentCone.Basic (`module`) | 0.64+0.51 | 0.55+0.37 | 0.56+0.65 | 0.75+1.39 |
| RingTheory.MvPolynomial.Symmetric.Defs (`module`) | 0.62+0.48 | 0.58+0.36 | 0.57+0.61 | 0.74+1.21 |
| Topology.Algebra.Order.Field (`module`) | 0.56+0.44 | 0.46+0.31 | 0.55+0.61 | 0.71+1.08 |
| Logic.Relation (`module`) | 0.28+0.23 | 0.24+0.18 | 0.26+0.37 | 0.31+0.50 |
| plain, Order.Basic | 0.34+0.28 | 0.31+0.26 | 0.30+0.31 | 0.41+0.59 |
| plain, Analysis.Calculus.TangentCone.Basic | 0.73+0.51 | 0.76+0.54 | 0.64+0.65 | 0.87+1.67 |

**On the server `loeb check` is slower than `lean` for five of the six headers**, by 17 to 30% for the
`module` headers. On the Mac it is faster for all six. Server: load 24, 32 cores, 9 runs. Mac: M1 Max, load
about 200, 7 runs. For its report on axioms, `loeb check` also reads the private parts of every module.

## `loeb-elab`, the program for measurements

Commit cd5f8a0c on the server (load 14, 11 runs) and 5eaaeb6 on the Mac (load 196, 9 runs). Both have the
table of constants by saved hash. This program prints no report on axioms.

| Header | Server: `loeb-elab` | `lean` | Mac: `loeb-elab` | `lean` |
| --- | --- | --- | --- | --- |
| Analysis.Calculus.TangentCone.Basic (`module`) | 0.32+0.24 | 0.48+0.33 | 0.38+0.44 | 0.82+1.65 |
| RingTheory.MvPolynomial.Symmetric.Defs (`module`) | 0.34+0.25 | 0.47+0.32 | 0.36+0.43 | 0.77+1.49 |
| Topology.Algebra.Order.Field (`module`) | 0.38+0.26 | 0.47+0.33 | 0.33+0.40 | 0.73+1.23 |
| Logic.Relation (`module`) | 0.13+0.11 | 0.23+0.18 | 0.14+0.17 | 0.31+0.50 |
| plain, Order.Basic | 0.21+0.19 | 0.29+0.25 | 0.23+0.30 | 0.43+0.68 |
| plain, Analysis.Calculus.TangentCone.Basic | 0.44+0.38 | 0.60+0.48 | 0.49+0.67 | 0.93+1.87 |

The two machines differ most in the system time of Lean: it has more page faults on the Mac, and each of
them costs more there. So the lead on the Mac is not the lead on Linux.
