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
