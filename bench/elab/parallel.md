# Proofs of one file in worker processes: speed

Measured on 2027-01-01 with the programs of 413f52f0 on the server (32 threads, shared, load 8 to 21).
`elab/parallel.md` describes the mode. Every run was compared with the sequential run of its round by
`parallel_rows.py`: no row differed.

## The two target files

Three rounds. Each cell has the median wall time, and the speed-up of the medians and of the best rounds.

| Jobs | Data/List/Basic (314 commands, 505 declarations) | Logic/Relation (249 commands, 293 declarations) |
| --- | --- | --- |
| `loeb-elab` | 68.9 s | 35.9 s |
| 1 | 75.9 s, 0.91x, 0.89x | 37.6 s, 0.95x, 0.94x |
| 2 | 53.4 s, 1.29x, 1.23x | 26.6 s, 1.35x, 1.39x |
| 4 | 38.3 s, 1.80x, 1.71x | 20.4 s, 1.76x, 1.60x |
| 8 | 33.8 s, 2.04x, 1.92x | 21.2 s, 1.69x, 1.64x |
| Longest proof | 11.0 s, so at most 6.25x | 8.8 s, so at most 4.06x |

One job runs the sequential code without a worker. It was still 3 to 12% slower than `loeb-elab` in all six
rounds. The cause is not known.

## Eight library files

One round.

| File | Commands | Sequential | 4 jobs | 8 jobs | Longest proof, bound |
| --- | --- | --- | --- | --- | --- |
| Topology/Algebra/Order/Field | 52 | 15.1 s | 1.21x | 1.04x | 5.1 s, 2.95x |
| Algebra/Group/WithOne/Map | 15 | 0.7 s | 1.34x | 1.19x | under 0.1 s, 14.43x |
| Order/OmegaCompletePartialOrder | 172 | 27.6 s | 0.91x | 0.92x | 5.9 s, 4.72x |
| NumberTheory/Padics/PadicVal/Basic | 121 | 16.1 s | 1.40x | 1.51x | 4.7 s, 3.40x |
| Topology/Algebra/Group/GroupTopology | 34 | 10.1 s | 0.87x | 0.88x | 6.8 s, 1.50x |
| Logic/Equiv/Basic | 227 | 31.0 s | 1.10x | 1.04x | 6.8 s, 4.59x |
| GroupTheory/Congruence/Defs | 129 | 17.0 s | 1.05x | 1.01x | 5.5 s, 3.06x |
| Analysis/Analytic/Composition | 120 | 74.8 s | 0.52x | 0.50x | 22.2 s, 3.37x |

`Composition` was started again without workers after 62 rows, because a command that failed ahead of its
turn stopped the machine for compiled tactics.

## Cost of a `fork`

Three rounds at 8 jobs, load 22 to 25, with a build that prints times.

| | Data/List/Basic | Logic/Relation |
| --- | --- | --- |
| Workers | 37 | 23 |
| Median of one `fork`, per round | 32 to 38 ms | 16 to 30 ms |
| All of them | 1.2 to 1.5 s | 0.4 to 0.7 s |
| Keeping the mirror up to date | 3.5 to 3.6 s | 4.8 to 6.0 s |
