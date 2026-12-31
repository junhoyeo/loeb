# Function.Basic import on Lean 4.35.0

The workload is a Lean module containing the seven public imports from
`Mathlib/Logic/Function/Basic.lean`, with no declarations. This loads 94,406
indexed constants and leaves 1,512 declarations decoded after parser preparation.
Run the release-built source driver and Lean itself as fresh processes on those
same bytes with the installed Mathlib v4.35.0 search path. Measure child user
plus system CPU time (wait4), including process startup and teardown. Use warm
filesystem caches. Do not compare the full source file as if both elaborators
had completed it.

Seven alternating measurements on the shared Darwin arm64 machine:

| Program | Median CPU, ms |
| --- | ---: |
| Löb before the reader change | 393.41 |
| Löb after | 325.57 |
| Lean 4.35.0 | 868.46 |

The instrumented full-file run separates the overlapping costs. Median of three
runs, elapsed ms: read 117, scan object headers 91, second validation scan 138,
declaration index 67, extension decoding 38 (instance entries 3, simp entries
9). Parser setup took 224 including reads and validation of additional private
parts. Instance discrimination tree insertion during elaboration took 8; the
tree is populated by class on demand. Elapsed values fluctuate with load, do
not sum them or compare them with process CPU.

Compaction lays out children before parents, so the reader can check all fields,
including unused extensions, in the same pass that builds the object-start bitmap.
Malformed forward or interior pointers still fail. Common cached name prefixes
now avoid allocating a stack for the final name limb. No persistent side index,
changes to Lean's files, or changes to visibility and extension semantics are
required. Six native parser runs with reference boundaries and recovery produced
identical command statuses and declaration evidence before and after the change.
