# Checking a file on all cores

`loeb import FILE.ndjson` and the replay of `loeb audit` check the declarations of a file on
several threads. `-j N` sets the number of threads, and `-j 1` takes the sequential path, which
is the code that runs without this file. Both give the same verdict, the same first error and
the same name.

## How it works

1. **Load, one thread, in the order of the file.** The loader builds all terms in one kernel, the
   *base*. A definition, theorem or opaque constant is installed **without its check**, and a
   `Job` keeps its id and the `Mark` of the kernel at the point where the sequential run starts
   the check. These are checked at once, in order, by the same code as before: inductive blocks,
   quotients, axioms, the names that the kernel knows, and a declaration whose name is taken or
   whose terms are not closed.
2. **Check, many threads.** The base does not change any more. Each worker has a kernel of its
   own that *views* the base: every table (`Rows`, `Index`) has the rows of the base below a
   split, and its own rows from there on. For a job the splits are the job's `Mark`. So the worker
   sees exactly the kernel that the sequential run has at that point, term ids included. It has
   its own caches, its own new terms and its own fuel, and it runs `check_declaration`.
3. **Collect, one thread, in order.** The jobs are scanned in the order of the file. The first
   one that failed is the error of the file. A job without an answer is checked here.

A failure while loading ends the loading. It counts only when every job before it passed.

Only one file has its declarations on several threads. `loeb import FILE...` with many files gives
each thread one file after the other, each with a kernel of its own and the sequential path.

A `.proof` bundle leaves nothing behind when it fails, so a bundle with any failure is checked
again on the sequential path, which finds the first error.

## Limits

One declaration may use a budget of 6,000,000, about 1 GB. N workers with that budget could use N
times the memory. So the workers of a round share one pool, which has three quarters of a budget (`Pool`). Steps
and new terms both come from it: a step can fill the caches without a new term.

| Round | Workers | |
| --- | --- | --- |
| 1 | N, at most 64 | |
| 2 | N/4 | the declarations without an answer after round 1 |
| ... | until one worker is left | |
| last | 1 | the full budget and no pool, for those without an answer after all rounds |

- A quarter of a budget is for the workers, in equal parts (`Kernel.allowance`). Half a budget is
  spare. A check that needs more than its part starts again with spare fuel, each time with at least
  four times as much if there is that much, up to all of it (`next_step`).
- If that fuel is not free, the check waits until the worker has done its other jobs, and then for the
  fuel. Threads cannot wait for each other for ever: a thread holds no spare fuel while it waits, and
  it never asks for more than there is.
- A check that needs more than all of the spare fuel waits for the next round.
- **Each check counts its own fuel as the sequential run does.** `Kernel.remaining` starts at the
  whole budget of the declaration. When it is used up, the answer is `OutOfFuel`, as with `-j 1`.
- **A check that reaches the end of its allowance gives no answer** (`Kernel.starved`), not even an
  error. How much the pool has depends on the other threads, so it must never decide.
- Spare fuel goes back after the kernel that used it is gone, with its memory (`check_once`).
- The pool has less than a budget, because the allocator can keep memory of a round while the last one
  uses a whole budget.

Large numbers have a limit of their own, because a step pays for 1 KB of a number. The new numbers of
all workers together have at most 256 MB (`SHARED_LIMBS`), and a check that needs more has no answer
either. The size is estimated before a number is made.

Many files take the same rounds, with a file in the place of a declaration. Each thread loads a file
with one part of the pool and checks it with another one.

## Why a race cannot change a verdict

- Workers share the base and nothing else that a check reads. The base is a read borrow, so the
  compiler refuses a write to it while a worker runs. Rows of the base cannot be written through
  a worker's kernel either: `Rows.slot` traps.
- What a worker reads of the base after the mark of its job does not count: a row above the split is
  its own, an id that an index or a map of the base gives counts only below the split, and a row
  of the base does not change after the mark of any later job.
- A job has one input (the base below its mark) and no output but pass or an error. It does not
  read whether another job passed.
- Three atomics choose who does which job, say which jobs are not worth doing because an earlier one
  failed, and count what is left of the pool. If they gave wrong numbers, some jobs would have no answer,
  and the scan would check them, or the memory would grow. **Only a job with the answer "pass" from `check_declaration` is taken as checked.**

## Why it is sound to use an unchecked declaration

Say the file is accepted. Then every job passed. By induction over the file, job `i` ran against
the declarations before it, which are the ones that the sequential run would have, and all of
them were accepted; so its check is the check of the sequential run. If some declaration is wrong,
take the first one. Everything before it is right, so its check gives the error of the sequential
run, and what later checks say after that does not count.

Until the scan, checks can run on ill-typed declarations. They can give any answer, but they must
end. Reduction pays with fuel and the depth is limited, for all terms. The code expects terms that
are closed, and that is tested before a check is put off. The digest of a known name does not
depend on checks, and the walk for it is limited.

Code that changes a row of an older declaration (such as taking the value of a definition away)
must call `check_jobs` first.

## Checks beside the loader

`kernel/pipeline.blood` lets the caller go on while the checks run. The kernel of the caller changes
all the time, so workers cannot view it. The caller sends its new rows with the waiting jobs
through a channel (`take_delta`), and the thread of `check_deltas` adds them to a kernel of its own,
the *replica* (`add_delta`), which is the base for steps 2 and 3 above. No row is read by two
threads while one of them writes.

- The replica has the same rows with the same ids, because rows are sent in order and only once. The
  caller cannot go back to before the last rows it sent, and cannot send in the middle of an
  inductive block: both stop the program (`keeps_sent`, `take_delta`).
- The jobs are checked in the order in which they were sent, and after the first failure no more.
  So that failure is the first one of the file.
- The base is in memory twice, and rows that wait in the channel a third time.
- The caller can check an inductive block with a full budget while the workers have one budget
  together. So here the bound is two budgets, and not one.

`loeb import` does not use this: on the server it was not faster than a check after the load, and it
costs the second copy and the second budget. It is for an elaborator, whose own work takes longer
than the load of a file. Nothing counts as checked until `check_deltas` has returned `.None` after the
channel closed. No command uses it yet, only the tests.

## The trusted code

As before: `kernel/` and the loader. New in it: `kernel/rows.blood` and the first lines of
`index_find` (the views), the branch in `admit` that puts a check off, `kernel/parallel.blood`
(jobs, rounds and the scan), `kernel/pipeline.blood`, `load_export_on`, `import_proof_on` and `import_files`, and the threads,
atomics and borrow checker of Blood. The reader of files is not changed.

`make parallel` compares `-j N` with `-j 1` byte for byte on mutated and on hostile files.
