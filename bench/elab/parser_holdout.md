# Seeded unseen-file comparison

Selection was frozen in commit `92f4541` before inspecting parser results. Seeds, exclusions and complete module lists are in [parser_holdout_files.json](parser_holdout_files.json). The 300-file development set contains 100 Init/Std and 200 Mathlib files. The 100-file holdout is disjoint. The macro sample was drawn from the development set before measuring. Sampling used balanced round-robin strata, not uniform sampling by file size.

| Run | Files with usable Lean oracle | Whole files exact, all selected files | Exact commands, oracle available |
|---|---:|---:|---:|
| Development baseline | 300/300 | 197/300 (65.7%) | 13,000/13,676 (95.1%) |
| Development after fixes | 300/300 | 227/300 (75.7%) | 13,288/13,676 (97.2%) |
| Untuned validation | 100/100 | 72/100 (72.0%) | 5,753/5,856 (98.2%) |

Whole-file passes parse contiguously, including a confirmed EOF. For nonmatching files the command comparison retries at independently supplied Lean command offsets. Neither those offsets nor a correct prefix are credited as a whole-file pass.

| Stratum | Whole files exact | Commands exact |
|---|---:|---:|
| Development after fixes: Init | 45/50 (90.0%) | 3,060/3,104 (98.6%) |
| Development after fixes: Std | 46/50 (92.0%) | 1,209/1,221 (99.0%) |
| Development after fixes: Mathlib | 136/200 (68.0%) | 9,019/9,351 (96.4%) |
| Untuned validation: Init | 13/16 (81.2%) | 1,944/1,972 (98.6%) |
| Untuned validation: Std | 14/17 (82.4%) | 733/736 (99.6%) |
| Untuned validation: Mathlib | 45/67 (67.2%) | 3,076/3,148 (97.7%) |

52 development files gained exact commands; 0 lost exact commands. 13 development files and 4 validation files contained only a header.

## First differences

One first mismatch per nonmatching file, grouped by the first observable symptom. A rejected declaration does not identify the unsupported term inside it.

| First difference | Development before | Development after | Holdout |
|---|---:|---:|---:|
| Declaration could not be parsed (inner cause unclassified) | 51 | 44 | 15 |
| Other child or command-boundary difference | 14 | 6 | 6 |
| Missing main module in private syntax kind | 9 | 0 | 0 |
| Default binder tactic wrapped as a term | 6 | 3 | 1 |
| Deprecated-module command | 4 | 0 | 0 |
| Symbol recognized as an identifier | 4 | 4 | 2 |
| Unsupported command: Lean.Parser.Command.in | 4 | 4 | 2 |
| Unsupported command: Lean.Parser.Command.syntax | 2 | 2 | 0 |
| Unsupported command: Lean.Parser.Command.variable | 2 | 3 | 0 |
| Unsupported command: Mathlib.Notation3.notation3 | 2 | 2 | 0 |
| Grind pattern or its constraints | 1 | 0 | 0 |
| Node kind, arity or span differs | 1 | 1 | 1 |
| Structured Verso documentation | 1 | 1 | 0 |
| Unsupported command: Lean.Parser.Command.attribute | 1 | 1 | 0 |
| Unsupported command: Lean.runCmd | 1 | 1 | 0 |
| Unsupported command: Lean.Parser.Command.elab | 0 | 1 | 0 |
| Unsupported command: Lean.Parser.Command.syntaxAbbrev | 0 | 0 | 1 |

## Aggregate parser time

| Run | Timed files | Löb attempts (s) | Lean parses (s) | Contiguous exact files | Löb / Lean on exact files (s) |
|---|---:|---:|---:|---:|---:|
| Development baseline | 300 | 4.992 | 5.290 | 197 | 2.473 / 2.152 |
| Development after fixes | 300 | 4.812 | 5.290 | 227 | 3.147 / 3.749 |
| Untuned validation | 100 | 1.646 | 1.437 | 72 | 0.798 / 0.717 |

