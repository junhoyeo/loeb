# Auditing a Lean theorem

```text
loeb audit FILE.ndjson --decl NAME [--against REF.ndjson [--against-decl NAME]] [--json]
```

The command only reads data. It does not start Lean, load `.olean` files, run
project code or contact a server. The input is the default NDJSON output of
`leanexport`, not a `.lean` source file or a Löb `.proof` bundle. You must name a
theorem. Other declarations in the file are not automatically proof obligations.

## See what changed

From the repository root, after `make build`, use a trusted Lean 4.35.0
installation to compile [Samples](audit/Samples.lean) and
[Previous](audit/Previous.lean) **separately**. They intentionally define the
same names. If you have multiple toolchains, use `elan run leanprover/lean4:v4.35.0`
before each `lean` and `leanexport` command.

```sh
mkdir -p .build/audit
lean -o .build/audit/Samples.olean reference/audit/Samples.lean
lean -o .build/audit/Previous.olean reference/audit/Previous.lean
LEAN_PATH=.build/audit leanexport Samples -- AuditDemo.keep AuditDemo.recorded > .build/audit/current.ndjson
LEAN_PATH=.build/audit leanexport Previous -- AuditDemo.keep AuditDemo.recorded > .build/audit/prior.ndjson
.build/loeb audit .build/audit/current.ndjson --decl AuditDemo.keep --against .build/audit/prior.ndjson
.build/loeb audit .build/audit/current.ndjson --decl AuditDemo.recorded --against .build/audit/prior.ndjson
```

The first audit exits with 0: the proof changed, but the statement still
matches and the new proof checks. The second exits with 1: both statements
read `count = count`, but the definition of `AuditDemo.count` changed from
one to zero. The proof still checks. Inspecting the text or the proof verdict
alone would miss this difference.

