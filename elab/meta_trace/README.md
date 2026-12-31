# Replay sampled Lean meta calls

The collector instruments three entry points in a private copy of Lean 4.35.0.
For each operation, it counts calls outside recursive invocations of that
operation. It elaborates each module twice with asynchronous elaboration
disabled: the first pass counts calls, and the second selects evenly spaced
calls. The collector checks the two counts and each quota before accepting the
stream. The sample contains 10,000 equality checks, 10,000 reductions and
5,000 instance searches.

Set `LEAN_ROOT` to the output of the pinned compiler's `--print-prefix`,
`MATHLIB` to the source root of built Mathlib 4.35.0, and `LEAN_PATH` to its
library search path including Lean's library. From the repository root:

```sh
python3 elab/meta_trace/build.py "$LEAN_ROOT" /tmp/loeb-meta-probe
python3 elab/meta_trace/collect.py /tmp/loeb-meta-probe/capture "$MATHLIB" /tmp/loeb-meta-data
nice blood build loeb.meta_replay.main --release -o /tmp/loeb-meta-replay
python3 elab/meta_trace/run.py /tmp/loeb-meta-replay /tmp/loeb-meta-data /tmp/loeb-meta-results "$LEAN_PATH"
python3 elab/meta_trace/report.py /tmp/loeb-meta-results
```

Each compressed JSONL stream records inputs, output, local declarations,
reachable metavariables, assignment changes, transparency, option bits and
elapsed time. Local and constant names retain their components. The replay
compares raw assignments and result terms, not just their types. Capture
exceptions, unsupported options and missing context are not negative answers.
The worker loads the final public module environment and restricts instance
lookup to the local instances and source-module instances active at the call.
Private declarations, other environment extensions, and warm Lean caches are
not reconstructed.
Differences are leads to reproduce, not proofs of a defect. Per-call timing
excludes decoding and import; the two engines do not have identical cache state.

The fixed four-module sample is in `sample/`; use it instead of rerunning the
collector when comparing two Löb revisions. `sample/census.json` holds the
unsampled per-module counts in equality, reduction, instance order.

## Fixed-sample result

At `6ef7182`, using the included sample and the four final public Mathlib
module environments:

| Operation | Equal | Different result | Different assignment | Unsupported | Equal, slower than 10× |
| --- | ---: | ---: | ---: | ---: | ---: |
| isDefEq | 6,020 | 8 | 4 | 3,968 | 39 |
| whnf | 6,016 | 0 | 0 | 3,984 | 109 |
| synthInstance | 3,087 | 23 | 0 | 1,890 | 355 |

All 25,000 sampled calls produced a row. The eight differing equality decisions
were accepted by Lean. Before the assignment compression and unification changes,
287 equality calls had different assignments; the new count is four. The most
frequent unsupported inputs were unrepresented meta configurations (6,770),
Lean exceptions (1,587), and expression metadata (982). The timing column
excludes zero-duration Lean observations and is not an end-to-end benchmark.

## Equality-only replay

Use `collect.py … --equality-only` to capture 20,000 equality calls, or use
`equality_sample/` directly as the data argument to `run.py`. This is a new
deterministic sample across the same four files. The four quotas were 3,907
(Relation), 6,605 (List.Basic), 3,714 (Filter.Basic) and 5,774 (Finset fold).

At `78de96d`, 12,005 calls matched both decision and assignments, 13 differed
on the decision, 11 differed only on assignments, and 7,971 were unsupported.
All 13 differing decisions were accepted by Lean. Among matched calls, 101
took over ten times as long in this run. Comparing applied projection heads
resolved eight previously differing decisions on the exact same inputs.

The source-command results in `library_first_failures.json` use the earliest
reported root by byte position in each frozen survey file. Acceptance means
that the source command produced a kernel-checked declaration. It does not
establish structural parity: in particular, the accepted `Matrix.proj_diagonal`
selects a different `SMulCommClass` instance in its type than Lean does.

## Replay coverage on the merged frontend

The recaptured samples use the same call IDs and quotas. Before adding the
instance visibility data, we compared all original fields except timing and the
refined exception tag: all 45,000 input/output records matched. The probe now
distinguishes Lean's internal stuck exception from other exceptions. A stuck
outcome counts as equal only if Löb also postpones and the assignments match.
Scope-argument/delayed metavariables and erased expression metadata still
prevent exact reconstruction. An unavailable constant is not a negative answer.

At `941600f`, the equality-only sample has 18,130 matches, 45 different
decisions (all accepted by Lean), 43 assignment differences and 1,782 unsupported
calls. In the mixed sample, 9,288 reductions match, none differ and 712 are
unsupported; 4,843 instance searches match, 46 differ and 111 are unsupported.
Of the matching instance searches, 1,426 are matching stuck outcomes. The
per-cause counts before and after are in `coverage.json`; labels are exclusive
and an input may move to a later check after an earlier restriction is removed.

For the 101 originally flagged equality calls, replayed in order per module in
four passes per process, all outcomes remained equal. Eight first-pass times
exceeded ten times the original Lean time; no median of the three warm passes
did. Module initialization, lazy declaration decoding, CPU contention and the
original Lean cache state affect this comparison. This is not a throughput
speedup claim.
