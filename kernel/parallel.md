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

## Limits

One declaration may use a budget of 6,000,000, about 1 GB. N workers with that budget could use N
times the memory. So the work has three rounds, and in each the budgets of all workers together
are at most one full budget:

| Round | Workers | Budget of a declaration |
| --- | --- | --- |
| 1 | at most 32 | 1/32 |
| 2 | at most 8 | 1/8, for the declarations that ran out in round 1 |
| 3 | the scan, 1 | the full budget, for those that ran out in round 2 |

A check that ends with fuel left gives the same answer with any larger budget: the budget is only
read when it is used up (`within_fuel`, and `make hostile` sweeps all budgets). A worker's kernel
goes away at the end of its round, with its memory.

## Why a race cannot change a verdict

- Workers share the base and nothing else that a check reads. The base is a read borrow, so the
  compiler refuses a write to it while a worker runs. Rows of the base cannot be written through
  a worker's kernel either: `Rows.slot` traps.
- A job has one input (the base below its mark) and no output but pass or an error. It does not
  read whether another job passed.
- Two atomics choose who does which job, and which jobs are not worth doing because an earlier
  one failed. If both gave wrong numbers, some jobs would have no answer, and the scan would check
  them. **Only a job with the answer "pass" from `check_declaration` is taken as checked.**

## Why it is sound to use an unchecked declaration

Say the file is accepted. Then every job passed. By induction over the file, job `i` ran against
the declarations before it, which are the ones that the sequential run would have, and all of
them were accepted; so its check is the check of the sequential run. If some declaration is wrong,
take the first one. Everything before it is right, so its check gives the error of the sequential
run, and what later checks say after that does not count.

Until the scan, checks can run on ill-typed declarations. They can give any answer, but they must
end. Reduction pays with fuel and the depth is limited, for all terms. The code expects terms that
are closed and levels that are in scope, and that is tested before a check is put off.

## The trusted code

As before: `kernel/` and the loader. New in it: `kernel/rows.blood` (the views), the branch in
`admit` that puts a check off, `kernel/parallel.blood` (jobs, rounds and the scan), and the
threads, atomics and borrow checker of Blood. The reader of files is not changed.
