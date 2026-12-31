# Replaying Lean 4.35.0

The population is the installed `.olean` files under `Init`, `Std` and `Lean`,
including the three root modules. The sample shuffles sorted dotted names
with Python's `random.Random(27)` and takes the first 60. The reference takes
the first 40 leaf modules in the same shuffle. All 40 are in the sample.

| Library | Installed modules | Sample | `leanchecker` completed / attempted |
| --- | ---: | ---: | ---: |
| Init | 653 | 22 | 16 / 16 |
| Std | 494 | 11 | 9 / 9 |
| Lean | 1,227 | 27 | 15 / 15 |
| Total | 2,374 | 60 | 40 / 40 |

These are reference results, not evidence of Löb acceptance. The Löb run
requires the replay executable from `verify/cli`.

## Reproduce

Run from the repository root with Python 3.10+, `psutil` and the Lean 4.35.0
Elan toolchain installed. The reference run used Python 3.14.6 and psutil 7.2.2.

```sh
nice python3 bench/replay/run.py --list
nice python3 bench/replay/run.py 'Std.Data.*' --list
nice python3 bench/replay/run.py --seed 27 --limit 60 --list
nice python3 bench/replay/run.py --leanchecker --out .build/leanchecker --seed 27 --limit 40
nice python3 bench/replay/run_tests.py
```

Without `--seed`, `lean --deps-json` reads the installed source headers.
The runner sorts the whole graph before filtering, so selected dependencies
precede their importers even through unselected modules. Each process starts
independently. The default is one worker; `--jobs 2` is the maximum. The
per-process defaults are 60 wall seconds and 2,048 MiB of resident memory
(sampled every 100 ms, not a hard allocation limit). Output beyond 1 MiB on
either stream stops a run for that module. No success logs are retained.

Each module has one atomic JSON checkpoint under `--out`. Repeat the same
command to resume. Use a new directory after changing the executable or
limits, or to retry a recorded timeout. `--summary` reads checkpoints without
starting new checks. A nonzero exit denotes an incomplete selection, not
necessarily a kernel rejection.

## What the reference checks

Lean 4.35.0's `LeanChecker.lean` treats arguments as prefixes. For a leaf,
`leanchecker -v NAME` must exit successfully and print exactly one replay
marker for `NAME`. It loads the most private available part, imports its
dependencies and replays the module's new constants. `Lean/Replay.lean` skips
unsafe and partial constants and compares generated constructors and recursors.
This is not `--fresh`, which checks a different population including imports.
The reference does not cover the rest of the library, Lake or Mathlib.
