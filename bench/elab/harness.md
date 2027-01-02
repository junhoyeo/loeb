# Comparing source elaborators

Run `python3 bench/elab/compare.py FILE.lean` for paired strict and recovery JSON (use
`--strict` or `--trust-olean` to inspect only one run) with `loeb-elab` on PATH or
pass `--loeb-elab /path/to/binary`. Set LEAN_PATH for external imports; pass
`--mathlib /absolute/path/to/mathlib` for a Mathlib source. The driver is invoked
as `loeb-elab FILE.lean --search SOURCE_ROOT --search LEAN_LIB [--mathlib DIR]`. Use `--details` for per-constant
results or `--evidence saved.jsonl` to replay stdout from a previous run.
The exit status is zero only for a nonempty match up to binder names and let nondep flags with no unmatched rows
or driver errors. The alphabetically first differences are included by default.

Generate reference JSONL with Lean 4.35.0:

    lean --run bench/elab/DumpEnv.lean Init.Prelude
    lean --run bench/elab/DumpEnv.lean /real/source/Init/Prelude.lean Init.Prelude

The file form runs the frontend on the given bytes. The module form reads the
private module part, including generated constants and opaque bodies; neither
form includes imports. Names have a printable `name` and a lossless `id` (an
array of string or natural limbs). Each declaration has `params`, `meta`
(kind and kernel data), `nodes` (a child-first DAG), and integer `type` and
nullable `value` roots. For an example, dump a one-line file. Node and metadata
layouts are in DumpEnv.lean. Kernel-irrelevant expression metadata is removed;
binder names, binder annotations and the boolean `letE.nondep` flag are retained.
Differences solely in binder names, solely in nondep flags, or in both receive
three separate verdicts. All three count toward full coverage. The let-bound type,
value and body must still match, as must binder annotations, bound-variable
indices, constants and universe parameter names. An absent or nonboolean flag
is malformed evidence. DAG numbering and sharing may differ.

The first JSONL row is `{"file": "...", "import_ms": 0.0}`. Following
rows carry `name`, `names` (all constants introduced), `status`, byte
offsets `start` and `end`, and `parse_ms`, `elab_ms`, `kernel_ms`.
Earlier driver builds omit the header and `names`; their import time is
unavailable. A command can add a `declarations` array of objects in
this format. It may contain any number of generated constants. A successful
named row without evidence is an error, even if it claims kernel acceptance.
Unsupported or failed rows should include a name and reason; a failure that
cannot be attributed to a particular declaration is reported separately.
A command may separately report `missing_generated` entries, each with
`declaration` (source name), `attribute`, `name` (exact generated name or
null), and `status` (`unsupported: REASON`). The source keeps its own
verdict. A named entry matching Lean is unsupported and counted once; if the
driver also emits it, the contradiction is an error. Null or unknown names
remain diagnostics and do not add to the denominator. The JSON report retains
all entries, including their source and attribute. Any missing generation
precludes a complete run. Omitting the field is equivalent to an empty array.

The JSON `declaration_causes` ranks all named declaration failures by count;
the report shows the first 20 per file. A failed command naming several
constants counts once per distinct Lean constant. Unattributed commands
and not-reached constants are reported separately. Missing declarations remain in the denominator. For a different body with
identical universes, type and metadata, the oracle decodes the candidate and
calls Lean's kernel using the reference type. Such a result is weaker than
exact equality (even a different natural number may typecheck). Rechecks
conservatively disallow self-reference, sorryAx, and new local dependencies.
No schema field can request or override a passing verdict.

    nice python3 bench/elab/compare_tests.py

With `--trust-olean`, failed commands remain failed for every name even if the
driver recovered their terms from the installed module. The six-file benchmark runs both modes with the same executable and source.
Strict coverage and strict end-to-end timing remain authoritative. A recovered declaration is never term evidence.

Run the 100-file suite with `nice python3 bench/elab/features.py`, optionally
filtering by substring (e.g. `meta/`) or passing `--loeb-elab /path/to/driver`.
Lean must reject negative examples with an error diagnostic; a missing executable,
crash or unsupported response is not a passing negative test. With `--replay`,
fixtures are built in a temporary project and the installed `loeb-replay`
second-checks the exact named positive theorems. Exit 2 means incomplete export
coverage. These replay verdicts are separate from source elaborator results.

`measure.py` reports both modes against one Lean reference and rotates Lean,
strict and recovery processes through five runs. The strict dependency ranking
uses `CommandOrigins.lean` to find the first post-command environment containing
each local constant, including generated siblings. `blockers.py` follows local
reverse references in the reference DAGs. Rankings overlap and describe
potential impact rather than a predicted increase in coverage. The JSON
contains every positively ranked command, its seed names, direct and transitive
totals, reached and unreached counts, and example dependents.

Lean elaborates each reference file with the `leanOptions` of its package.
For Mathlib these are `autoImplicit false` and `maxSynthPendingDepth 3`, from
its lakefile. Without them Lean rejects `Mathlib.LinearAlgebra.Orientation`
and gives other proof terms than the built modules in several files. Reports
up to `90d6d05` used the default options.

## Losses per declaration

Totals can hide a loss behind a gain. `declarations.py` records the verdict of
every declaration and compares two runs by name:

    python3 bench/elab/declarations.py capture --loeb-elab /absolute/driver --mathlib /absolute/mathlib --base REV --out new.json
    python3 bench/elab/declarations.py diff old.json new.json --gains

`capture` runs the six files once, strict. `diff` also accepts two checkpoint
directories of `library.py`. It prints each lost name with its new verdict and
each name that now has a different type. The exit status is 1 for any loss and
for any module that one of the runs did not finish. A declaration that moves
from an equal term to an alternative body is a loss. Runs with other sources
or another oracle are refused.

