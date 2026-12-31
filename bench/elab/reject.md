# Differential source rejection

Build the root executable with Blood 0.0.28 and use the Lean 4.35.0 executable directly:

    blood build loeb.main -o .build/loeb
    python3 bench/elab/reject.py --loeb .build/loeb --lean /path/to/lean-4.35.0/bin/lean --mathlib /path/to/mathlib-v4.35.0 --output /tmp/loeb-verdicts

The default seed is 270435. The catalog pins 92 declaration bodies by source module, UTF-8 byte range, and SHA-256. They are from the six comparison targets and two modules in the harness library sample (Init.Data.Nat.Power2.Basic and Mathlib.Basic.Nonempty). The originating command emitted a declaration whose type, metadata and body matched the Lean export after erasing binder names and let flags.

The runner copies the written declaration without its attributes, renames it to a fresh name, and supplies a recorded import and lexical context. This isolates each source mutation from unrelated earlier errors. Lean must accept every unmodified parent. A parent that Löb reports as unsupported is printed as lost, its mutations stay in the corpus, and the run exits with status 2; any other baseline difference stops the run. Ten operators generate edits; the runner removes duplicate source files, shuffles within each operator, then samples operators in round-robin order. Some edits preserve typing. An unsupported result is recorded separately from a rejection. A timeout, unrecognized exit, or false accept fails the run and saves the source. The output directory also retains both diagnostics for every case, the binary digest and the corpus digest.

This tests the verdict on these sources, not completeness of the elaborator or a proof of soundness. In particular it does not test arbitrary command attributes, module visibility, or every combination of compiler options. The standalone CLI also has regression cases for missing generated declarations and computability.

Result on `926c454`: 1,000 mutations, no false accept, no timeout. 91 of 92 parents are accepted. `Nat.isPowerOfTwo_one` is unsupported since `abbe45b`, which removed the native `decide` tactic in favour of the runtime handler.

| Mutation | Both accept | Lean accepts, Löb rejects | Lean accepts, Löb unsupported | Both reject | Lean rejects, Löb unsupported | False accepts | Tool failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| name | 17 | 0 | 0 | 56 | 54 | 0 | 0 |
| argument | 5 | 0 | 0 | 41 | 81 | 0 | 0 |
| literal | 20 | 0 | 0 | 9 | 23 | 0 | 0 |
| universe | 31 | 0 | 0 | 51 | 45 | 0 | 0 |
| binder kind | 73 | 0 | 0 | 35 | 18 | 0 | 0 |
| drop tactic | 0 | 0 | 0 | 1 | 3 | 0 | 0 |
| drop hypothesis | 38 | 0 | 0 | 46 | 12 | 0 | 0 |
| wrong type | 2 | 0 | 0 | 40 | 84 | 0 | 0 |
| duplicate name | 0 | 0 | 0 | 88 | 1 | 0 | 0 |
| wrong end | 0 | 0 | 0 | 123 | 3 | 0 | 0 |
| all | 186 | 0 | 0 | 490 | 324 | 0 | 0 |
