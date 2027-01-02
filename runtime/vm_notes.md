# Running the Lean IR interpreter

The interpreter indexes the imports of a module and reads the compacted signature and implementation parts as a chain. For non-module files whose IR lives in the olean, it uses that image. VM function identifiers are interned Lean names. Vm.call takes registers in the exact IR calling convention; Vm.call_boxed selects the compiled boxed entry point and handles partial application. Vm.apply consumes a closure and owned arguments. Vm.initialize runs initializer entries in dependency order; requesting it is separate from pure evaluation. Unsupported externs return RtError.Missing with the C symbol.

Values are explicit tagged immediates, raw scalar bits, or handles into a slot arena. Live slots have Lean reference counts so reset/reuse and array updates can distinguish shared from unique inputs. Releasing a slot releases its children iteratively and returns the slot to the free list. The List.reverse test exercises both paths and checks that the free list accounts for every allocated slot after the two outputs are released. The VM keeps explicit call frames and a fuel limit.

## Cross-check and benchmark

From the repository root, using Blood 0.0.28 and Lean 4.35.0:

```sh
d=$(mktemp -d)
lean_root=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)
cp runtime/vm_oracle.lean "$d/VmOracle.lean"
(cd "$d" && "$lean_root/bin/lean" -o VmOracle.olean VmOracle.lean)
"$lean_root/bin/lean" --run "$d/VmOracle.lean" > "$d/cases"
"$lean_root/bin/lean" --run "$d/VmOracle.lean" bench > "$d/bench"
blood build loeb.rt_cli.main --release -o "$d/vm"
"$d/vm" "$d:$lean_root/lib/lean" VmOracle "$d/cases"
"$d/vm" "$d:$lean_root/lib/lean" VmOracle "$d/bench" 20000
"$lean_root/bin/lean" --run "$d/VmOracle.lean" listBench 20000
```

The first comparison covers 20 inputs each for List, Array, String, Nat, HashMap, Lean.Name, Lean.Expr, Lean.Json, JSON parsing, and a branch. It exits nonzero on a discrepancy or a missing extern. The benchmark uses separate fixtures; its 100 matching outputs do not count toward that 200-case gate.

These are single measurements on the shared host. Each timed loop invoked the indicated function 20,000 times and produced the same checksum as Lean. Dispatches count VM interpreter loop iterations, including calls and returns. The Lean loop uses a Lean higher-order function and Nat accumulator; the VM driver calls from Blood and accumulates in a host register. These timings do not isolate a comparable single instruction in the two engines.

| Function | VM loop (ms) | VM dispatches/s | Lean loop (ms) | lean --run wall (s) |
| --- | ---: | ---: | ---: | ---: |
| idBench | 2.11 | 37,972,000 | 5.07 | 3.51 |
| listBench | 69.35 | 21,341,000 | 8.51 | 3.53 |
| optionBench | 1.88 | 42,445,000 | 9.79 | 5.09 |
| prodBench | 200.25 | 2,297,000 | 14.19 | 6.20 |
| sumBench | 11.44 | 40,210,000 | 7.85 | 4.78 |

The VM ran all five loops in one process: 2.80 s wall, including 2.44 s to index 2,375 imports of the oracle's umbrella Lean module. No full-frontend timing is implied. With the extern stub the first missing primitives in the larger corpus are lean_nat_dec_eq, lean_mk_empty_array_with_capacity, lean_nat_mul, lean_mk_array, lean_nat_add, lean_string_hash, lean_nat_to_int and lean_nat_mod.

## The import phase of a file run

The first request for a compiled elaborator starts the VM: `fr_start` in `file_runtime.blood`. It has three parts. These are single runs on a very busy host (load above 200), so compare the steps rather than the times. A step is one iteration of the dispatch loop.

| File | Index the IR | Initializers | Import the header | Steps after the initializers | Steps after the header | Heap slots |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `runtime/live/Reject.lean` (only `Init`) | 0.6 s | 3.1 s | 13.4 s | 27.8 million | 133.4 million | 11.9 million |
| `Mathlib/Logic/Relation.lean` | 2.2 s | 5.1 s | 41.0 s | 28.7 million | 256.6 million | 29.9 million |

