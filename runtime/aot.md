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
| A change of the object model | Changes `aot.blood`, `aot_inline.blood` and how registers are written | Changes the generated code and its runtime | Changes the interpreter |

The objects decide it. Constructors and arrays are words now, as in C, but closures, strings, large numbers,
tasks and references are still a `Slot`, a Blood enum with vectors, which C cannot read. The code from Blood is
as direct as the code from C would be.

## How it works

* **The list.** `aot_functions.txt` has the functions to translate, one per line. It comes from
  counting the steps of each function in `Mathlib/Data/List/Basic.lean` and in 20 files with goals for
  tactics; the functions that save the most steps for each byte of generated code are first. 314 more come
  from counting the steps that `grind` still took in the interpreter. The
  generator names the functions that it does not find or cannot translate. `aot_mathlib.txt` is the
  same for the tactics of Mathlib, Batteries, Aesop and Qq.
* **The code.** Each function becomes one Blood function. Every register is a `u64`: a scalar
  is its bits, an object is its word, see below. Join points and calls to itself become the blocks of a
  `match pc` in a loop. Every other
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
* **Memory.** A new constructor takes a free block of its size from the pool, and only when there is none
  the pool grows, so it needs no call of the allocator. `Vm.spare` keeps the buffers of closures, of frames and
  of arguments by their size. The arguments of externs and closures are slices of the caller's stack.
* **From native code to the interpreter.** `aot_call` and `aot_apply` call what has no translation:
  constants, functions of Mathlib and of the file, and what the list does not have.
* **From Löb's externs to Lean's functions.** `LeanCall` (`aot_call.blood`) has two layers: with the
  host the call uses the translation, and in `Vm.call`, which has no host, it is interpreted.

## The objects

`pool.blood` has the layout, for the interpreter and for translated code. An object is one word, as
`lean_object*` is in Lean: an odd word is a small number or a constructor without fields, an even one is twice
the id of an object. The range of the id says where the object is:

| Object | Where | Size |
| --- | --- | --- |
| Constructor with up to 15 fields and 120 bytes of scalars, 16 words in all | `vm.pool`, one vector of words | a word with the count, the sizes and the tag, one word for each field, then the scalars |
| Array | `vm.arrays` | 32 bytes, and one word for each item |
| Larger constructor, closure, string, scalar array, large number, task, reference | `vm.heap`, a `Slot` | 80 bytes and the buffers of the object |
| Object of an imported module | its mapped file | as Lean wrote it |

The blocks of the pool have eight sizes, from 2 to 16 words. A free block keeps its size, because the saved
heap walks the pool from block to block, and is in the list of its size. The interpreter has `Value` in its
registers; `aot_obj` and `aot_val` are the way from one form to the other, and it happens where translated
code calls the interpreter or an extern that takes values.

Each access checks that the id is in its vector and that the index is inside of the object. An id outside is a
`Panic`. The interpreter also checks that a block is in use; translated
code does not.

## What must be equal

* The objects and their reference counts: the instructions are the same and in the same order.
* Heartbeats, which count allocations: `Vm.alloc`, the constructors of the pool and the arrays all go
  through `next_heartbeat`.
* Delayed states (`projects_delayed.blood`): an instruction that reads an object computes a delayed
  one first, as the interpreter does.
* Failures: `RtError` has the same meaning in both. `maxRecDepth` is Lean's own counter.
* `LOEB_AOT=0` turns the translation off in a binary that has it, to compare the two. Another number
  is an additional limit for the calls inside each other.

`Vm.call` has no access to the host, and translated code can need it. So it runs Lean's IR.
* **Cycles.** Lean's functions call each other in cycles, and Blood's checker solves the borrows of
  a cycle together, which takes minutes for thousands of functions. So the generator finds the calls
  that close a cycle and sends them through the service `AotCode`, whose signatures are fixed. This
  costs nothing at run time.
* **Depth.** Translated calls use the stack, and the interpreter keeps its frames in the heap. When the
  stack is used up to a fixed rest, the interpreter takes over (`aot_deep`). Every cycle of calls goes
  through `AotCode`, `aot_apply` or `run_io`, so only these three ask for the stack pointer. The main
  thread first gets up to 64 MB (`loeb_native_stack`), and 8 MB of it stay for the kernel and the externs.
  A number of calls is a bad limit: `grind` is in continuation style and has more than 5,000 small calls
  inside each other. With a limit of 384 calls, `Relation.isTrans_join` ran mostly in the interpreter.
* **Calls from Löb's own externs.** `Expr.find?` and `Expr.replace` call a function of Lean for each
  subterm; with the host they use `aot_apply`. The constructors of `Expr` with their computed field are
  written in Blood (`expr_smart`), in both builds.

## What ends a call that is too long or too deep

Lean's own limits, `maxHeartbeats` and `maxRecDepth`, are the same in both builds: allocations are
counted in `next_heartbeat`, and the depth is a number in Lean's own objects. The VM has two more limits, for
code that Lean's limits do not stop. Both end a call with `Timeout`, and these are not the same:

| Limit | Interpreter | Translated code |
| --- | --- | --- |
| Fuel, 1,000,000,000 for each request | one for each IR instruction | one for each call, and for each round of a function that calls itself |
| Depth | 65,536 frames in one evaluation | none of its own; when 56 of 64 MB of stack are used the interpreter takes over, and its 65,536 frames start at 0 |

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

