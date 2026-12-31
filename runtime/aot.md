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
* `LOEB_AOT=0` turns the translation off in a binary that has it, to compare the two. Another number
  is the limit for the depth.

`Vm.call` has no access to the host, and translated code can need it. So it runs Lean's IR.
* **Cycles.** Lean's functions call each other in cycles, and Blood's checker solves the borrows of
  a cycle together, which takes minutes for thousands of functions. So the generator finds the calls
  that close a cycle and sends them through the service `AotCode`, whose signatures are fixed. This
  costs nothing at run time.
* **Depth.** Translated calls use the stack, and the interpreter keeps its frames in the heap. After 512
  translated calls inside each other the interpreter takes over. Every cycle of calls goes through
  `AotCode`, `aot_apply` or the interpreter, so only these three look at the limit.

## Build it

`sh runtime/aot_build.sh [ENTRY] [OUTPUT]` generates the code from the `.ir` files of Lean into a copy
of the tree in `.build/aot` and builds there. The generated code is not in the repository. `blood
build` without the script gives Löb with the interpreter only.

`loeb.aot_check.main` runs calls whose results Lean has written, translated and interpreted, and
compares the results with Lean and the heartbeats with each other.

## Measured (M1 Pro, Blood 0.0.28, a machine with other work)

* In four files with `omega` and `grind`, one of them with an import of Mathlib, 51,211 functions ran.
  15 of them make 50% of the steps, 163 make 90% and 984 make 99%.
* The list has 886 of the 984. The build takes 15 to 43 s and 1.9 GB, and gives 2.1 MB of generated
  code.
* The same binary, translated and with `LOEB_AOT=0`, has the same output in each of these files:

| File | CPU translated | CPU interpreted | Instructions translated | Instructions interpreted |
| --- | --- | --- | --- | --- |
| one `omega` | 2.38 s | 3.66 s | 20.8 G | 38.8 G |
| two `omega` | 2.78 s | 4.20 s | 25.6 G | 44.3 G |
| one `grind` | 1.89 s | 3.29 s | 17.6 G | 35.6 G |
| two `omega`, one `grind` | 3.17 s | 4.92 s | 29.3 G | 50.1 G |
| `omega` and `grind` with `Mathlib.Order.Basic` | 4.83 s | 7.40 s | 41.6 G | 75.7 G |

* What is left in the first file: 39% is reading and indexing `.olean` files, 20% the kernel, and about
  25% Lean's code with the functions it calls. So more translation alone cannot make it much shorter.

## Open

* `simp_all` and `aesop` are not measured: their files stop at an extern that the VM does not have.
* 85 functions of the 984 are not in the list, most because their code is too large: above 12 KB of
  text for a function the build takes longer than a minute. 13 are not in Lean but in Mathlib.
* A translated call uses less fuel than an interpreted one, and the 65,536 frames of the interpreter
  start again after the limit. So a call that is close to one of these two limits can succeed
  translated and fail interpreted.
* Constants, struct and union types are not translated.
* The comparison with C is by its design and not by a prototype.
