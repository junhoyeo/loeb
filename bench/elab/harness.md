# Comparing source elaborators

Run `python3 bench/elab/compare.py FILE.lean` with `loeb-elab` on PATH or
pass `--loeb-elab /path/to/binary`. Set LEAN_PATH for external imports; pass
`--mathlib /absolute/path/to/mathlib` for a Mathlib source. The driver is invoked
as `loeb-elab FILE.lean [--mathlib DIR]`. Use `--details` for per-constant
results or `--evidence saved.jsonl` to replay stdout from a previous run.
The exit status is zero only for a nonempty exact match with no unmatched rows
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
binder names and annotations are retained. DAG numbering and sharing may differ.

The frontend's per-command JSONL can add a `declarations` array of objects in
this format. It may contain any number of generated constants. A successful
named row without evidence is an error, even if it claims kernel acceptance.
Unsupported or failed rows should include a name and reason; a failure that
cannot be attributed to a particular declaration is reported separately.
Missing declarations remain in the denominator. For a different body with
identical universes, type and metadata, the oracle decodes the candidate and
calls Lean's kernel using the reference type. Such a result is weaker than
exact equality (even a different natural number may typecheck). Rechecks
conservatively disallow self-reference, sorryAx, and new local dependencies.
No schema field can request or override a passing verdict.

    nice python3 bench/elab/compare_tests.py
