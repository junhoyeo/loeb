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
  counting the steps of each function in `Mathlib/Data/List/Basic.lean` and in 20 files with goals for
  tactics; the functions that save the most steps for each byte of generated code are first. The
  generator names the functions that it does not find or cannot translate. `aot_mathlib.txt` is the
  same for the tactics of Mathlib, Batteries, Aesop and Qq.
* **The code.** Each function becomes one Blood function. A scalar register is a `u64`, any other a
  `Value`. Join points and calls to itself become the blocks of a `match pc` in a loop. Every other
  instruction is a call of a function in `aot.blood` or, for the externs on small numbers, names and
  arrays, `aot_inline.blood`. These have the common case in line and leave every other case to the
  function that the interpreter uses, so there is one definition of each result.
* **Large functions** become several functions of Blood (`aot_split.blood`), because the time to
  compile one grows faster than its length. The IR is a tree of steps, so a piece is everything after
  some step and gets the variables that it uses. What can jump back to the start stays in one piece.
* **The table.** `aot_table.blood` has the names, the shapes and the way from a position to a
  function. In the repository it is empty, and Löb without generated code is the interpreter.
* **From the interpreter to native code.** `ir_decl` gives a translated function an extern id when its
  declaration has the shape and its module the IR that the translation is from (`aot_module.blood`).
  For Lean's own modules the commit in the header of the file decides, for all others the content of
  the file. The same must hold for every module that the translated code calls into. This is asked
  once for a module, when its first function is needed, so it needs no import. Lean's IR stays callable under a second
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
* **Depth.** Translated calls use the stack, and the interpreter keeps its frames in the heap. After a
  number of translated calls inside each other the interpreter takes over. Every cycle of calls goes
  through `AotCode`, `aot_apply` or the interpreter, so only these three look at the limit. The number
  comes from the stack of the thread (`aot_depth_limit`): 384 for 8 MB, and one more for each 16 KB
  above that. The largest function needs 15 KB with all its pieces, and most need less than 1 KB.
  `loeb_native_stack` gives the main thread up to 64 MB, so the limit is 3,967. `grind` needs more than
  700: with 384, `Relation.isTrans_join` ran for the most part in the interpreter.
* **Calls from Löb's own externs.** `Expr.find?` and `Expr.replace` call a function of Lean for each
  subterm; with the host they use `aot_apply`. The constructors of `Expr` with their computed field are
  written in Blood (`expr_smart`), in both builds.

## What ends a call that is too long or too deep

Lean's own limits, `maxHeartbeats` and `maxRecDepth`, are the same in both builds: allocations are
counted in `Vm.alloc`, and the depth is a number in Lean's own objects. The VM has two more limits, for
code that Lean's limits do not stop. Both end a call with `Timeout`, and these are not the same:

| Limit | Interpreter | Translated code |
| --- | --- | --- |
| Fuel, 1,000,000,000 for each request | one for each IR instruction | one for each call, and for each round of a function that calls itself |
| Depth | 65,536 frames in one evaluation | none of its own; after the limit below the interpreter takes over, and its 65,536 frames start at 0 |

So translated code reaches both limits later, never earlier: a call can end with `Timeout` interpreted
and succeed translated, but not the other way round. A `Timeout` is a refusal, and what succeeds is
still checked by the kernel, so the difference cannot make Löb accept a wrong proof. It is a
difference in what is supported. Therefore the build that is tested must be the build that is shipped.

## Build it

    sh runtime/aot_build.sh [ENTRY] [OUTPUT]       # loeb.elab.main and .build/loeb-elab when left out
    AOT_MATHLIB=1 sh runtime/aot_build.sh ...      # with the tactics of Mathlib, from LEAN_PATH

The script generates the code from the `.ir` files of Lean into a copy of the tree in `.build/aot` and
builds there. The generated code is not in the repository. This is the build for a release and for
every measurement of speed. `blood build` gives Löb with the interpreter only: the results are the
same, so use it for development and wherever the time of the build counts more than the time of the
runs. A second build after a change outside of the generated code reuses the compiled code.

