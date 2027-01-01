# Soundness of zero-clone kernel replay for compiled tactics

1. The Lean VM (`FileRuntime`) is untrusted: every tactic or term it returns is decoded back into native terms (`expr_from_vm_for_kernel`) and checked before any replay answer is recorded.
2. Inside `command_replay_attempts`, each `compiled_service_request` is bracketed by `let bmark = b.save()?` and an unconditional `b.restore(bmark)` (executed whether the service call succeeds or fails).
3. During `compiled_service_request`, `compiled_check_aux` -> `compiled_kernel_check` rejects `sorryAx`, free variables, and unknown constants, admits all referenced dependencies and tactic auxiliaries into `b`, and runs `b.kernel.check(proof, target)`.
4. Because `b.restore(bmark)` always runs immediately after `compiled_service_request`, speculative kernel ids (and every `b.admitted` entry, term, level, literal, cache, and pending inductive added since `b.save()`) never survive across rollback.
5. `Kernel.restore` enforces that a kernel restores only to a state it recorded itself at the top of its LIFO save stack and truncates `Kernel` in O(delta), while `Bridge.restore` truncates `b.admitted` in lockstep, matching a throwaway `b.clone()`.
6. Native elaboration `State` still rolls back via `module_continue(mut s, baseline.clone())` so replay keys and `fvar`/`mvar` arenas stay bit-identical across attempts.
7. When `command_replay_attempts` finishes on the replayed attempt, `command_replay_tactics` returns `first` to the driver (`elab/main.blood` and `elab/command_check.blood`).
8. The driver then lowers and checks every surviving declaration of the command through `command_admit_tree(mut b, mut s, i, ...)` -> `Bridge.admit(s, i)` on the driver's real kernel before inserting into `b.admitted` or calling `file_runtime_accept`.
9. A failed command rolls `State` back to `baseline` and discards `rt.vm`'s undo log via `file_runtime_discard`, leaving zero kernel ids in `b.kernel` or `b.admitted`.
10. Regression tests in `elab/command_compiled_tests.blood` verify refusal and zero leaked kernel/`Bridge.admitted` ids for a wrong-type term, an unknown constant, a valid proof of another statement with an auxiliary theorem, and out-of-order/duplicate restores.
