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
The worker loads the final public module environment; call-site private
declarations, environment changes and warm Lean caches are not reconstructed.
Differences are leads to reproduce, not proofs of a defect. Per-call timing
excludes decoding and import; the two engines do not have identical cache state.

The fixed four-module sample is in `sample/`; use it instead of rerunning the
collector when comparing two Löb revisions. `sample/census.json` holds the
unsampled per-module counts in equality, reduction, instance order.
