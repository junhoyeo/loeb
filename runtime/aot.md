# Lean's own functions as native code

Lean runs the functions of its library as machine code and interprets only the code of Mathlib and
of the user. Löb has the same functions as IR and interprets them. This is the way to translate them
ahead of time: `aot_gen*.blood` turns IR into Blood source, and Löb is built with it.

## Why Blood source

| | IR to Blood | IR to C | A register code |
| --- | --- | --- | --- |
| Objects | The heap of the VM through its accessors | Needs a heap with a C layout, so a new object model and new externs | Those of the VM |
| Machine code | From LLVM; `needs` costs nothing, a failure comes back in a register, and `match pc` becomes plain branches | From clang | None |
| Static binary | As today | Needs a C compiler in the build; no other change | As today |
| A change of the object model | Changes `aot.blood` only | Changes the generated code and its runtime | Changes the interpreter |

The objects decide it. A `Slot` is a Blood enum with vectors, which C cannot read. The code from
Blood is as direct as the code from C would be.

## How it works

* **The list.** `aot_functions.txt` has the functions to translate, one per line. It comes from
  counting the steps of each function in live files. A name that Lean no longer has is ignored.
* **The code.** Each function becomes one Blood function. A scalar register is a `u64`, any other a
  `Value`. Join points and calls to itself become the blocks of a `match pc` in a loop. Every other
  instruction is a call of a function in `aot.blood` or, for the externs on small numbers, names and
  arrays, `aot_inline.blood`. These have the common case in line and leave every other case to the
  function that the interpreter uses, so there is one definition of each result.
* **The table.** `aot_table.blood` has the names, the shapes and the way from a position to a
  function. In the repository it is empty, and Löb without generated code is the interpreter.
* **From the interpreter to native code.** `ir_decl` gives a translated function an extern id when its
  declaration has the shape that the translation is from. Lean's IR stays callable under a second
  name.
* **From native code to the interpreter.** `aot_call` and `aot_apply` call what has no translation:
  constants, functions of Mathlib and of the file, and what the list does not have.

## What must be equal

* The objects and their reference counts: the instructions are the same and in the same order.
* Heartbeats, which count allocations: every allocation goes through `Vm.alloc`.
* Delayed states (`projects_delayed.blood`): an instruction that reads an object computes a delayed
  one first, as the interpreter does.
* Failures: `RtError` has the same meaning in both. `maxRecDepth` is Lean's own counter.
* `LOEB_AOT=0` turns the translation off in a binary that has it, to compare the two.

`Vm.call` has no access to the host, and translated code can need it. So it runs Lean's IR.
* **Cycles.** Lean's functions call each other in cycles, and Blood's checker solves the borrows of
  a cycle together, which takes minutes for thousands of functions. So the generator finds the calls
  that close a cycle and sends them through the service `AotCode`, whose signatures are fixed. This
  costs nothing at run time.

## Build it

`sh runtime/aot_build.sh [ENTRY] [OUTPUT]` generates the code from the `.ir` files of Lean into a copy
of the tree in `.build/aot` and builds there. The generated code is not in the repository. `blood
build` without the script gives Löb with the interpreter only.

`loeb.aot_check.main` runs calls whose results Lean has written, translated and interpreted, and
compares the results with Lean and the heartbeats with each other.

## Measured (M1 Pro, Blood 0.0.28)

* In four files with `omega` and `grind`, one of them with an import of Mathlib, 51,211 functions ran. 15 of them make 50% of
  the steps, 163 make 90% and 984 make 99%.
* The list has 899 of the 984. The build takes 43 s and 1.9 GB, and gives 2.1 MB of generated code.
* The same binary, translated and with `LOEB_AOT=0`, has the same output. Instructions: `omega`
  21.6 G and 39.1 G, `grind` 17.4 G and 36.2 G, a file with both 29.6 G and 50.6 G.

## Open

* The file with the import of Mathlib did not end within 45 s when translated. The cause is not known.
* `simp_all` and `aesop` are not measured: their files stop at an extern that the VM does not have.
* 85 functions of the 984 are not in the list, most because their code is too large: above 12 KB of
  text for a function the build takes longer than a minute.
* `AOT_DEPTH`, the limit for native calls inside each other, is a guess and has no test yet.
* Constants, struct and union types are not translated.
* The comparison with C is by its design and not by a prototype.