`import_ir` indexes all of Lean's own modules (2,376 IR images), because the adapter imports `Lean`. That is not the import of the file. The third part is `Loeb.FileRuntime.beginFile`: Lean's `processHeader`, so `importModules` with `loadExts := true`.

One initializer is expensive: the builtin parser `Lean.Parser.Command.declaration` takes 10.0 million of the 27.8 million steps. `Lean.Parser.Command.recallCmd` takes 1.4 million, and no other takes more than 0.35 million.

### Where the steps of the import go

The call stack was sampled every 1,009 steps in the third part for `Reject.lean`: 101,484 samples. The shares are inclusive and overlap. They are lower bounds, for two reasons: a tail call removes its caller, and a call that starts in host code (`Vm.call`, `apply_io`) has a stack of its own.

| Lean function | Share | What it does |
| --- | ---: | --- |
| `importModules` | 98% | |
| `importModulesCore` | 18% | Finds and reads the `.olean` and `.ir` parts of each module |
| `finalizeImport` | 80% | |
| its loop over `data.constNames` | 17% | Fills `privateConstantMap` and `const2ModIdx`, one constant at a time |
| `setImportedEntries` | 4% | Sorts the raw entries by extension; called three times |
| `finalizePersistentExtensions` | 54% | Calls `addImportedFn` of each extension |
| `ScopedEnvExtension.addImportedFn` | 51% | Replays every imported entry through `ofOLeanEntry` and `addEntry` |
| `SimpTheorems.addSimpTheorem`, in it | 21% | Inserts into the discrimination trees |
| `ParserExtension.addEntryImpl`, in it | 9% | Tokens, kinds and parsers |
| `Grind.ExtensionState.addEntry`, in it | 3% | |
| `System.FilePath.posOfLastSep` | 12% | Splits file names |

Not measured: the time of host code inside the import. `lean_region_read` copies every object of a module into the heap, where Lean maps the file, and `Vm.persist` walks object graphs. Neither shows up in the steps.

### What a different import has to keep

These follow from the code, and are not tested:

* The VM asks its own environment for declarations. The kernel bridge uses `lean_environment_find`, and `lean_eval_const` uses `lean_ir_find_env_decl`, which reads `const2ModIdx`, `irBaseExts` and the entries of `declMapExt`.
* The environment is not the only result. `finalizePersistentExtensions` runs the `[init]` declarations of the imported modules (`runInitAttrs`), and these change global references such as `persistentEnvExtensionsRef` and the attribute table. A saved environment needs the references that belong to it, so the heap, `constants`, `initialized`, `region_handles` and `read_regions` of the `Vm` go together.
* The order of the entries matters: `addEntry` runs in the order of the modules and of the entries in each.
* No table was shown to be unused. Which extensions `omega`, `grind` and the other compiled elaborators read is not measured.

A linked step in `ir.linked` saves the map lookup of `ir_step` for straight-line code. On `Reject.lean` it took the user time from 8.8 and 8.5 s to 7.3 and 7.7 s, two runs each.

### Native parts of the import

`projects_native.blood` replaces functions of Lean's library that the start calls most: the loops of `finalizeImport` and `setImportedEntries`, the shift of `Array.insertIdx`, `Name.quickCmp`, and the search for known tokens in `addParserTokens`. A function is replaced only when its declaration has the expected types, and Lean's own code does every step that is not the plain case. The functions that also run in tactics keep the number of allocations, which Lean counts as heartbeats.

`projects_delayed.blood` does not run the import of a scoped or simple extension before compiled code reads its state. The file describes the rules.

`loeb.env_check.main ROOTS FILE.lean` runs the commands of a file with Lean's code alone and with these changes, forces the delayed states at the end or at random points, and compares the sessions: constants, module indices, extension states and global references. `IO.stdGenRef` is left out, because Lean seeds it from random bytes. Both sides run in this VM, so this shows that the changes have no effect; it does not compare the VM with Lean's own process. A global that only one side has evaluated is skipped. The fixture is `runtime/live/Scopes.lean`.

One `omega` with `import Mathlib.Order.Basic` took 5.9 s of CPU before the last three changes (one profile, sampled every ms): 3.1 s for Lean's code in the VM without the initializers, 1.0 s for the initializers, 0.6 s for the native import, 0.5 s to index the IR, 0.3 s for the kernel, 0.2 s to list the builtin initializers. Loading files, in several of these parts, was 0.9 s.

