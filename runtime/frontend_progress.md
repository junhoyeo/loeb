# Compiled frontend and tactic replay

The target is to run Lean 4.35.0's frontend on `theorem Tiny.answer : 1 = 1 := rfl`, retrieve the declaration, and compare its type and value with Lean. A successful initializer, macro expansion, or native fallback is not a frontend success.

| Probe | First stop or observation | Change and evidence |
|---|---|---|
| Pure runtime oracle | Missing primitives in all ten workloads on the initial VM | On rt/lib c913dca, all 200 outputs matched Lean. Repeated after aafe5a9, 35065a0 and 49f4260. |
| Frontend initialization | Random bytes on the pure entry | The VM owner wired the host entry; initialization subsequently reached environment lookup, pointer identity, RC transitions and string comparison. |
| Frontend initialization | lean_string_memcmp | aafe5a9: matched native byte comparisons including NUL and partial UTF-8 code points. The VM owner observed the next stop after 108 initializers, 818 of 2,375 modules, and 99,499 dispatches. |
| Frontend initialization | lean_array_propagate_mark | 35065a0: array marks propagate without marking aliases. Native Lean and Blood agreed on 128 histories. The VM owner then observed 2,444 initializers, 1,237 of 2,375 modules, and 24,299,125 dispatches. |
| Frontend initialization | lean_string_contains | 49f4260: consumes the string and compares Unicode scalars. Matched 128 Lean cases; the Tiny theorem probe then completed 4,934 initializers, 2,305 of 2,375 modules, and 27,703,099 dispatches. |
| Frontend initialization | lean_io_basemutex_new | Observed with rt/lib 5383cd9 + rt/vm 4873e6f. After synchronization support, the VM owner reported **all 5,006 initializers and all 2,375 modules complete**. |
| Frontend execution | lean_uint64_to_float | First reported after initialization at 27,815,903 dispatches. a488cca matches Lean on 128 UInt64 conversions plus rounding boundaries. |
| Frontend execution | lean_io_as_task | Direct replay with a488cca and rt/vm 933e086: all 5,006 initializers and 2,375 modules complete, 28,261,161 dispatches. Reported to the IO/task owner. No Tiny declaration returned. |
| Frontend execution | lean_string_utf8_set | Reported by the VM owner after IO.asTask and the profiler-disabled closure path: 28,650,930 dispatches. |
| Frontend execution | lean_string_posof | Reported after 28,666,842 dispatches. Character search returns the first UTF-8 byte offset, or byte size on a miss. |
| Frontend execution | lean_string_pushn | Direct replay on rt/vm 7be44d8 after position lookup: 28,666,893 dispatches. Added repeated character append. |
| Frontend execution | lean_get_stdout | The same probe with both string externs completed all 5,006 initializers and 2,375 modules, then stopped at 28,667,627 dispatches. Handed to the host IO owner. No Tiny declaration returned. |
| Frontend execution | lean_bool_to_uint64 | VM owner reported 136,097,192 dispatches on rt/vm 1b36caa after loading Init, evaluating constants and redirecting stderr. The v4.35.0 ABI widens the unboxed byte exactly like lean_uint8_to_uint64. |
| Frontend execution | lean_instantiate_level_mvars | Direct Tiny replay with Bool widening: 136,136,478 dispatches. All 5,006 initializers and 2,375 modules completed. Handed to the VM/meta owner; no declaration returned. |
| Frontend execution | lean_io_set_heartbeats | Direct replay at rt/vm cefe92d with the Lean object comparison enabled: 136,785,517 dispatches after all initializers. Host runtime stop; the theorem has not yet returned. |

The VM owner maintains the effectful execution entry, including initialization, and the native local/metavariable context adapter. The pure runtime lane maintains conversions between native term/name/level arenas and owned Lean objects. At rt/vm 424e033 the VM owner verified that the synchronous Tiny frontend returned the same type and proof object graph as Lean (137,201,895 dispatches); an ill-typed proof was rejected. The compiled tactic checks below are separate.

## Expression transport for compiled tactics

The native side closes the goal over its locals; the adapter transports the closed target and accepts only a closed proof for assignment. Expression transport is independently checked on open and closed subterms, all four binder flags, both let flags, shared applications, projection indices, Unicode and embedded-NUL strings, 129-bit naturals, dotted string name limbs, numeric name limbs, all level constructors, and distinct expression/free/universe metavariable identities. Native nodes have no metadata-expression variant, so decoding an Expr.mdata returns Missing rather than silently erasing metadata. Unknown VM variable names likewise have no native id. The recursive converter has a depth limit of 512.

To reproduce the 1,000-term comparison with Lean 4.35.0, copy runtime/convert_expr_oracle.lean to a temporary directory as ConvertFixture.lean, compile it there with lean -o ConvertFixture.olean ConvertFixture.lean, then run:

    blood run loeb.convert_check.main -- "FIXTURE_DIRECTORY:LEAN_PREFIX/lib/lean"

