# Differential source rejection

Build the root executable with Blood 0.0.28 and use the Lean 4.35.0 executable directly:

    blood build loeb.main -o .build/loeb
    python3 bench/elab/reject.py --loeb .build/loeb --lean /path/to/lean-4.35.0/bin/lean --mathlib /path/to/mathlib-v4.35.0 --output /tmp/loeb-verdicts

The default seed is 270435. The catalog pins 92 declaration bodies by source module, UTF-8 byte range, and SHA-256. They are from the six comparison targets and two modules in the harness library sample (Init.Data.Nat.Power2.Basic and Mathlib.Basic.Nonempty). The originating command emitted a declaration whose type, metadata and body matched the Lean export after erasing binder names and let flags.

The runner copies the written declaration without its attributes, renames it to a fresh name, and supplies a recorded import and lexical context. This isolates each source mutation from unrelated earlier errors. Lean must accept every unmodified parent. A parent that Löb reports as unsupported is printed as lost, its mutations stay in the corpus, and the run exits with status 2; any other baseline difference stops the run. Ten operators generate edits; the runner removes duplicate source files, shuffles within each operator, then samples operators in round-robin order. Some edits preserve typing. An unsupported result is recorded separately from a rejection. A timeout, unrecognized exit, or false accept fails the run and saves the source. The output directory also retains both diagnostics for every case, the binary digest and the corpus digest.

`reject_files.txt` holds whole files that Löb once accepted and Lean refuses. The runner checks them before the mutations; `--files` checks only them.

This tests the verdict on these sources, not completeness of the elaborator or a proof of soundness. In particular it does not test arbitrary command attributes, module visibility, or every combination of compiler options. The standalone CLI also has regression cases for missing generated declarations and computability.

Result on `12cbd7b`, and the same table on `70e3a88`: 1,000 mutations, no false accept, no timeout. All 92 parents are accepted.

| Mutation | Both accept | Lean accepts, Löb rejects | Lean accepts, Löb unsupported | Both reject | Lean rejects, Löb unsupported | False accepts | Tool failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| name | 17 | 0 | 0 | 79 | 31 | 0 | 0 |
| argument | 5 | 0 | 0 | 81 | 41 | 0 | 0 |
| literal | 20 | 0 | 0 | 18 | 14 | 0 | 0 |
| universe | 31 | 0 | 0 | 51 | 45 | 0 | 0 |
| binder kind | 73 | 0 | 0 | 43 | 10 | 0 | 0 |
| drop tactic | 0 | 0 | 0 | 2 | 2 | 0 | 0 |
| drop hypothesis | 38 | 0 | 0 | 51 | 7 | 0 | 0 |
| wrong type | 2 | 0 | 0 | 45 | 79 | 0 | 0 |
| duplicate name | 0 | 0 | 0 | 89 | 0 | 0 | 0 |
| wrong end | 0 | 0 | 0 | 126 | 0 | 0 | 0 |
| all | 186 | 0 | 0 | 585 | 229 | 0 | 0 |

Earlier bases, same 1,000 mutations: `926c454` 186 both accept, 490 both reject, 324 unsupported; `78d0302` 186, 491, 323; `f7b04fc` 186, 530, 284; `bd5819b` 186, 577, 237. None had a false accept. From `926c454` to `bd5819b` the parent `Nat.isPowerOfTwo_one` was unsupported, because `abbe45b` had removed the native `decide` tactic.
