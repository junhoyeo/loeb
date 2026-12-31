# Löb — Lean in Blood

**Our goal is 100% compatibility with Lean 4.**

Löb (ASCII: Loeb) is named after Martin Löb. It is an implementation of Lean 4
written in [Anomaly Blood](https://github.com/anomalyco/blood). It reads `.lean`
source. It is not a separate language.

The goal is not reached yet. The table separates what is verified today from
what is missing. Each verified entry has a command below that reproduces it.

## Status

| Area | Verified today | Missing |
| --- | --- | --- |
| Proof kernel | Dependent types, universe levels with `max` and `imax`, β, δ, ζ and ι reduction, function η, proof irrelevance, the K rule for `Eq` | Lazy unfolding, unfolding of theorems and fast `Nat` arithmetic ([#14](https://github.com/junhoyeo/loeb/issues/14)). Structure η ([#11](https://github.com/junhoyeo/loeb/issues/11)). |
| Lean primitives | 37 constants of `Eq`, `And`, `Or`, `Iff`, `Exists`, `True`, `False`, `Nat`, `Bool` and `List`. Lean 4.35.0 supplies each type and the kernel checks that its own type is the same. | Arbitrary `inductive` declarations, structures and classes ([#11](https://github.com/junhoyeo/loeb/issues/11)). Quotients and the axioms `propext`, `Classical.choice` and `Quot.sound` ([#12](https://github.com/junhoyeo/loeb/issues/12)). |
| Proofs exported by Lean | A declaration with all its dependencies, at any universe levels | `.olean` files and the `lean4export` format ([#16](https://github.com/junhoyeo/loeb/issues/16)) |
| Mathlib v4.35.0 | 181 of the 1,139 public theorems in 12 modules. The kernel accepted every theorem that Lean could export. | The other 958 need a missing feature and are not exported. See [Mathlib benchmark](#mathlib-benchmark). |
| Agreement with Lean's kernel | 181 Mathlib proofs and 10,860 mutated proofs were replayed in the kernel of Lean 4.35.0. Lean accepted nothing that Löb rejected. | Löb accepted 19 mutants that Lean rejects. All have one cause in universe levels ([#9](https://github.com/junhoyeo/loeb/issues/9)). See [Differential test](#differential-test). |
| `.lean` source | One `theorem` per file: typed and implicit binders, `@`, `_` arguments, four tactics | Imports, definitions, constants, notation, type classes, pattern matching, the tactic framework ([#13](https://github.com/junhoyeo/loeb/issues/13)) |

Löb is a research prototype. Do not use it as a trusted proof checker.

## Install

Download a binary from the
[releases page](https://github.com/junhoyeo/loeb/releases). Each release lists
the platforms that it has a binary for. Check the file against
`SHA256SUMS.txt`, unpack it and run `loeb`:

```sh
tar xzf loeb-0.1.0-macos-arm64.tar.gz
cd loeb-0.1.0-macos-arm64
./loeb check examples/Tactic.lean
```

For another platform, build from source.

## Build from source

Use [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28),
pinned in `package.blood`. If you use the Blood launcher, run
`blood toolchain install 0.0.28` first. The package has no dependencies.

```sh
make build
.build/loeb check examples/Tactic.lean
.build/loeb import reference/dependencies.proof
```

`check` reads Lean source. `import` reads a proof that Lean exported. Both
print `checked: FILE` and exit with 0 only when the kernel accepted every
declaration. A rejected file prints the kernel error and exits with 1.

| Command | What it verifies | Needs |
| --- | --- | --- |
| `make test` | Blood type checker and linter, the test suite on the VM and native engines, the demo, the source examples and the committed proof fixtures | Blood |
| `make verify` | `make test`. Lean accepts the same source examples. Lean regenerates the fixtures byte for byte. The type of each primitive equals the type Lean reports. | Lean 4.35.0 through `elan`, Python 3 |
| `make verify-mathlib MATHLIB=DIR` | Lean regenerates the three [Mathlib fixtures](reference/Mathlib.md) from a built checkout. | A built Mathlib v4.35.0 checkout |
| `make benchmark MATHLIB=DIR` | The [Mathlib benchmark](#mathlib-benchmark) | A built Mathlib v4.35.0 checkout |
| `make differential MATHLIB=DIR` | The [differential test](#differential-test) against Lean's kernel. It exits with 2 while [#9](https://github.com/junhoyeo/loeb/issues/9) is open. | A built Mathlib v4.35.0 checkout |

## Project layout

Löb is one Blood package. `blood run -- check FILE.lean` runs the default
entry, and `make build` writes a standalone binary to `.build/loeb`.

| Path | Responsibility |
| --- | --- |
| `main.blood` | Command line, files and exit status |
| `kernel/` | Terms, universe levels, substitution, type checking and conversion |
| `kernel/builtin/` | Types and reduction rules of the Lean primitives |
| `frontend/` | `.lean` theorem commands, the term elaborator and tactics |
| `interchange/` | Proofs that Lean exported: single terms and dependency bundles |
| `examples/` | Lean files that both Lean and Löb check, and a Blood demo |
| `reference/` | Lean exporters, proof fixtures and comparisons with Lean |
| `bench/` | The Mathlib benchmark, the differential test and a [comparison with Lean](bench/lean/compare.py) of checking time and proof size |
| `site/`, `tools/site/` | The website, and scripts that write its benchmark section, draw its share image and test it |

The layout follows [Blood's style guide](https://github.com/anomalyco/blood/blob/v0.0.28/docs/style.md)
and its first-party apps: the manifest and `main.blood` are in the package
root, folders group one concern and share `namespace loeb`, and tests are in
`*_tests.blood` files next to the code. Only the kernel is trusted. The
manifest limits the program to its arguments, files and the terminal.

## Kernel

The kernel is the trusted part. Parsers, tactics and importers build terms,
and the kernel checks the final term in every case.

1. **Terms and universes.** `Expr` has sorts, de Bruijn variables, constants,
   applications, lambdas, dependent products and typed lets. Index zero is the
   innermost binder. Lifting and instantiation avoid capture. Universe levels
   have zero, parameters, successor, `max` and `imax`.
2. **Type checking.** `Kernel.infer` synthesizes the type of a closed term.
   `Kernel.check` also checks that the expected type is a type. A product
   lives in `Sort (imax u v)`, so a product that returns a proposition stays
   in `Prop`.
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

## Proofs exported by Lean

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
When a reference uses new universe levels, the kernel substitutes them in the
exported declaration and checks the result again. A failed import installs
nothing. The older [single-term format](reference/Export.lean) remains for
terms without constants.

## Mathlib benchmark

`make benchmark MATHLIB=DIR` scans the public theorems of 12 built modules of
Mathlib v4.35.0. Lean exports each theorem from the compiled library with its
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

`make differential MATHLIB=DIR` replays proof bundles in the kernel of Lean
4.35.0 and compares the two verdicts.
[Replay.lean](bench/differential/Replay.lean) adds each declaration of a
bundle through Lean's kernel API, without the elaborator.
[fuzz.py](bench/differential/fuzz.py) first runs the 181 bundles of the
Mathlib benchmark. Then it mutates them: it changes variable indices, swaps
subterms, constants and universe levels, exchanges `lam` and `pi`, drops or
moves declarations, and replaces statements.

Results for seeds 1 to 3 with 20 mutants for each bundle:

| Class | Bundles |
| --- | --- |
| Mathlib bundles accepted by both | 181 of 181 |
| Mutants rejected by both | 9,347 |
| Mutants accepted by both | 1,494 |
| Mutants accepted by Lean and rejected by Löb | 0 |
| Mutants accepted by Löb and rejected by Lean | 19 |
| Crashes | 0 |

The 19 mutants have one cause. Löb treats two universe levels as equal when
they are equal for all values of their parameters, for example `imax u 1` and
`max u 1`. Lean's kernel compares normal forms that keep these two apart.
Nothing false is proved, and Lean cannot export such a declaration. It is
still a difference from Lean, tracked in
[#9](https://github.com/junhoyeo/loeb/issues/9).

The Mathlib bundles do not use `List`, `And.rec`, `True.rec`, `False.rec` or
`Iff.rec`. For those, the comparison covers only the 20 hand-written cases
that the test runs first.

## Limits

- Each kernel query has a step budget. `OutOfFuel` means the check is not
  complete. It does not mean the terms are different. The demo uses 10,000
  steps and the CLI uses 100,000.
- The budget does not bound memory, recursion depth or substitution. Source
  files and single-term proofs are limited to 64 KiB and 1,024 tokens.
  Bundles have [their own limits](reference/Format.md). Use small inputs
  from a source you trust ([#15](https://github.com/junhoyeo/loeb/issues/15)).
- Theorems never unfold. Lean can unfold a theorem when a recursor needs a
  constructor. This matters only for elimination into a type, not for proofs
  ([#14](https://github.com/junhoyeo/loeb/issues/14)).
- Löb compares universe levels by their values. It accepts some equalities
  that Lean's kernel rejects ([#9](https://github.com/junhoyeo/loeb/issues/9)).
  Under a nested `imax` it can also miss an equality.
- Term, level and declaration IDs are `u64` values of one `Kernel`. Do not mix
  them between kernels.

## License

Löb is licensed under the [Apache License 2.0](LICENSE). [NOTICE](NOTICE)
lists the material from other projects in this repository.

Löb is an independent project. It is not affiliated with the developers of
Lean or of Blood, and they do not endorse it.