`library.py --limit SECONDS` raises the deadline per file on a loaded machine.
The report states the limit. A file with a timeout at one limit and a result at
another is not a change of the elaborator.

`library.py --jobs N --memory GB` measures several files at once. It admits a
file when the memory recorded in `library-cost.json` fits beside the running
ones. `--cache DIR` keeps Lean's references, keyed by source, oracle, Lean
version and search path. A file whose process is killed from outside is
repeated once and never recorded. `library_server.sh REVISION` builds the
driver and does all of this with 16 GB.

The driver loads compiled tactics from `LOEB_RUNTIME_DIR`, by default
`runtime/compiled` beside the program or beside its folder. Run the scripts from the checkout
that the driver was built from. The survey records the digests of these files
and refuses to start without them.

## All modules

`full_survey.py` measures every module of Init, Std, Lean and Mathlib that has
a source file and an .olean: 10,999 modules in 44 parts of at most 250. `plan`
fixes the list and the digests of the driver, harness and references. `run
--part K` measures one part and continues after a stop. `status` prints the
totals so far. A driver above 8 GB is stopped and recorded as "memory limit".
The order is a hash of the module name, so the first parts
already estimate the whole. It uses no reference cache.
`plan --sample N --seed S` draws N modules instead, without the six target files
and the 80 files of the frozen survey, and `report` renders the shares, an
interval and the causes. A drawn sample is used once.

## Canary

`canary.sh BASE.json` checks fourteen library files by declaration name in about
two minutes with 14 GB, once Lean's references are cached. It needs a built
`.build/loeb-elab`, `MATHLIB` and `LEAN_PATH`. Exit 1 means a lost declaration
or a newly wrong type; exit 2 means that a file was not measured and says
nothing about the change. It writes `.build/canary.json`, the next base. Make a
base from a survey with `canary.py --from-survey DIR OUT.json`. The canary does
not replace the survey of the 80 files.

## End-to-end time

`end_to_end.py` times `loeb check` against `lean` on modules that match
completely. It alternates which program runs first, discards the first pair,
and writes each sample with the load of the machine. It makes no claim when the
two ranges overlap. Lean is started without the elan wrapper.

    python3 bench/elab/end_to_end.py --loeb /absolute/loeb --loeb-elab /absolute/driver --mathlib /absolute/mathlib --out times.json Init.Data.String.Hashable

## Library discovery and integration checks

The [strict library survey](library.md) uses a fixed discovery manifest, separate
from the six tuning targets. Run `library.py --mathlib /absolute/mathlib
--loeb-elab /absolute/driver --out /path/to/checkpoints --jobs 1
--report bench/elab/library.md` with the Mathlib dependency LEAN_PATH.
An interrupted run resumes using the same source, binary, oracle and manifest.
The cap is two concurrent files; count other active benchmarks against it.
The file deadline (120 seconds by default) covers real Lean, strict Löb and verification.
Do not use a second discovery seed. At final validation only, a private
seed file, disjoint manifest, checkpoint directory and report all stay outside
the checkout. Do not publish the seed, manifest or final module names.

For each announced integration base, build the driver from that revision. Record paired
coverage for all six files with `merge_six.py --base REV --loeb-elab /absolute/driver
--mathlib /absolute/mathlib`. Capture the full performance/profile report with
`measure.py` on the latest revision, then pass its directory to `merge_six.py
--measurements DIR`. The checked-in [history](six-history.json) stores separate
strict and recovery verdict totals for each file at each revision. Never reuse
a driver from another revision.


The primary library measure runs only on an announced integration base. Do not
schedule polling or reruns. Every source-oracle run returns both term DAGs and
per-command local declarations from the same Lean elaboration. `roots.py`
supplies strict failed-command ancestry; `library_roots.py` assigns unique
declaration weights, including a separately labeled terminal unvisited suffix.
The JSON checkpoints keep individual events; `library.md` groups them across
the sample and identifies the first observed root of each module. A failure of
Lean itself does not authorize substituting compiled terms for source evidence.

## Structural type differences

The term-match classes and historical strict coverage remain unchanged. For
each `different type`, `compare.py` additionally batches the serialized type
and universe parameters through `DumpEnv.lean --types FILE MODULE CANDIDATES`.
The oracle decodes the type root (never the value), checks it with `Kernel.check`
and checks its kind reduces to a sort. It aligns declaration universe
parameters by position and calls `Kernel.isDefEq`, preserving errors separately
from false. A different number of universe binders is a signature mismatch.
Binder annotations remain part of structural comparison even though they
alone do not change kernel conversion. Type conversion alone never verifies a
body, and no audit class earns strict term-match credit.

The `type_audit` rows split structural discrepancies into (a) conversion failures,
invalid types/signatures, (b) definitionally equal types, and (c) witnessed
upstream failures. The diagnostic for (c) requires an earlier failed name,
a missing reference constant, and a new, used implicit binder of the same name.
Per-command family or type links can carry that witness to generated constants;
the report keeps both the kernel outcome and the witness. Exceptions such as
resource limits or unknown names without supporting evidence stay unchecked,
never category (a). No diagnostic recovery artifact is source evidence.

To re-audit a measured discovery run without repeating unrelated modules, use
`audit_library_types.py --checkpoints DIR --loeb-elab /absolute/driver --mathlib
/absolute/mathlib --base REV --report FILE.md`. It checks the archived binary
digest, source hashes, Lean/Mathlib versions, strict counts and discrepancy
names before writing a report. The original checkpoints are read only.