Each case compares a converted native expression to an independently generated Lean expression with structural equality including binder information. Both VM expressions are decoded and checked against the original interned native term id. The native side retains ownership of the arena; the VM results are returned owned and their callers release them. This checks transport, not tactic soundness or execution.

## Compiled tactics on native goals

The native parser reads the example and the native term elaborator handles its header. The native tactic hook exports the resulting goal, its actual local context, and its tactic syntax to the initialized IR VM. The adapter runs Lean 4.35.0's registered elaborator via Elab.runTactic. It refuses remaining goals, metavariables, and sorry. Auxiliary definitions and theorems created during that tactic are unfolded against the initial environment before returning the proof. Strict expression conversion still rejects metadata; conversion for kernel checking can erase metadata wrappers because they are definitionally transparent.

| Native source | Result on the same integrated VM | Dispatches, including imports and initialization |
|---|---|---:|
| example (n : Nat) : n ≤ n.succ := by omega | Original goal assigned; closed proof checked by Löb's kernel | 136,078,289 |
| example (P : Prop) (h : P) : P := by grind | Original goal assigned; closed proof checked by Löb's kernel | 135,286,534 |

To reproduce, compile runtime/convert_tactic_adapter.lean as TacticAdapter.olean in a temporary directory with Lean 4.35.0, then run the following for each tactic:

    blood run --release loeb.convert_tactic_check.main -- "ADAPTER_DIRECTORY:LEAN_PREFIX/lib/lean" omega
    blood run --release loeb.convert_tactic_check.main -- "ADAPTER_DIRECTORY:LEAN_PREFIX/lib/lean" grind

run_lean_tactic_io requires a VM environment for the current command. The probe's two sources import only Init and have no prior declarations. The ordinary file driver does not yet publish a synchronized environment at each source position, so these results do not imply that all library occurrences of grind are solved. Nonempty open declarations and custom options are not transported yet.

## Fixed-import grind replay

Lean 4.35.0 recorded 105 executions of the registered `evalGrind` handler in the six sources. Of these, 49 have same-file constants in an entry goal, a local declaration, or a hole type. The other 56 were attempted using only the ordered header imports in the interpreted environment. No current-file environment or simp database is restored. Tactic syntax can still refer to a same-file lemma: the missing `dropLast_eq_nil_iff` was an actual rejection in this restricted environment. All eligible events in this capture had a single entry goal.

| Source | Recorded | Excluded | Solved | Unsupported | Timed out | Rejected | Setup (s) | Calls (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Init.Prelude | 0 | 0 | 0 | 0 | 0 | 0 | — | — |
| Init.Core | 0 | 0 | 0 | 0 | 0 | 0 | — | — |
| Mathlib.Basic.Logic.Basic | 15 | 8 | 7 | 0 | 0 | 0 | 89.164 | 5.512 |
| Mathlib.Logic.Function.Basic | 13 | 10 | 2 | 1 | 0 | 0 | 83.401 | 7.092 |
| Mathlib.Data.List.Basic | 47 | 4 | 9 | 31 | 2 | 1 | 126.446 | 50.611 |
| Mathlib.Logic.Relation | 30 | 27 | 3 | 0 | 0 | 0 | 86.154 | 8.608 |

This baseline uses VM 7485def with the version queries, before exact-division support. The first missing externs were expression ordering (19), exact integer division (10), and addition of a generated declaration (3). A solved event returned a proof checked by the native kernel, then assigned the original native goal. Each file with eligible calls used one VM and bridge; each call had a fresh Lean metacontext, a 50-million dispatch budget, a five-million native fuel budget and rollback of native assignments. Wall times on the shared host include contention.

Per-event seconds, steps, positions, exclusions and diagnostics are in [compiled_grind_baseline.jsonl](../bench/elab/compiled_grind_baseline.jsonl). To reproduce:

1. Compile the declarations from bench/elab/DumpEnv.lean (up to its main) as DumpEnv.olean in a scratch directory, and add that directory plus the built Mathlib library roots to LEAN_PATH. Use Lean 4.35.0.
2. For each file run `lean --run bench/elab/tactic_capture.lean SOURCE MODULE OUT/MODULE grind-imports > OUT/MODULE/events.jsonl`, with LOEB_CAPTURE_MATHLIB_OPTIONS=1 for Mathlib and 0 for Init. Create the output directories first.
3. Run `python3 bench/elab/compiled_grind.py prepare OUT`. Build `blood build --release loeb.grind_batch.main -o OUT/replay`, then run `OUT/replay OUT/MODULE MODULE ROOTS > OUT/MODULE/results.jsonl` for each module. ROOTS is a colon-separated list containing runtime/compiled, Mathlib and dependency roots, and Lean's lib/lean.
4. Run `python3 bench/elab/compiled_grind.py summarize OUT`. An absent event result is reported as unmeasured, including when initialization fails.