## Where compiled tactics spend their steps, and a faster code format

Measured on `/tmp/loeb-elab/Live2.lean`: one structure, one inductive type, two `omega` (one of them fails) and one `grind`, importing `Init`. An instrumented copy of the VM counted every executed IR step per function. Calls and returns are not steps here. One run.

| Phase | IR steps | Share | Calls | Calls to an extern | Of all calls: small externs on numbers, names and arrays | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initializers | 19.2 million | 21% | 6.4 million | 64% | 45% | 0.4 million |
| Import of the header | 66.6 million | 73% | 18.8 million | 72% | 67% | 12.5 million |
| The three tactics | 6.0 million | 6% | 1.6 million | 58% | 51% | 0.2 million |

The kinds of steps are alike in the three phases. In the tactics: call 26%, case 15%, projection 11%, reference counts 15%, numerals 6%, join points and jumps 11%, return 6%, constructors 3%.

The 30 functions with the most steps of their own in the tactics:

| | Share | Steps | Function |
| ---: | ---: | ---: | --- |
| 1 | 5.6% | 333,129 | `_private.Lean.Data.Name.0.Lean.Name.quickCmpImpl` |
| 2 | 3.6% | 215,346 | `Std.DHashMap.Internal.Raw₀.Const.get?._at_.Lean.SMap.find?'._at_.Lean.Kernel.Environment.find?.sp...` |
| 3 | 2.7% | 158,256 | `Lean.Name.str._override` |
| 4 | 2.1% | 127,088 | `Std.DHashMap.Internal.AssocList.get?._at_.Std.DHashMap.Internal.Raw₀.Const.get?._at_.Lean.SMap.fi...` |
| 5 | 1.6% | 97,582 | `_private.Init.Data.ToString.Name.0.Lean.Name.needsNoEscapeAsciiRest` |
| 6 | 1.5% | 91,614 | `Std.DTreeMap.Internal.Impl.Const.get?._at_.Lean.NameMap.find?.spec_0._redArg` |
| 7 | 1.3% | 75,716 | `Lean.Expr.isAppOfArity` |
| 8 | 1.3% | 74,799 | `Lean.Meta.whnfEasyCases._at_._private.Lean.Meta.WHNF.0.Lean.Meta.whnfCore.go.spec_3` |
| 9 | 1.1% | 65,900 | `Lean.Meta.inferTypeImp` |
| 10 | 1.0% | 59,454 | `Std.DTreeMap.Internal.Impl.insert._at_.Lean.NameMap.insert.spec_0._redArg` |
| 11 | 0.9% | 53,053 | `Lean.Expr.forallE._override` |
| 12 | 0.9% | 50,828 | `_private.Lean.Meta.Basic.0.Lean.Meta.Config.toKey` |
| 13 | 0.8% | 45,391 | `_private.Lean.Meta.InferType.0.Lean.Meta.inferTypeImp.infer` |
| 14 | 0.8% | 45,228 | `Lean.Name.quickLt` |
| 15 | 0.8% | 44,749 | `_private.Lean.Environment.0.Lean.EnvExtension.getStateUnsafe._redArg` |
| 16 | 0.7% | 41,220 | `Lean.Expr.getAppFn` |
| 17 | 0.7% | 40,466 | `Lean.Environment.find?` |
| 18 | 0.7% | 40,278 | `Lean.SMap.find?'._at_.Lean.Kernel.Environment.find?.spec_0._redArg` |
| 19 | 0.7% | 40,278 | `Lean.Kernel.Environment.find?` |
| 20 | 0.6% | 36,534 | `Lean.Meta.isExprDefEqAuxImpl` |
| 21 | 0.6% | 34,596 | `Lean.Meta.whnfImp` |
| 22 | 0.6% | 33,944 | `Array.binSearchAux._at_.Lean.getReducibilityStatusCore.spec_1._redArg` |
| 23 | 0.6% | 33,894 | `Lean.Environment.findAsync?` |
| 24 | 0.5% | 31,885 | `Lean.Expr.Data.hasExprMVar` |
| 25 | 0.5% | 31,554 | `Lean.Expr.app._override` |
| 26 | 0.5% | 30,920 | `Lean.Meta.inferTypeImp._lam_0` |
| 27 | 0.5% | 30,732 | `_private.Lean.Environment.0.Lean.Environment.findAsyncCore?` |
| 28 | 0.5% | 30,684 | `Lean.mkFreshId._at_.Lean.mkFreshMVarId._at_.Lean.Meta.mkFreshExprMVarAt.spec_0.spec_0._redArg` |
| 29 | 0.5% | 30,670 | `Lean.Core.instantiateTypeLevelParams._redArg` |
| 30 | 0.5% | 30,226 | `_private.Init.Data.Array.Basic.0.Array.forIn'Unsafe.loop._at_.Lean.Compiler.LCNF.checkpoint.spec_4` |