Times exclude imports, elaboration, serialization, and reference generation. Lean uses its cumulative `parsing` profiler category. Löb sums monotonic intervals around `parse_command`; for a failed file the table uses its single isolated traversal, including unsuccessful attempts, rather than adding an earlier partial traversal. Only the last column measures comparable successful work. These are development builds and single runs on a loaded host.

## Macro expansion

| Run | Exact one-step outputs | Exact nonempty files | No recorded expansions | Replay setup failures |
|---|---:|---:|---:|---:|
| Before | 12,253/12,655 (96.8%) | 19/46 (41.3%) | 4 | 0 |
| After | 12,414/12,655 (98.1%) | 21/46 (45.7%) | 4 | 0 |

The replay compares the selected registered handler on real Lean input against one fresh Lean step with the same starting scope and module. Raw spellings, node kinds, child order and scoped names are compared. An empty InfoTree sample is not a full-file success. A replay setup failure counts as zero exact outputs.

Most frequent remaining handler differences:

- `_private.Mathlib.NumberTheory.Padics.Hensel.0._aux_Mathlib_NumberTheory_Padics_Hensel___macroRules__private_Mathlib_NumberTheory_Padics_Hensel_0_termNewton_seq_1`: 49
- `_private.Mathlib.NumberTheory.Padics.Hensel.0._aux_Mathlib_NumberTheory_Padics_Hensel___macroRules__private_Mathlib_NumberTheory_Padics_Hensel_0_termT_1`: 33
- `CategoryTheory._aux_Mathlib_CategoryTheory_Category_Basic___macroRules_CategoryTheory_aesop_cat_1`: 32
- `PiNotation.replacePiNotation`: 22
- `_private.Mathlib.NumberTheory.Padics.Hensel.0._aux_Mathlib_NumberTheory_Padics_Hensel___macroRules__private_Mathlib_NumberTheory_Padics_Hensel_0_termSoln_1`: 13
- `«_aux_Init_NotationExtra___macroRules_term_×__1_1»`: 12
- `Lean._aux_Lean_Exception___macroRules_Lean_termThrowError___1`: 11
- `Mathlib.Tactic._aux_Mathlib_Tactic_Convert___macroRules_Mathlib_Tactic_convert!_1`: 8
- `_private.Mathlib.NumberTheory.Padics.Hensel.0._aux_Mathlib_NumberTheory_Padics_Hensel___macroRules__private_Mathlib_NumberTheory_Padics_Hensel_0_termIh_1`: 8
- `«_aux_Init_NotationExtra___macroRules_termΣ'_,__1»`: 6
- `Lean.Elab.Do.expandDoIf`: 5
- `Mathlib.Tactic.TFAE._aux_Mathlib_Tactic_TFAE___macroRules_Mathlib_Tactic_TFAE_tfaeHave_1`: 5

## Measurement details

Baseline: `1a79f13`. Candidate: `1ce8251`. The candidate was frozen before the validation run. The shared Mathlib checkout was read-only. Missing release artifacts were downloaded using the hashes computed by Mathlib’s own Cache.Hashing at v4.35.0 and unpacked into a temporary overlay. The same module search path was supplied to Lean and Löb. The candidate driver also receives the module name used by the reference, so locally declared syntax kinds preserve their private module prefix.

The file-level JSONL records retain exact command counts, first offsets, representative differences, and both timing intervals. The “after” numerator is not extrapolated from repaired examples.

No oracle or runner setup failures remain.

## Reproduce the report

Per-file evidence: [baseline](parser_holdout_data/baseline.jsonl), [candidate](parser_holdout_data/candidate.jsonl), [validation](parser_holdout_data/validation.jsonl).

```sh
python3 bench/elab/parser_holdout_report.py bench/elab/parser_holdout_data/{baseline,candidate,validation}.jsonl
```

Grammar changes covered tactic defaults for explicit binders, match branches and loops in do notation, termination boundaries for loop headers, recursive let declarations, grind-pattern constraints, initialize, and deprecated-module commands. The benchmark driver now supplies the same main module to both parsers. The macro change implements Mathlib.Util.Notation3’s wrapping and substitution of extended binders.