`loeb.aot_check.main` runs calls whose results Lean has written: translated, interpreted, and with a
limit of two translated calls. It compares the results with Lean and the heartbeats with each other.

## Measured (M1 Pro, Blood 0.0.28, base 86ec84a)

The machine had other work, so compare the instructions. The output is the same in each pair.

| File | Instructions translated | Interpreted | Lean | CPU translated | Interpreted | Lean |
| --- | --- | --- | --- | --- | --- | --- |
| `Mathlib/Logic/Function/Basic.lean` | 94.6 G | 233.3 G | 12.2 G | 11.8 s | 27.3 s | 2.9 s |
| `Mathlib/Logic/Relation.lean` | 247.6 G | 550.3 G | 12.2 G | 33.9 s | 61.3 s | 2.8 s |
| `Mathlib/Data/List/Basic.lean` | 333.5 G | 935.2 G | 26.5 G | 46.1 s | 87.3 s | 5.5 s |

The interpreted runs are from the commit before the merge of the base. The list has 1,576 functions
and covers 97% of the steps. They become 4.8 MB of Blood in 22 files. The build takes 62 s and
3.0 GB, and the program has 12 MB instead of 5 MB.

### What native tactics of Mathlib can win

Lean interprets the tactics of Mathlib, and has its own library as machine code. The time in Lean's
interpreter itself is the most that native tactics can save. Samples of Lean on files with 25 to 150
theorems, without waiting threads: `nlinarith` 25% and 16%, `aesop` 21%, `linarith` 17%, `gcongr` 13%,
`positivity` 9%, `ring` 9%, `norm_num` 9%. In Löb only 0 to 3.3% of the steps of a tactic are in
functions from outside of Lean's library. So native tactics alone make at most 1.1 to 1.34 times
Lean's speed, and only when everything else is as fast as in Lean.

### One more theorem for each tactic

`runtime/aot_goals.py` proves each goal in a file with few and with many copies. The difference is the
cost of one theorem, without the start. Instructions; Lean and Löb prove all 20 goals. `simp1` is not
in the table: Löb proves it without compiled code, and the cost is below what can be measured.

| Goal | Lean | Löb, translated | Ratio |
| --- | --- | --- | --- |
| `aesop1` | 47 M | 446 M | 10 |
| `aesop2` | 88 M | 823 M | 9 |
| `fieldsimp1` | 107 M | 5473 M | 51 |
| `gcongr1` | 100 M | 4989 M | 50 |
| `gcongr2` | 87 M | 2036 M | 23 |
| `linarith1` | 140 M | 6285 M | 45 |
| `linarith2` | 176 M | 7441 M | 42 |
| `nlinarith1` | 311 M | 9271 M | 30 |
| `nlinarith2` | 949 M | 14570 M | 15 |
| `nlinarith3` | 322 M | 9082 M | 28 |
| `normnum1` | 26 M | 1186 M | 45 |
| `normnum2` | 61 M | 5631 M | 92 |
| `normnum3` | 24 M | 4881 M | 203 |
| `omega1` | 87 M | 5284 M | 61 |
| `positivity1` | 84 M | 5513 M | 66 |
| `positivity2` | 99 M | 6476 M | 66 |
| `ring1` | 223 M | 2912 M | 13 |
| `ring2` | 247 M | 2876 M | 12 |
| `ring3` | 231 M | 5047 M | 22 |

Most of this is not the tactic. After the start, 76 to 88% of the samples of `omega1`, `positivity1` and
`linarith1` are in `kernel_add`: `add_value` (lean_add_decl.blood) makes a new kernel for each
declaration that Lean's code adds, and this kernel checks all imported dependencies again. In
`normnum2`, 64% is the same for a request: `command_replay_attempts` checks the answer in a copy of the
kernel and drops the copy.

Five goals were also measured with the functions of `aot_mathlib.txt` translated: `linarith2`,
`nlinarith1`, `nlinarith2` and `ring1` need 5 to 11% fewer instructions, and `aesop2` 40% fewer. That
build takes 93 s.

## Open

* The functions with a loop of their own are not split; the largest has 55 KB of text.
* Constants, struct and union types are not translated.
* The comparison with C is by its design and not by a prototype.
