# Many files: `loeb check -j N` against Lean

Measured with `project_bench.py`. Löb runs one process per file ([project_mode.md](../../elab/project_mode.md)).
Shared Linux server with 32 threads and a load of 12 to 27 from other work; one run per row, so read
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

## Mathlib

300 files drawn with a fixed seed, on 47e03cd. Each was checked alone against Lean's built modules, with a
limit of 40 s: 59 accepted, 39 rejected, 191 not supported yet, 11 over the limit. **The 39 rejections are
wrong verdicts**: see [mathlib-rejected.md](mathlib-rejected.md). This run and the times below did not give
Löb the options of Mathlib's lakefile; Lean had them.

The accepted files are of two kinds (three files at a time, each once):

| Files | Löb CPU | Lean CPU | Slowest file, Löb / Lean | Largest memory in Löb |
| --- | ---: | ---: | ---: | ---: |
| 36 light | 35.7 s | 35.4 s | 3.4 s / 1.7 s | below 2.2 GB |
| 23 heavy | 356.1 s | 33.2 s | 27.1 s / 2.0 s | 2.6 to 5.4 GB |

Only the light files are timed in parallel. The 24 largest files together can need 93 GB, and the server had
36 GB available, too little for 24 jobs of the light ones as well. So this table is **not** the speed on Mathlib.
Lean runs as one `lean` per file here, not through Lake.

| Jobs | Löb wall | Löb CPU | Lean wall | Lean CPU | Wall, Löb / Lean |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 30.7 s | 30.8 s | 31.3 s | 34.1 s | 0.98 |
| 8 | 5.9 s | 32.3 s | 4.8 s | 34.7 s | 1.24 |
| 16 | 5.4 s | 33.4 s | 4.5 s | 38.7 s | 1.20 |

The output of Löb is the same for every N. The wall time cannot go below that of the slowest file. The plan,
which runs before the first process starts, takes about 0.3 s of CPU for the 36 files (on a Mac).