Use a challenge prepared by the reviewer, or an approved previous export. The
reference is not required to prove the theorem. Its proof is **not** used as a
premise. The comparison checks the declared type, then the types and bodies of
its dependencies, including opaque bodies and inductive blocks, but excludes
theorem proofs. A second pass compares those proofs as well. It reports the
first mismatch or a work limit separately. This is structural comparison, not
a test of logical equivalence or a substitute for Lean’s [validation workflow](https://lean-lang.org/doc/reference/4.37.1/ValidatingProofs/).

Wire IDs, binder names, declaration order among independent declarations,
universe parameter spelling, binder annotations and reducibility hints do not
need to match. Names of dependencies, argument positions, universe structure,
projection indices, constructor order and recursor rules do. Renaming a target
is possible with `--against-decl`; it does not rename the dependencies.

## Read the evidence

Use `--json` to include matching occurrences as well as differences. The human
report omits the individual matches. The `schema` field is currently `1`.

| Field | Meaning |
| --- | --- |
| `artifact`, `reference` | Selected theorem, exact byte SHA-256, reported Lean version and revision. The reference is null if absent. |
| `declarations`, `axioms` | Size of the reachable proof dependency set and sorted names of reachable axioms. The scan includes theorem proofs, opaque values and recursor rules. It ignores unrelated declarations. |
| `reduced_equation` | For a top-level `Eq` over `Nat` with two computable operands, their reduced values. Otherwise null. This is not a proof or an attempt to recover the source text. |
| `coverage` | Counts of `matched`, `different` and `unresolved` findings. No findings means no applicable expressions. |
| `findings` | `rule`, `path`, `instance`, `expected`, `actual`, `trace` and `status` for each inspected occurrence. Paths start at the type. Argument numbers start at zero and include implicit arguments. |
| `comparison` | `Match`, `Different`, `Unsupported` or `NotRequested`, with detail on the first change or the separate proof comparison. |
| `replay` | `Accepted`, `Rejected`, `Unsupported` or `Inconclusive`, with the reason. Only this field reports Blood kernel checking. |

Audit exit codes are [listed in the README](../README.md#audit-a-lean-export).
An input error produces an `error` object instead of a report in JSON mode.
Argument errors print usage. A hash identifies bytes, not their producer.
Establish the connection to a build separately. A supplied header is not
proof of the toolchain used.

## What the rules mean

The scanner walks the stored theorem type, not the proof. It looks at saturated
operations with explicit `Nat` type arguments. For an applicable operation it
follows the selected instance and visits the operands separately, not every
incidental operation inside that instance. It does not enumerate every
expression hidden behind an arbitrary definition.

- **Numerals.** For `@OfNat.ofNat Nat n inst` with a literal index, compare `n`
  with the value actually stored by `inst`. An unusual instance computing the
  ordinary value is a match. For example, in [David Budden’s demonstration](https://x.com/davidmbudden/status/2138109272928199058),
  the right operand of `separation.identity` uses `_private.Budden.0.origin`.
  On the Lean 4.37.1 export, Löb reports index `1`, value `0`, and reduced
  equality `0 = 0`. An accepted replay does not contradict this: the proof is
  valid, but for that statement.
- **Arithmetic.** Compare the selected `Add`, `Sub`, `Mul`, `Div`, `Mod`, `Pow`
  or corresponding heterogeneous operation on `Nat` arguments with standard
  natural arithmetic on the *evaluated* operands. Subtraction stops at zero,
  division by zero gives zero, and remainder by zero gives the dividend.
- **Order.** For `LT.lt`, `LE.le`, `GT.gt` and `GE.ge` on `Nat`, compare the
  selected proposition’s concrete truth value with ordinary ordering.
- **Coercions.** Compare explicit `Coe.coe` from `Nat` to `Nat` with the
  identity function. Other explicit sources converting to `Nat` are for
  review only. An elaborated projection may contain no remaining `Coe.coe`;
  there is then no coercion to report.

A `Different` result concerns these operands, not every possible input to
that instance. Symbolic or opaque values, unrecognized computation and
out-of-range arithmetic give `Inconclusive`, not a discrepancy. The evaluator
uses transparent unfolding, application, local bindings and projections. It
assumes standard Lean primitives. It neither trusts a new axiom nor installs a
reduction rule in the proof kernel. A declaration or its source may still be
misleading in ways not covered by these rules.

## Replay and limits

The reader accepts dense default `lean4export` 3.1.0 tables from Lean 4.35.0
and 4.37.1. Use the default metadata settings. Unsupported features include
metadata expression records, unsafe or partial definitions, mutual blocks
outside inductives, and name segments containing spaces, dots or guillemets.
It validates structural references, not every Lean typing condition.

For replay, the theorem and all declarations that it depends on go through the
same reader, loader and kernel as `loeb import FILE.ndjson`, into a fresh
kernel and in the order of the file. That includes inductive types, projections,
literals, quotients and opaque declarations. The kernel generates the
constructors, recursors and quotient constants itself, and rejects a file that
states something else about them. It uses its own reductions, never equations
supplied by the file. Of the axioms it admits only `propext`,
`Classical.choice` and `Quot.sound`, each with the statement Lean gives it; any
other axiom makes the replay `Unsupported`, and so does an unsafe or partial
declaration. The rules are those of Lean 4.35.0, also for a file of 4.37.1. The
other declarations of the file are not checked. Neither success on a separate
challenge nor evaluating an expression substitutes for replaying the original
proof.

| Stage | Main bounds |
| --- | --- |
| Input | 256 MiB per file, 1 MiB per line, 4,000,000 records, 65,536 declarations, 512 levels of term/level nesting, 1,024 entries per inductive block |
| Evaluation | Unsigned 64-bit naturals, 2,048 steps per evaluation, depth below 64, up to 16 reduction steps shown plus policy and outcome |
| Type scan | 16,384 visits, path and application limits of 128, 64 findings plus an incomplete marker |
| Comparison | 1,000,000 work units per pass, including incoming edges and text comparisons |
| Replay | 1,000,000 steps per declaration, then `Inconclusive` |

These are not a sandbox. Use small files from a controlled build. The kernel
has [known resource and compatibility limits](../README.md#limits).

## Reproduce the tests

`make verify-audit` runs the end-to-end tests with Lean 4.35.0 and compares
the checked-in examples byte for byte. With Lean 4.37.1 installed, run
`python3 reference/audit/verify.py --toolchain 4.37.1` after `make build`.
The test exports 16 target theorems, including a deliberate axiom dependency,
then exercises the audit CLI on the originals, changed references and a
corrupted proof. The Lean tools are only required to generate test data.
