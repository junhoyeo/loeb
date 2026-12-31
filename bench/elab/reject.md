# Differential source rejection

Build the root executable with Blood 0.0.28 and use the Lean 4.35.0 executable directly:

    blood build loeb.main -o .build/loeb
    python3 bench/elab/reject.py --loeb .build/loeb --lean /path/to/lean-4.35.0/bin/lean --mathlib /path/to/mathlib-v4.35.0 --output /tmp/loeb-verdicts

The default seed is 270435. The catalog pins 92 declaration bodies by source module, UTF-8 byte range, and SHA-256. They are from the six comparison targets and two modules in the harness library sample (Init.Data.Nat.Power2.Basic and Mathlib.Basic.Nonempty). The originating command emitted a declaration whose type, metadata and body matched the Lean export after erasing binder names and let flags.

The runner copies the written declaration without its attributes, renames it to a fresh name, and supplies a recorded import and lexical context. This isolates each source mutation from unrelated earlier errors. Both programs must accept the unmodified parent on every run. Ten operators generate edits; the runner removes duplicate source files, shuffles within each operator, then samples operators in round-robin order. Some edits preserve typing. An unsupported result is recorded separately from a rejection. A timeout, unrecognized exit, or false accept fails the run and saves the source. The output directory also retains both diagnostics for every case, the binary digest and the corpus digest.

This tests the verdict on these sources, not completeness of the elaborator or a proof of soundness. In particular it does not test arbitrary command attributes, module visibility, or every combination of compiler options. The standalone CLI also has regression cases for missing generated declarations and computability.

| Mutation | Both accept | Lean accepts, Löb rejects | Lean accepts, Löb unsupported | Both reject | Lean rejects, Löb unsupported | False accepts | Tool failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| name | 17 | 0 | 0 | 27 | 83 | 0 | 0 |
| argument | 5 | 0 | 0 | 34 | 88 | 0 | 0 |
| literal | 20 | 0 | 0 | 7 | 25 | 0 | 0 |
| universe | 31 | 0 | 0 | 0 | 96 | 0 | 0 |
| binder kind | 73 | 0 | 0 | 35 | 18 | 0 | 0 |
| drop tactic | 0 | 0 | 0 | 1 | 3 | 0 | 0 |
| drop hypothesis | 37 | 0 | 1 | 46 | 12 | 0 | 0 |
| wrong type | 2 | 0 | 0 | 23 | 101 | 0 | 0 |
| duplicate name | 0 | 0 | 0 | 89 | 0 | 0 | 0 |
| wrong end | 0 | 0 | 0 | 126 | 0 | 0 | 0 |
