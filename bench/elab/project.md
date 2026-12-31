# Many files: `loeb check -j N` against Lean

Measured with `project_bench.py`. Löb runs one process per file ([project_mode.md](../../elab/project_mode.md)).
Shared Linux server with 32 threads and a load of 19 to 27 from other work; one run per row, so read
differences below about 20% as noise.

## Batteries

Löb 47e03cd, Lean 4.35.0. Löb accepts 70 of the 195 files. The others stop at something that it does
not support or need a file that does, and are not timed. Lake builds the same 70 modules again, with N threads.

| Jobs | Löb wall | Löb CPU | `lake build` wall | `lake build` CPU | Wall, Löb / Lake |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 24.1 s | 24.1 s | 17.3 s | 18.1 s | 1.4 |
| 4 | 11.4 s | 27.3 s | 5.8 s | 20.8 s | 2.0 |
| 8 | 8.2 s | 27.7 s | 4.6 s | 26.0 s | 1.8 |
| 16 | 9.4 s | 33.8 s | 3.7 s | 26.3 s | 2.6 |
| 24 | 8.3 s | 30.4 s | 3.3 s | 25.6 s | 2.5 |

**Löb is slower than Lake for every N**, although Lake also compiles, runs linters and writes the module
files. The output of Löb is the same for every N.

One chain of imports sets the limit. An earlier run (36bcc03, 67 accepted files) timed each file alone:

- The longest chain takes 7.9 s in Löb and 2.3 s in Lean. No number of processes goes below that.
- `Batteries/Classes/Order.lean` takes 6.0 s of it, against 0.4 s in Lean, and
  `Batteries/Data/Range/Lemmas.lean` 3.2 s against 0.3 s.
- 47 of the 67 files are faster than in Lean. The median is 0.21 s against 0.25 s.
- At 1 and at 24 jobs, the output had the lines of 67 separate runs.
