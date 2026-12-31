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

## Independent bridge probe

While waiting for `verify/cli`, `lean_probe.blood` exercised the reader and
bridge directly on `73a531f`. These are not results from `loeb-replay-olean`.

| Selection | Modules complete / attempted | Accepted targets | Rejected | Unsupported | Timeouts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sample: Init | 21 / 22 | 1,226 | 1 | 0 | 0 |
| Sample: Std | 11 / 11 | 691 | 0 | 0 | 0 |
| Sample: Lean | 27 / 27 | 1,740 | 0 | 0 | 0 |
| Sample total | 59 / 60 | 3,657 | 1 | 0 | 0 |
| Paired subset | 39 / 40 | 2,947 | 1 | 0 | 0 |
| First 1,260 in import order | 1,258 / 1,260 | 134,631 | 2 | 0 | 0 |
| All Init | 651 / 653 | 65,348 | 2 | 0 | 0 |
| Distinct Std | 397 / 397 | 46,820 | 0 | 0 | 0 |
| Distinct Lean | 238 / 238 | 24,080 | 0 | 0 | 0 |
| Distinct modules in both runs combined | 1,286 / 1,288 | 136,248 | 2 | 0 | 0 |

The import-order run received SIGTERM. This leaves 1,086 modules without a
checkpoint. To continue, omit `--limit 1260` from the last command below,
using the same binary and output directory. The sample and first 1,260 were
measured before adding the optional dependency watch to the probe. The
watch only reads the admission map after a failure. Rebuilt binaries need
a new output directory.

Rows overlap. For each module the probe imports private parts, takes names
whose index points to the final module image, skips unsafe and partial
constants and calls `command_admit_tree` with a fresh bridge per module and
the command driver's 1,000,000 budget. Counts include only successful target
calls, not the dependencies they also check. They include targets already
admitted as dependencies. The probe stops at the first failure. Unvisited
targets are not counted. Completion is relative to the reader's index, not
an independent check that every Lean constant appears there. Seven sample
modules completed without safe targets. This does not establish compatibility
with the full library.

### Report for verify-cli: implicit dependencies of string literals

`Init.Data.String.PosRaw` was the only difference in the paired sample. Lean
accepted `String.rawEndPos_empty` (`Init/Data/String/PosRaw.lean:97`); the
probe accepted 34 targets before reporting `Error.TypeMismatch` there. It
also fails with just that target, without earlier module targets:

```sh
lib=$(elan run leanprover/lean4:v4.35.0 lean --print-libdir)
nice .build/lean-probe Init.Data.String.PosRaw "$lib" String.rawEndPos_empty String String.ofList Char List.nil Char.ofNat List.cons
nice elan run leanprover/lean4:v4.35.0 leanchecker -v Init.Data.String.PosRaw
```

Lean also accepts this with `lean --stdin`:

```lean
prelude
import Init.Data.String.PosRaw
#print String.rawEndPos_empty
example : "".rawEndPos = 0 := rfl
```

The probe found `String.ofList` and `Char.ofNat` absent from the bridge's
admitted map after the failed call. `elab/bridge.blood:command_admit_tree`
adds `String` for literals. `kernel/literal.blood:str_lit_to_constructor`
requires `String.ofList`, `Char` and `List.nil` even for the empty string;
`Char.ofNat` is needed only for nonempty strings. This points to the bridge's
dependency selection, **not** an isolated defect in the kernel. No kernel
change or retry with extra admissions was used.

A second failure has the same cause. The probe failed on `String.join_cons`
in `Init.Data.String.Lemmas.Intercalate` while checking its dependency
`String.toByteArray_empty`. Lean's `leanchecker -v` also completed that module
(an extra check outside the 40). The defining module `Init.Data.String.Defs`
completed all 285 indexed safe targets together, yet the isolated declaration
fails there, too. In both isolated runs, the same two dependencies were
absent. Module-wide success can depend on earlier admissions.

```sh
nice .build/lean-probe Init.Data.String.Defs "$lib" String.toByteArray_empty String String.ofList Char List.nil Char.ofNat List.cons
nice elan run leanprover/lean4:v4.35.0 leanchecker -v Init.Data.String.Lemmas.Intercalate
```

Lean accepts the isolated equation (`Init/Data/String/Defs.lean:81`):

```lean
prelude
import Init.Data.String.Defs
example : "".toByteArray = ByteArray.empty := rfl
```

## Reproduce

Run from the repository root with Python 3.10+, `psutil` and the Lean 4.35.0
Elan toolchain installed. The reference run used Python 3.14.6 and psutil 7.2.2.

```sh
nice python3 bench/replay/run.py --list
nice python3 bench/replay/run.py 'Std.Data.*' --list
nice python3 bench/replay/run.py --seed 27 --limit 60 --list
nice python3 bench/replay/run.py --leanchecker --out .build/leanchecker --seed 27 --limit 40
nice python3 bench/replay/run_tests.py
nice blood build loeb.lean_probe.main -o .build/lean-probe
nice python3 bench/replay/run.py --binary .build/lean-probe --out .build/probe --compare .build/leanchecker --seed 27 --limit 60
nice python3 bench/replay/run.py --binary .build/lean-probe --out .build/probe --compare .build/leanchecker --limit 1260
```

Without `--seed`, `lean --deps-json` reads the installed source headers.
The runner sorts the whole graph before filtering, so selected dependencies
precede their importers even through unselected modules. Each process starts
independently. The default is one worker; `--jobs N` runs N modules at once. The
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
