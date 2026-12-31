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

`projects_native.blood` replaces four compiled functions: the two loops of `finalizeImport` that fill `const2ModIdx` and the constant map, the shift of `Array.insertIdx`, and `Name.quickCmp`. A function is replaced only when its declaration has the expected types. Known constants, maps that grow and shared objects go to Lean's own code.

`loeb.env_check.main ROOTS MODULE` imports a module with and without them and compares the sessions: constants, module indices, extension states and the global references. `IO.stdGenRef` is left out, because Lean seeds it from random bytes. A comparison holds two sessions; the one for `Mathlib.Order.Basic` needs 16 GB.

| Module | Steps, Lean's code | Steps, native | Objects compared | Result |
| --- | ---: | ---: | ---: | --- |
| `Init` | 120,390,974 | 90,053,716 | 11,862,463 | equal |
| `Mathlib.Order.Basic` | 250,956,532 | 146,303,349 | 36,799,382 | equal |

The steps include the initializers.