They cover only 35% of the tactics' steps, and 9,782 functions ran. In the import, 30 functions cover 68%, and in the initializers 89%. So native versions of single functions can help the import, but not the tactics: these need a cheaper step and a cheaper call.

### What a step and a call cost today

* A call to an extern builds a `Vec` of arguments and an `Invoke` action, looks up the declaration in a map, returns to the host loop, filters the arguments by type into a second `Vec`, dispatches on the group and the operation, and puts the result back through a `Return` action. For `Nat.decEq` on two small numbers all of this surrounds one comparison.
* A call to a Lean function makes a frame with two vectors and a map for the join points.
* A numeral is parsed from decimal text at every execution.
* A branch, a jump and a call still find their target through the map from `(image, pointer)` to the step.

### Proposed format

Translate a function once, at its first call, into one array of fixed-size instructions:

1. **Registers** are numbered densely from 0 for each function, and all frames share one stack of values. A call moves the arguments to the new frame; nothing is allocated.
2. **Targets are resolved**: next, branch and join points are indices into the array, and a call has the index of its function. Numerals are values, and strings are persistent objects.
3. **Small externs are instructions.** The operations on small `Nat`, on fixed-width integers, `Array.size`, reading an array, `Name.beq`, `ptrAddr` and `Expr.data` run in the loop. An argument outside of the fast case, a big number for example, uses the present extern, so there is one definition of the result.
4. **Everything else stays**: `heap`, `Value`, the host externs, initialization and the order of evaluation. The present interpreter remains as the reference: both must give the same result and the same number of allocations, because Lean's heartbeats count allocations.

Order of work: 3 on the present loop first, because about half of all calls are such operations and the change is local; then 2 and 1 together. The gain of each part is not measured yet.

### Memory

`Live2.lean` needed 6.3 GB with the counters and `Relation.lean` 7.5 GB without them. The import alone makes 12.5 million allocations for `Init`. A slot holds a tag, the count and an enum with up to two vectors, and each vector has a buffer of its own. A constructor with its fields in one shared array of words would avoid both. This changes every function that reads an object, so it comes after the code format.

## The replay loop of a command

`command_replay_attempts` in `elab/command_compiled.blood` serves the compiled tactics of a command. There was no other plan for it than this list of what it has to keep:

* An attempt elaborates the whole command until it needs an answer that the transcript does not have. The request stops the attempt; after the answer the command starts again from the baseline and reads the earlier answers in order. So a command with n calls is elaborated n+1 times. The key of a request (`dispatch_request`) makes sure that the second pass asks the same question.
* The names of the auxiliary theorems come from one index for each declaration (`compiled_aux_index`), and Lean does not restore it when a tactic backtracks. Continuing in place has to keep this index over a rollback of the state, as `compiled_drop_aux` does.
* `compiled_check_aux` puts the theorems of an answer into the state only for the check and forgets them; `compiled_publish_aux` adds them for good. The first needs a kernel that can drop what it admitted. That is the only reason for `trial_kernel`.
* `file_runtime_prepare` gets the baseline, because the journal refers to the syntax and the constants of accepted commands only. The mirror never sees the state of the running command: it goes in as the `DispatchScope` of the request.
* After the command the driver calls exactly one of `file_runtime_accept`, `file_runtime_discard` and `file_runtime_unavailable`. `undo_begin` in `file_runtime_prepare` starts the log that `discard` reads.
* `runtime/live/Retry.lean` has commands that make constants before their first request, and `runtime/live/Failed.lean` has commands that fail after one.
