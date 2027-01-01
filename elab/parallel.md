# Proofs of one file in worker processes

Not the default, and no option of `loeb` or `loeb-elab` starts it. The program is
`blood build loeb.elab.parallel_proofs_cli.main --release -o .build/proofs`, then
`.build/proofs JOBS MATHLIB FILE.lean`. It prints the rows of `loeb-elab`.

For a theorem whose proof names a compiled tactic the main process elaborates the statement and goes on.
A worker, a copy of the process made with `fork`, elaborates the whole command and sends back the constants
that it made. All other commands stay in the main process: a `fork` takes longer than most of them. So does
the first compiled tactic, because every worker would repeat what the machine does only once. With one job
there is no worker, and the program is `loeb-elab`.

## The invariant

1. The real kernel `b` of the main process checks every constant before the row of its command is
   printed: type, proof, and everything that the proof uses. Rows come in source order.
2. `b` never takes a theorem with an open proof. Only a kernel with `assumes_open` does, and that is a
   property of the kernel, not of the state. `b` is made without it.
3. Nothing that a worker says is believed. Its theorem must have the statement of the main process. Its
   proof may use what comes before the command in the source, not itself and nothing later.
4. When the two disagree, `b` refuses a proof, or a worker crashes, the run is abandoned and the file is
   elaborated again without workers. Rows that are printed already were checked by `b`.
5. When a proof fails in a worker, no later row can depend on it: the other workers are stopped, and the
   failed worker, which has the state before its command, continues the file from there without open proofs.

`run.settled` is the second kernel. It has the theorems with open proofs as axioms, and serves three
things only: commands that run ahead of their turn (`b` checks them again at their turn), the check of
what goes to the mirror, and the dependencies in a worker. A worker does not check the result of each
tactic, because `b` checks the finished proof.

## The mirror

The mirror for compiled tactics has such a theorem with `sorryAx` as its proof, as Lean itself does for a
theorem whose proof is not there. It keeps that after the proof is finished, so that what a tactic sees does
not depend on the time. The mirror checks nothing itself. It is `assumed` as soon as it got anything from
the second kernel, and `projects_save` refuses such a mirror, so no module file can come from it.

A tactic that looks into the proof of an earlier theorem sees `sorryAx`. If it fails for that reason, the
worker takes over and runs the command without open proofs. If it succeeds with another term, the output
differs from the sequential run. That is not unsound, and only the comparison of both outputs finds it.

## Tests

In `parallel_tests.blood`:

| Rule | Test |
| --- | --- |
| `b` checks the proof; same statement; not itself, not a later theorem, no theorem that is still open; a crashed worker | "the main process believes no worker" |
| `b` takes no open proof | "a theorem with an open proof has the statement of the finished one" |
| A failed proof fails what uses it | "a worker whose proof fails takes over, and the rows are those of the sequential run" |
| The mirror is marked and cannot be saved | "a mirror with open proofs is marked and cannot be saved" |
