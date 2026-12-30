# Löb — Lean in Blood

**Our goal is 100% compatibility with Lean 4.**

Löb (ASCII: Loeb), named after Martin Löb, is an experimental implementation
of Lean 4 in [Anomaly Blood](https://github.com/anomalyco/blood). It reads
`.lean` source, not a separate programming language. Today it checks a subset
of Lean theorems and proof terms exported from Lean 4.35.0. It does not yet
accept arbitrary Lean files, `.olean` files, or the standard `lean4export`
format. The `.proof` files are internal interchange fixtures, not source.

## Run

Use [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28),
pinned in `package.blood`. If you use the Blood launcher, run
`blood toolchain install 0.0.28` first. No package dependencies are needed.

```sh
make build
.build/loeb check examples/Term.lean
.build/loeb check examples/Tactic.lean
.build/loeb import reference/identity.proof
```

`make test` runs the Blood type checker, linter, VM and native suites, demo,
and CLI examples. `make verify` also uses `elan` and Lean 4.35.0 to check the
same source examples and regenerate the proof export before importing it.

The [demo](demo.blood) constructs the proposition `∀ P : Prop, P → P`.
It checks `fun (P : Prop) (p : P) => p` and requires the checker to reject
`fun (P : Prop) (p : P) => P` with `TypeMismatch`. In the second term the
body is a proposition of type `Prop`, not a proof of `P`.

[Lean reference cases](reference/Kernel.lean) are handwritten comparisons.
The [exporter](reference/Export.lean) is a separate test: it reads the type
and body of a declaration from Lean's environment and Löb checks the
exported terms independently.

## The kernel fragment

1. **Syntax and substitution.** `Expr` has sorts, de Bruijn variables,
   constants, applications, lambdas, dependent products and typed lets.
   Index zero denotes the innermost binder. Lifting and instantiation avoid
   capture, including in nested let bodies. Universes have zero, parameters,
   successor, maximum and impredicative maximum (`imax`).
2. **Dependent checking.** `Kernel.infer` synthesizes a closed term's type.
   `Kernel.check` also checks the expected type is a type. Variable lookup
   lifts through the local context, application substitutes into the result
   type, and a product lives in `Sort (imax u v)`. In particular, a product
   returning a proposition stays in `Prop` regardless of its domain.
3. **Conversion.** `Kernel.whnf` reduces head applications (β), lets (ζ) and
   transparent definitions (δ). `Kernel.defeq` checks types before conversion,
   compares under binders and handles function η and proof irrelevance.
   `Kernel.define` checks both type and body against earlier declarations;
   opaque definitions have no unfolding rule.
4. **First-order inductives.** `Kernel.inductive` registers a fresh family in
   `Type`, its constructors and a dependent recursor with a chosen motive
   universe. Pass one field list per constructor. For example, `[[], []]`
   describes Bool and `[[], [.Direct]]` describes Nat. A `.Fixed(ty)` field
   must be a closed, previously available small type. Recursive fields must
   be `.Direct`: strict positivity follows from the representation, not from
   an analysis of arbitrary user-supplied type expressions. The ι rule passes
   the selected case its fields, then induction hypotheses for each direct
   recursive field. Opaque major premises stay stuck. See the [Nat and
   branching tree tests](inductive_tests.blood).

## Checking source and exported terms

`check` accepts one named `theorem` per file, with an explicit proposition
and either a term or `by` script. There are no imports, attributes or preceding
commands. For example:

```lean
theorem tacticIdentity : forall (P : Prop), P -> P := by
  intro P; intro p; exact p
```

The [term parser](parser.blood) handles `Prop`, `Type`, `Sort`, typed
binders, `forall`/`∀`, `fun`/`λ`, arrows, application and typed lets. Names
resolve to the nearest enclosing binder. It does not resolve constants or
infer omitted binder annotations. [Scripts](tactics.blood) use `intro`,
`exact`, `apply`, and `assumption`, separated by semicolons. `apply` can open
multiple goals but does not solve implicit arguments by unification. The
kernel checks the final term even when every tactic succeeded.

`import` reads [Löb v1](reference/Format.md). It never treats the name in
the file as evidence for the theorem. A successful check installs the value as
an opaque definition in a fresh kernel. Source checking and importing do not
require Lean at runtime.

### Mathlib compatibility sample

`make test` checks three [committed proof streams](reference/mathlib) from
Mathlib v4.35.0: `Mathlib.Tactic.GCongr.imp_mono`, `BAll.imp_left` and
`BAll.imp_right`. These are actual elaborated declarations, not statements
proved again by Löb. They require no constant references. See the
[reproduction instructions](reference/Mathlib.md) to compare against a local
Mathlib checkout. This does not establish compatibility with other theorems.

## API and limits

`Kernel.new(budget)` starts an empty environment with universe zero at ID 0.
Use `parameter`, `successor`, `maximum` and `imaximum` to create levels, and
`term` to append expressions. Only previously allocated children are valid.
Term, level and declaration IDs are local to one kernel. They are all `u64`;
do not mix them. `expr` inspects an expression. `define` returns a **term**
ID for the new constant. Failed checks do not install declarations.

Each top-level query resets its budget. Inference, conversion and weak-head
reduction consume fuel; `OutOfFuel` is an inconclusive error, not inequality.
The demo uses 10,000 steps and the CLI uses 100,000. The CLI accepts at most
64 KiB and 1,024 source tokens or interchange opcodes. Universe numerals in
source are capped at 1,024. The arena retains intermediate terms. Fuel does
not bound allocation, recursion depth, universe comparison or substitution.
Use small, trusted inputs. This is not a production proof checker.

Universe parameters are symbolic within a kernel, not declarations with
per-use universe instantiation. Equality of unresolved symbolic `imax`
expressions is conservative and can miss equivalent levels. The inductive
API does not implement mutual, nested, indexed or parameterized families.
There are no quotients or structures, no general metaprogramming runtime,
and no general support for importing Mathlib.