## Measured (M1 Pro, Blood 0.0.28)

Millions of instructions for one more theorem of the same kind, from files with different numbers
of copies of the goals in `aot_goals.py`, so the start of the program and the imports are not in it. *Interpreted*
is commit 0fee5de with `LOEB_AOT=0`, *translated* is 8cad85e0, and *flat pool* is 1b3212e9, which has the objects as
described above. Two runs differ by up to 3% for the large goals
and by up to 20% for those below 300.

| Goal | Lean | Interpreted | Translated | Flat pool |
| --- | ---: | ---: | ---: | ---: |
| `omega1` | 87 | 1,519 | 446 | 407 |
| `linarith1` | 140 | 3,235 | 732 | 679 |
| `grind1` | 1,928 | 114,993 | 21,188 | 18,825 |
| `grind2` | 799 | 68,132 | 8,571 | 6,740 |
| `aesop1` | 47 | 554 | 251 | 242 |
| `aesop2` | 88 | 1,533 | 517 | 485 |
| `ring1` | 223 | 2,521 | 822 | 738 |
| `ring2` | 247 | 1,904 | 824 | 756 |
| `ring3` | 231 | 1,846 | 741 | 712 |
| `normnum1` | 26 | 367 | 194 | 135 |
| `normnum2` | 61 | 1,462 | 390 | 371 |
| `normnum3` | 24 | 211 | 162 | 180 |
| `gcongr1` | 100 | 3,666 | 715 | 649 |
| `gcongr2` | 87 | 3,220 | 642 | 591 |
| `positivity1` | 84 | 2,144 | 552 | 491 |
| `positivity2` | 99 | 4,047 | 767 | 684 |
| `fieldsimp1` | 107 | 2,674 | 680 | 619 |
| `linarith2` | 176 | 5,528 | 1,114 | 963 |
| `nlinarith1` | 311 | 10,602 | 2,062 | 1,689 |
| `nlinarith2` | 949 | 25,899 | 5,227 | 4,647 |
| `nlinarith3` | 322 | 11,160 | 2,087 | 1,847 |

Whole files, in thousands of millions of instructions. The output is the same in every column.

| File of Mathlib | Interpreted, flat pool | Translated | Flat pool |
| --- | ---: | ---: | ---: |
| `Logic/Function/Basic.lean` | 150.9 | 55.9 | 53.4 |
| `Logic/Relation.lean` | 314.0 | 85.5 | 70.1 |
| `Data/List/Basic.lean` | 613.3 | 147.0 | 132.7 |

The 314 functions for `grind` came after these tables. On 0af164b4, without and with them: `grind1` 18,380 and
17,623, `grind2` 6,525 and 5,252, the three files 47.3 and 46.5, 69.4 and 65.9, 131.3 and 126.8. The other goals that
were measured stay within the noise.

The first request in a file also pays for the start of Lean's session and for the earlier commands of the file, which
the session gets then. In `Algebra/Lie/BaseChange.lean` this was 92 of the 107 thousand millions of the first
`grind`.

The build without any cache takes 305 s of processor time and 5.94 GB of memory on 0af164b4 with the functions
for `grind`. The limit is 6 GB, so the list cannot grow before something else in the program gets smaller. Before
these functions it was 263 s, 65 s on a machine with nothing else to do, and 5.4 GB. The peak is after the type check, when the compiler has the whole
program in memory and makes the LLVM code: half as large files need 5.2 GB, and four workers in place
of ten need 5.1 GB and half more time. With the tactics of Mathlib the build takes 48% more processor time and
1.4 GB more, for 6% fewer instructions, so they are not in the default build.

### What the cost is made of

Samples of the files with many copies, without the start, before the changes to the memory below.
*Tactic* is Lean's code and the externs that it calls; *copies* are the copies of the `State` and the
kernel in `command_replay_attempts`; *trial* is the check of the answer in the copied kernel.

| Goal | Tactic | Kernel in `addDecl` | Trial | Copies | Native elaboration | Mirror | Accept |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `omega1` | 40% | 11% | 9% | 20% | 2% | 7% | 7% |
| `linarith1` | 63% | 0% | 3% | 18% | 3% | 4% | 4% |
| `grind1` | 56% | 28% | 5% | 2% | 0% | 2% | 6% |
| `grind2` | 91% | 1% | 0% | 6% | 0% | 2% | 1% |
| `aesop2` | 64% | 0% | 1% | 26% | 4% | 3% | 1% |
| `ring1` | 42% | 0% | 3% | 20% | 17% | 5% | 3% |
| `normnum1` | 17% | 0% | 2% | 61% | 6% | 11% | 1% |
| `gcongr1` | 63% | 0% | 14% | 14% | 2% | 3% | 4% |
| `nlinarith2` | 84% | 0% | 8% | 1% | 2% | 1% | 2% |

These samples are from before the pool. Inside of the tactic no single function is large any more. The pool took
the price of each operation on an object down: before it a field had 16 bytes and every object was a slot of 80 bytes
with one or two vectors. The table above has the effect, 4% to 21% for the goals above 300 million instructions.

## Open

* The functions with a loop of their own are not split; the largest has 55 KB of text.
* Constants, struct and union types are not translated.
* The comparison with C is by its design and not by a prototype.
