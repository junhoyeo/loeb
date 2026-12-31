# Löb — Lean in Blood

Löb is a Lean 4 proof checker written in [Anomaly Blood](https://github.com/anomalyco/blood).
It can also inspect a theorem’s statement, show which instances give its terms
their meaning, and compare it with a specification you trust. Once you have a
proof export, all three checks run locally without loading the author’s project.

**Our goal is 100% compatibility with Lean 4.** This is a research prototype.
It supports a [subset of Lean](#status) and is not a replacement for Lean’s
kernel. The name honors Martin Löb. The executable is `loeb`.

| Command | Input | Question |
| --- | --- | --- |
| `loeb audit FILE --decl NAME` | `leanexport` NDJSON | What does this theorem say? Can Löb replay its proof? |
| `loeb audit FILE --decl NAME --against SPEC` | Two independent exports | Did the statement or a definition it uses change? |
| `loeb check FILE` | A single `.lean` theorem | Does this supported source file elaborate and check? |
| `loeb import FILE` | A Löb `.proof` file | Does the kernel check each declaration in the bundle? |

## Try it

`audit` needs version 0.1.1 or later. To build from source, use
[Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28)
as pinned in [package.blood](package.blood). With the Blood launcher, run
`blood toolchain install 0.0.28` first. No other packages are required.

```sh
make build
.build/loeb audit reference/audit/via.ndjson --decl AuditDemo.via
.build/loeb check examples/Tactic.lean
.build/loeb import reference/dependencies.proof
```

The first command after the build replays a theorem and its dependency. Both
check in a fresh Blood kernel. Now try a theorem that deserves a closer look:

```sh
.build/loeb audit reference/audit/numeral.ndjson --decl AuditDemo.numeral
```

In [the example](reference/audit/Samples.lean), `7` is a natural-number
literal, but a local instance supplies zero as its value. The theorem reads
`(7 : Nat) = 0`. The audit returns **exit 1** and reports, in part:

```text
Nat equality after reduction: 0 = 0
Axioms: none
Blood replay: unsupported — OfNat: inductive family not implemented by the kernel
Statement comparison: not requested
Meaning: 1 different, 0 unresolved, 1 matched

type.arg[1] · OfNat.ofNat · different
  expected: 7
  actual: 0
  instance: AuditDemo.shifted
  → Nat literal: OfNat.ofNat at index 7 should denote 7
  → unfold OfNat.ofNat
  → unfold AuditDemo.shifted
  → project OfNat[0]
  → Selected application reduces to 0
```

These are separate results. Löb can follow the instance and evaluate the
operands even though its proof kernel cannot yet check the `OfNat` structure.
**Unsupported means unchecked**, not rejected. The audit never submits a new
proof of `0 = 0` in place of the original proof.

## Audit a Lean export

Use a trusted build to produce an export. In a built Lake project with Lean
4.35.0 or 4.37.1, replace the module and declaration names below:

```sh
lake env leanexport MyModule -- MyProject.result > submission.ndjson
loeb audit submission.ndjson --decl MyProject.result --json
```

To compare a solution with a challenge or a new proof with an approved
revision, **export the reference independently**. The target name defaults
to the same name in both files. Use `--against-decl` if the names differ.

```sh
loeb audit submission.ndjson --decl MyProject.result \
  --against challenge.ndjson --against-decl Problem.statement
```

The comparison follows definitions, not just theorem names. A change inside
a referenced definition can change the statement even if its printed text is
identical. A proof-only change is reported separately. Structural agreement
does not establish that a formal statement captures the intended mathematics.

The audit inspects concrete `Nat` literals, arithmetic, ordering and explicit
coercions to `Nat`. It reports the selected instance, expected and computed
values, and steps that led to a discrepancy. It also lists reachable axioms,
including indirect ones. The default policy permits none.

| Audit exit | Interpretation |
| --- | --- |
| `0` | Blood accepted the proof. No reachable axioms or flagged occurrences. Any requested reference matched. A statement may have no applicable rules. |
| `1` | A concrete difference, reference mismatch, reachable axiom or rejected proof. This takes precedence over incomplete checks. |
| `2` | An unsupported or inconclusive check, without a definite failure. |
| `3` | Bad arguments, unreadable or invalid export, or missing or non-theorem target. |

See [the audit guide](reference/Audit.md) for the exact rules, JSON fields,
limits, and a worked example with two exports. Use controlled inputs: a
supplied export is not proof of what a particular checkout produced. Do not
build or import an unfamiliar Lean project on a trusted machine.

## Status

| Component | Supported | Limits |
| --- | --- | --- |
| Standard exports | Read `lean4export` 3.1.0 NDJSON from Lean 4.35.0 and 4.37.1. Inspect definitions, constructors, recursors, projections, literals and axioms. | No direct `.olean` input. Reading a declaration is not kernel acceptance ([#16](https://github.com/junhoyeo/loeb/issues/16)). |
| Kernel | Dependent types, universes with `max` and `imax`, β, δ, ζ and ι reduction, function η, proof irrelevance and the K rule for `Eq`. | No lazy or theorem unfolding, fast `Nat` arithmetic ([#14](https://github.com/junhoyeo/loeb/issues/14)) or structure η ([#11](https://github.com/junhoyeo/loeb/issues/11)). |
| Primitives | 37 constants for `Eq`, `And`, `Or`, `Iff`, `Exists`, `True`, `False`, `Nat`, `Bool` and `List`, with types compared against Lean. | No general Lean inductive declarations or structures ([#11](https://github.com/junhoyeo/loeb/issues/11)), quotients or standard axioms ([#12](https://github.com/junhoyeo/loeb/issues/12)). |
| Source | One theorem with typed and implicit binders, `@`, `_` arguments and four tactics. | No imports, definitions, constants, notation, type classes or general tactic framework ([#13](https://github.com/junhoyeo/loeb/issues/13)). |
| Mathlib v4.35.0 | The custom `.proof` exporter and kernel checked 181 of 1,139 theorems in 12 modules. | The other 958 were not exported. These are **not** statistics for the NDJSON reader. |
| Kernel agreement | The same verdict as the kernel of Lean 4.35.0 on 181 Mathlib proofs, 173 declarations about the primitives, 20,856 mutated proofs and 15,000 generated uses of universe levels. See [the differential test](#differential-test). | Lean unfolds a theorem when a recursor needs it ([#14](https://github.com/junhoyeo/loeb/issues/14)). |

## Install a release

Choose your platform on the [releases page](https://github.com/junhoyeo/loeb/releases)
and compare the archive with `SHA256SUMS.txt`. For example, on Apple Silicon:

```sh
tar xzf loeb-0.1.1-macos-arm64.tar.gz
cd loeb-0.1.1-macos-arm64
./loeb check examples/Tactic.lean
./loeb audit examples/via.ndjson --decl AuditDemo.via
```

Use `./loeb` from the extracted directory or put the binary on your `PATH`.
The `check` and `import` commands print `checked: FILE` and exit with 0 when
the kernel accepts every declaration. Rejection exits with 1.

## Verification

| Command | What it verifies | Needs |
| --- | --- | --- |
| `make test` | Blood type checker and linter, the test suite on the VM and native engines, the demo, the source examples and the committed proof fixtures | Blood |
| `make verify-audit` | Export real Lean examples, check the fixtures, exercise the audit CLI and test a corrupted proof. | Lean 4.35.0 through `elan`, Python 3 |
| `make verify` | `make test` and `make verify-audit`. Lean accepts the same source examples. Lean regenerates the fixtures byte for byte. The type of each primitive equals the type Lean reports. The verdicts on 160 recorded proofs and 3,200 questions about universe levels equal those of Lean's kernel. | Lean 4.35.0 through `elan`, Python 3 |
| `make verify-mathlib MATHLIB=DIR` | Lean regenerates the three [Mathlib fixtures](reference/Mathlib.md) from a built checkout. | A built Mathlib v4.35.0 checkout |
| `make benchmark MATHLIB=DIR` | The [Mathlib benchmark](#mathlib-benchmark) | A built Mathlib v4.35.0 checkout |
| `make differential-lean` | The parts of the [differential test](#differential-test) that need no Mathlib | Lean 4.35.0 through `elan`, Python 3 |
| `make differential MATHLIB=DIR` | The whole [differential test](#differential-test) against Lean's kernel | A built Mathlib v4.35.0 checkout |

## Project layout

Löb is one Blood package. `blood run -- check FILE.lean` runs the default
entry, and `make build` writes a standalone binary to `.build/loeb`.

| Path | Responsibility |
| --- | --- |
| `main.blood` | Command line, files and exit status |
| `kernel/` | Terms, universe levels, substitution, type checking and conversion |
| `kernel/builtin/` | Types and reduction rules of the Lean primitives |
| `frontend/` | `.lean` theorem commands, the term elaborator and tactics |
| `audit/` | Standard Lean exports, interpretation checks, structural comparison, kernel replay and reports |
| `interchange/` | Proofs that Lean exported: single terms and dependency bundles |
| `examples/` | Lean files that both Lean and Löb check, and a Blood demo |
| `reference/` | Lean exporters, proof fixtures and comparisons with Lean |
| `bench/` | The Mathlib benchmark, the differential test and a [comparison with Lean](bench/lean/compare.py) of checking time and proof size |
| `site/`, `tools/site/` | The website, and scripts that write its benchmark section, draw its share image and test it |

The layout follows [Blood's style guide](https://github.com/anomalyco/blood/blob/v0.0.28/docs/style.md)
and its first-party apps: the manifest and `main.blood` are in the package
root, folders group one concern and share `namespace loeb`, and tests are in
`*_tests.blood` files next to the code. The kernel decides proof acceptance. The
manifest limits the program to its arguments, files and the terminal.

## Kernel

Parsers, tactics and importers build terms. Only a kernel check of the actual
proof can report an accepted replay. Semantic findings have a separate path.

1. **Terms and universes.** `Expr` has sorts, de Bruijn variables, constants,
   applications, lambdas, dependent products and typed lets. Index zero is the
   innermost binder. Lifting and instantiation avoid capture. Universe levels
   have zero, parameters, successor, `max` and `imax`.
   [levels.blood](kernel/levels.blood) is a port of `level.cpp` from Lean's
   kernel. It compares normal forms as Lean does, so some levels that are
   equal for all values are not equal for the kernel.
2. **Type checking.** `Kernel.infer` synthesizes the type of a closed term.
   `Kernel.check` also checks that the expected type is a type. A product
   lives in `Sort (imax u v)`, so a product that returns a proposition stays
   in `Prop`. A declaration with universe parameters is checked once, for all
   their values, and each use instantiates it.
3. **Conversion.** `Kernel.whnf` reduces applications (β), lets (ζ),
   transparent definitions (δ) and recursors on constructors (ι).
   `Kernel.defeq` checks types first, compares under binders and handles
   function η and proof irrelevance. `Eq.rec` also reduces when both endpoints
   are definitionally equal, and `True.rec` reduces for any proof, as in Lean.
4. **Primitives.** [kernel/builtin.blood](kernel/builtin.blood) lists the 37
   Lean constants that the kernel knows. The kernel generates their types and
   reduction rules. A proof file cannot supply or replace them. `Or.rec` and
   `Exists.rec` eliminate only into `Prop`. The other recursors eliminate into
   any sort.
5. **First-order inductives.** `Kernel.inductive` registers a new family in
   `Type` with its constructors and a dependent recursor. Fields are a closed
   earlier type or the family itself. See the
   [Nat and tree tests](kernel/inductive_tests.blood). This API does not read
   Lean `inductive` declarations.

## Lean source

`check` accepts one `theorem` per file, with a stated proposition and a term
or a `by` script. For example:

```lean
theorem forward : forall (P Q : Prop), (P -> Q) -> P -> Q := by
  intro P; intro Q; intro f; intro p; apply f; assumption
```

The [parser](frontend/parser.blood) reads `Prop`, `Type`, `Sort`,
`forall`/`∀`, `fun`/`λ`, arrows, application and typed lets. Binders are
`(x : T)` or implicit `{x : T}`. The [elaborator](frontend/elaborate.blood)
inserts an argument for each implicit binder and solves it by first-order
unification from the types of the other arguments. `@f` passes every argument
explicitly and `_` asks for an inferred argument:

```lean
theorem inferredIdentity :
    (forall {A : Prop}, A -> A) -> forall (P : Prop), P -> P :=
  fun (f : forall {A : Prop}, A -> A) (P : Prop) (p : P) => f p
```

An argument that unification cannot determine is an error. Binders need
their types, and source terms cannot name constants yet.
[Scripts](frontend/tactics.blood) use `intro`, `exact`, `apply` and
`assumption`, separated by semicolons. Tactics do not insert implicit
arguments.

Lean checks every `.lean` file in [examples](examples) as part of `make verify`.

## Löb proof bundles

Append `#loeb_bundle Name` to a Lean file that contains the
[exporter](reference/Bundle.lean). Lean prints the declaration after all the
definitions and theorems it depends on. `import` checks each declaration
before the next one can use it. [Format.md](reference/Format.md) describes
the format.

[This Lean file](examples/Dependencies.lean) proves a fact about `List.cons`
through a universe-polymorphic definition that is used at two levels. Its
[export](reference/dependencies.proof) is checked without Lean:

```sh
.build/loeb import reference/dependencies.proof
```

The importer rejects forward references, cycles, repeated names, axioms and
constants that are not primitives. Theorems are opaque and definitions unfold.
The kernel checks a declaration once for all values of its universe
parameters. A failed import installs nothing. The older [single-term format](reference/Export.lean) remains for
terms without constants.

## Mathlib benchmark

`make benchmark MATHLIB=DIR` scans the public theorems of 12 built modules of
Mathlib v4.35.0. The custom exporter reads the compiled library and writes each supported theorem with its
dependencies, and the kernel checks the export. Nothing is stated again by
hand. The list of modules is in [benchmark.py](bench/mathlib/benchmark.py).

| Result | Theorems |
| --- | --- |
| Scanned | 1,139 |
| Exported by Lean | 181 |
| Accepted by the kernel | 181 |
| Rejected by the kernel | 0 |
| Checker crashes | 0 |

None of the 181 theorems depends on an axiom. The other 958 theorems are not
exported, because a declaration they depend on needs a missing feature. The
first such declaration decides the group:

| Missing feature | Theorems | Most frequent |
| --- | --- | --- |
| Inductive types and structures that are not primitives | 859 | `Decidable` 217, `PUnit` 68, `Membership` 64, `LE` 54, `BEq` 41 |
| The axiom `propext` | 43 | |
| Quotients | 34 | `Quot` |
| Structure projections | 22 | `And` |

These numbers are for 12 modules of basic logic and functions. They are not
an estimate for all of Mathlib.

## Differential test

`make differential MATHLIB=DIR` gives the same proof bundles to Löb and to the
kernel of Lean 4.35.0 and compares the two verdicts.
[Replay.lean](bench/differential/Replay.lean) adds each declaration of a
bundle through Lean's kernel API, without the elaborator. The test fails when
one verdict is different, in either direction. It has three parts:

1. **Universe levels.** [levels.py](bench/differential/levels.py) generates
   proofs that use levels in every place where the kernel looks at them, and
   typed terms whose `let` variables must unfold.
2. **Primitives.** [Primitives.lean](bench/differential/Primitives.lean) has
   173 definitions and theorems that use all 37 primitives.
3. **Mathlib.** The 181 theorems of the Mathlib benchmark.

[fuzz.py](bench/differential/fuzz.py) also mutates the proofs of parts 2 and 3:
it changes variable indices, swaps subterms, constants and universe levels,
exchanges `lam` and `pi`, drops or moves declarations, and replaces
statements.

Results for seeds 1 to 3, with 20 mutants for each proof:

| Proofs | Accepted by both | Rejected by both | Different verdict | Crashes |
| --- | --- | --- | --- | --- |
| Generated uses of universe levels | 10,021 | 4,979 | 0 | 0 |
| Declarations about the primitives | 173 | 0 | 0 | 0 |
| Mutants of them | 1,246 | 8,750 | 0 | 0 |
| Mathlib theorems | 181 | 0 | 0 | 0 |
| Mutants of them | 1,493 | 9,367 | 0 | 0 |

`make differential` runs seed 1. [cases](bench/differential/cases) has 160
small proofs, one for each behaviour of Lean's kernel that an audit of its
source found. `make verify` checks them. One of them has a different verdict:
Lean unfolds a theorem there ([#14](https://github.com/junhoyeo/loeb/issues/14)).

## Limits

- Each kernel query has a step budget. `OutOfFuel` means the check is not
  complete. It does not mean the terms are different. The demo uses 10,000
  steps and the CLI uses 1,000,000.
- The budget does not bound memory, recursion depth or substitution. Source
  files and single-term proofs are limited to 64 KiB and 1,024 tokens.
  Bundles have [their own limits](reference/Format.md). Use small inputs
  from a source you trust ([#15](https://github.com/junhoyeo/loeb/issues/15)).
- Theorems never unfold. Lean can unfold a theorem when a recursor needs a
  constructor. This matters only for elimination into a type, not for proofs
  ([#14](https://github.com/junhoyeo/loeb/issues/14)).
- Lean's kernel keeps a universe level as it is when an instantiation puts the
  same object back into it. Löb has no such object identity and always
  simplifies. A proof whose verdict depends on this can differ.
- Term, level and declaration IDs are `u64` values of one `Kernel`. Do not mix
  them between kernels.

## License

Löb is licensed under the [Apache License 2.0](LICENSE). [NOTICE](NOTICE)
lists the material from other projects in this repository.

Löb is an independent project. It is not affiliated with the developers of
Lean or of Blood, and they do not endorse it.
