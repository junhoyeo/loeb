# Löb — Lean 4, rewritten in Blood

[![GitHub Stars](https://img.shields.io/github/stars/junhoyeo/loeb?style=for-the-badge&color=e1253f&labelColor=0a0a0a)](https://github.com/junhoyeo/loeb/stargazers)
[![Release](https://img.shields.io/github/v/release/junhoyeo/loeb?style=for-the-badge&color=1f1f1f&labelColor=0a0a0a)](https://github.com/junhoyeo/loeb/releases)
[![Lean](https://img.shields.io/badge/Lean-4.35.0%20%2F%204.37.1-1f1f1f?style=for-the-badge&labelColor=0a0a0a)](https://loeb.sh/compatibility)
[![License](https://img.shields.io/badge/License-Apache--2.0-1f1f1f?style=for-the-badge&labelColor=0a0a0a)](LICENSE)

> **If you want a faster Lean 4 proof checker and real semantic theorem auditing, [★ star this repo](https://github.com/junhoyeo/loeb)** — it helps more Lean, Mathlib, and AI-math builders find Löb.
>
> **[loeb.sh](https://loeb.sh)** / **[Compatibility Matrix](https://loeb.sh/compatibility)** / **[Releases](https://github.com/junhoyeo/loeb/releases)** / **[Audit Guide](reference/Audit.md)** / **[Sponsor](https://github.com/sponsors/junhoyeo)**
>
> **For AI-math labs & teams:** Löb is built independently. Running Lean verification at RL scale or need custom `loeb audit` / spec-checking pipelines? Open to research grants, lab sponsorships, and direct engineering engagements — [`i@junho.io`](mailto:i@junho.io).

**149× faster cold starts. 79× less RAM. 1.8× faster kernel. 1.49× faster native tactics.**

Löb is a Lean 4 proof checker, native tactic engine, and semantic theorem auditor written from scratch in [Blood](https://blood-lang.org) — supporting **Lean 4.35.0 (`.olean` v2) and Lean 4.37.1 (`.olean` v4)**. Goal: **100% compatibility with Lean 4**, with the same kernel verdicts at a fraction of the time and memory.

[![Löb vs Lean 4 benchmarks](.github/assets/benchmarks.png)](https://loeb.sh)

### Install in one line

macOS (Apple silicon) and Linux (x86-64 / arm64):

```sh
curl -fsSL https://loeb.sh/install.sh | sh
```

| Command | Input | What it does |
| --- | --- | --- |
| `loeb check FILE` | `.lean` file or Lake project (`DIR`) | Elaborates and kernel-checks Lean 4.35.0 / 4.37.1 source with `.olean` imports (`-j 1` reuses imports in memory; `--deep` rechecks imported proofs; `--pure` runs the pure-Blood VM) |
| `loeb audit FILE --decl NAME` | `lean4export` NDJSON | Exposes what literals & operators actually mean, lists reachable axioms, and replays the proof in a fresh Blood kernel without Lean |
| `loeb audit ... --against SPEC` | Two independent exports | Diffs theorem statements across every referenced definition to catch silent spec drift |
| `loeb import FILE` | `lean4export` NDJSON or `.proof` | Independently verifies every declaration in a fresh Blood kernel with zero Lean installation required |

- **1,139 of 1,139** Mathlib proofs verified via `lean4export` (182,212 declarations, 0 failures)
- **5,020 of 5,020** target declarations matching Lean across `Init.Prelude`, `Init.Core`, and four Mathlib modules
- **1,145 passing tests**, **0 verdict disagreements** on 26,534 mutated core/Mathlib exports, and **374 hostile-input cases** with 0 crashes

---

## Native tactic engine: 18 arithmetic & algebraic tactics in Blood

Löb runs **18 arithmetic and algebraic tactics natively in Blood** — including `omega`, `linarith`, `nlinarith`, `bound`, `norm_num`, `positivity`, `ring`, `ring_nf`, `field_simp`, `gcongr`, `convert`, `convert_to`, and `norm_cast` inside `conv` — with zero VM startups. Unsupported tactics fall back to a pure-Blood VM (`--pure`) or an optional OS-sandboxed worker, and **every returned proof term is verified by Löb's kernel**.

Across 1,600 kernel-checked theorems (200 per tactic), native Blood tactics finish in **41.95 s vs Lean's 62.35 s CPU (1.49× faster)** with **−12.3% average peak RAM**:

[![Native Blood tactics benchmark](.github/assets/tactics.png)](https://loeb.sh/#speed)

---

## Semantic proof auditing: catch redefined literals, hidden axioms, and spec drift

A valid Lean proof does not prove that a theorem says what it looks like. A local instance can silently redefine `1`, `+`, or `<` so `(0 : Nat) = 1` checks cleanly with `rfl` and zero axioms.

**`loeb audit` catches it** — along with hidden axioms and definition drift (`--against`) — locally from a standard `lean4export` file, without running the author's Lean project:

[![Lean accepts 0 = 1, Löb flags it](.github/assets/audit-0-equals-1.png)](https://loeb.sh/#audit)

Try it directly on the repo fixture ([ZeroIsOne.lean](site/proofs/ZeroIsOne.lean)):

```sh
.build/loeb audit site/proofs/ZeroIsOne.ndjson --decl zeroIsOne
```

```text
Nat equality after reduction: 0 = 0
Axioms: none
Blood replay: accepted — checked proof and dependencies
Statement comparison: not requested
Meaning: 1 different, 0 unresolved, 1 matched

type.arg[2] · OfNat.ofNat · different
  expected: 1
  actual: 0
  instance: trick
  → Nat literal: OfNat.ofNat at index 1 should denote 1
  → unfold OfNat.ofNat
  → unfold trick
  → project OfNat[0]
  → unfold OfNat.ofNat
  → unfold instOfNatNat
  → project OfNat[0]
  → Selected application reduces to 0
```

`loeb audit` returns **exit 1** even though the kernel accepted the proof. **An accepted proof does not show that a statement says what it seems to say.**

### Audit your own Lean export

Export from a trusted Lake build (Lean 4.35.0 or 4.37.1):

```sh
lake env leanexport MyModule -- MyProject.result > submission.ndjson
loeb audit submission.ndjson --decl MyProject.result --json
```

Compare a submission against an independently exported specification (follows every referenced definition, not just theorem names; proof-only changes are reported separately):

```sh
loeb audit submission.ndjson --decl MyProject.result \
  --against challenge.ndjson --against-decl Problem.statement
```

| Audit exit | Interpretation |
| --- | --- |
| `0` | Blood accepted the proof. No reachable axioms or flagged occurrences. Any requested reference matched. |
| `1` | A concrete meaning difference, reference mismatch, reachable axiom, or rejected proof. |
| `2` | An unsupported or inconclusive check, without a definite failure. |
| `3` | Bad arguments, unreadable/invalid export, or missing/non-theorem target. |

See [reference/Audit.md](reference/Audit.md) for the exact rules, JSON schema, and worked examples.

---

## Build from source

Version 0.4.0 adds shared in-memory imports in `loeb check -j 1`, static `lakefile.lean` reading, kernel and elaborator memory bounds, native `ring_nf`/`gcongr`/`convert`/`convert_to`, and **Lean 4.35.0 + 4.37.1** toolchain support.

Build from source with [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28) (`blood toolchain install 0.0.28`). `audit` and `import` need no Lean installation; `check` reads compiled `.olean` libraries from Lean 4.35.0 or 4.37.1 via `elan`:

```sh
git clone https://github.com/junhoyeo/loeb
cd loeb
make build
.build/loeb audit reference/audit/via.ndjson --decl AuditDemo.via
.build/loeb import reference/export/Quot.sound.ndjson
.build/loeb check examples/Tactic.lean
.build/loeb import reference/dependencies.proof
```

## Check a Lean export

`loeb import` checks every declaration of an export in file order. Nothing in
the file is taken on trust:

```sh
lake env leanexport MyModule -- MyProject.result > result.ndjson
loeb import result.ndjson
```

It prints `checked: FILE` and exits with 0 only when the kernel accepted every
declaration. Otherwise it prints the error and the name of the declaration
that failed, and exits with 1.

- **Inductive types.** The file states each type with its constructors, and
  also what Lean derived from them: the recursors with their rules, and the
  counts and flags. The kernel derives all of that again and refuses the file
  if one statement differs (`Error.BadInductive`).
- **Axioms.** Only `propext`, `Classical.choice` and `Quot.sound` are
  admitted, and only with the statements Lean gives them over the genuine
  `Eq`, `Iff`, `Nonempty` and `Quot`. Any other axiom is refused
  (`Error.AxiomNotAllowed`). This is stricter than Lean's kernel, which
  admits every well-typed axiom. After `checked: FILE`, a line `axioms: ...`
  lists the axioms that the file declares.
- **Names that the kernel knows.** Lean's kernel finds 32 constants by
  name, such as `Nat`, `Nat.add` and `String`, and computes with them. A
  file that declares one of them must declare exactly what Lean 4.35.0 or
  4.37.1 declares, with everything that declaration depends on. Otherwise
  the file is refused (`Error.PrimitiveMismatch`).
- **Unsafe and partial declarations** and files written with
  `--export-mdata` are refused (`Error.Unsupported`). `leanexport` writes
  neither unless it is asked to.

The reader accepts format 3.1.0 as Lean 4.35.0 and 4.37.1 write it. The kernel
follows Lean 4.35.0.

## Status

| Component | Supported | Limits |
| --- | --- | --- |
| Standard exports | `loeb import` checks every declaration of a `lean4export` 3.1.0 NDJSON file from Lean 4.35.0: definitions, theorems, opaque constants, inductive types with their recursors, quotients and the three standard axioms. `loeb audit` inspects the same files. | For `.olean` imports, use `loeb check` instead. Unsafe and partial declarations are refused. |
| Kernel | A port of the type checker of Lean 4.35.0: dependent types, universes, β, δ, ζ and ι reduction, lazy unfolding by reducibility hints, unfolding of theorems, projections, η for functions and structures, unit-like types, proof irrelevance, the K rule, `Nat` and string literals with fast arithmetic, and quotients. | `loeb import` is stricter than Lean's kernel in [four places](#limits), and it stops at fixed [limits of size](#limits) that Lean does not have. |
| Inductive types | Arbitrary `inductive` declarations as Lean's kernel admits them: parameters, indices, mutual, nested and reflexive types, structures and classes, with generated recursors and their rules. The 37 constants of the `.proof` format are ordinary declarations of this kind. | The standard export reader refuses unsafe declarations. |
| Source | `loeb check` reads files and Lake projects with imports, definitions, inductive types, type classes, notation, macros and tactics. The kernel checks the resulting proof terms. Compiled Lean tactics can use the Blood VM or an optional locally built worker. The output names each axiom beyond Lean's three and counts imported proofs that were not checked again. `--deep` rechecks them. | [Compatibility is incomplete](https://github.com/junhoyeo/loeb/issues/27). Unsupported features return `not supported yet` and exit status 3. |
| Mathlib v4.35.0 | All 1,139 public theorems of 12 modules: `lean4export` wrote each theorem with everything it depends on (182,212 declarations), and the kernel accepted every file. See [the Mathlib benchmark](#mathlib-benchmark). | The 12 modules are basic logic, functions, `Nat`, `Bool` and `List`. They are not all of Mathlib. |
| Kernel agreement | The same verdict as the kernel of Lean 4.35.0 on 3,754 mutated exports of Lean core, on 133 inductive declarations with their recursors, and on the proofs, mutants and universe levels of the `.proof` format. See [the differential test](#differential-test). | Mutants that only Löb refuses because of its stricter rules are counted apart. |

## Install a release

Install the latest release on macOS (Apple silicon) or Linux (x86-64 or arm64):

```sh
curl -fsSL https://loeb.sh/install.sh | sh
```

Or download an archive for your platform from the
[releases page](https://github.com/junhoyeo/loeb/releases) and compare it with
`SHA256SUMS.txt`. For example, on Apple Silicon:

```sh
tar xzf loeb-0.4.0-macos-arm64.tar.gz
cd loeb-0.4.0-macos-arm64
./loeb check examples/Tactic.lean
./loeb audit examples/via.ndjson --decl AuditDemo.via
```

Use `./loeb` from the extracted directory, or add that directory to `PATH`.
Keep `runtime/compiled/` (the 4.35.0 and 4.37.1 adapter `.olean` files) with
the binary. The archives run compiled tactics in the Blood VM. They omit
`loeb-worker` because it links to a machine-specific Lean installation. To
build this optional worker from source, install Lean 4.35.0 and/or 4.37.1
through `elan` and run `sh runtime/live/bundle.sh` in the repository root.

The macOS binary is signed ad hoc. The release build does not use an Apple
Developer ID certificate or submit binaries for notarization.

The `check` and `import` commands print `checked: FILE` and exit with 0 when
the kernel accepts every declaration. Rejection exits with 1.

## Verification

| Command | What it verifies | Needs |
| --- | --- | --- |
| `make test` | Blood type checker and linter, the test suite on the VM and native engines, the demo, the source examples and the committed proof fixtures | Blood, Lean 4.35.0 through `elan`, Python 3 |
| `make verify-audit` | Export real Lean examples, check the fixtures, exercise the audit CLI and test a corrupted proof. | Lean 4.35.0 through `elan`, Python 3 |
| `make verify-export` | Lean writes the [export fixtures](reference/export) and the [pinned digests](kernel/pins_table.blood) again byte for byte. Lean's kernel and Löb give the same verdict on hand-written exports, on 133 inductive declarations (with equal recursors), on 1,500 comparisons of universe levels, and on 33 theorems about literals and quotients with three wrong variants. | Lean 4.35.0 and 4.37.1 through `elan`, Python 3, network for the first build of `lean4export` |
| `make verify-elab` | What `loeb check` says about axioms, `sorry`, unchecked imports, names that a file shares with an import and modules with parts of two builds, a project that is not built, and Lean's compiled tactics inside files. | Lean 4.35.0 through `elan`, Python 3 |
| `make verify` | `make test`, `make verify-audit`, `make verify-export` and `make verify-elab`. Lean accepts the same source examples. Lean regenerates the fixtures byte for byte. The type of each primitive equals the type Lean reports. The verdicts on 160 recorded proofs and 3,200 questions about universe levels equal those of Lean's kernel. | The same |
| `make verify-mathlib MATHLIB=DIR` | Lean regenerates the three [Mathlib fixtures](reference/Mathlib.md) from a built checkout. | A built Mathlib v4.35.0 checkout |
| `make hostile` | 350 export cases and 24 elaborator cases must finish within resource limits without crashing. The [budget sweep](bench/hostile/budgets.blood) also checks that a kernel that ran out of fuel can be reused. | Blood, Python 3 |
| `make benchmark-export MATHLIB=DIR` | The [Mathlib benchmark](#mathlib-benchmark) on `lean4export` files, and the same for 189 declarations of Lean core | A built Mathlib v4.35.0 checkout |
| `make differential-export MATHLIB=DIR` | The [differential test](#differential-test) on mutated `lean4export` files | A built Mathlib v4.35.0 checkout |
| `make benchmark MATHLIB=DIR` | The older benchmark of the `.proof` format: 181 theorems | A built Mathlib v4.35.0 checkout |
| `make differential-lean` | The parts of the differential test of the `.proof` format that need no Mathlib | Lean 4.35.0 through `elan`, Python 3 |
| `make differential MATHLIB=DIR` | The whole differential test of the `.proof` format | A built Mathlib v4.35.0 checkout |

## Project layout

Löb is one Blood package. `blood run -- check FILE.lean` runs the default
entry, and `make build` writes a standalone binary to `.build/loeb`.

| Path | Responsibility |
| --- | --- |
| `main.blood` | Command line, files and exit status |
| `kernel/` | Terms, universe levels, type checking, conversion, inductive types, quotients, literals and the admission of declarations |
| `frontend/` | The small source language for one theorem: its parser, term elaborator and tactics |
| `elab/` | `loeb check`: the parser of Lean source, the elaborator of terms, commands and tactics, the reader of `.olean` files, and the bridge that gives every declaration to the kernel |
| `runtime/` | Runs the tactics that are written in Lean from their compiled code |
| `replay/` | Gives the declarations of compiled modules to the kernel again |
| `audit/` | Standard Lean exports, interpretation checks, structural comparison, kernel replay and reports |
| `interchange/` | What Lean exported: `lean4export` files, and the `.proof` formats for single terms and dependency bundles |
| `examples/` | Lean files that both Lean and Löb check, and a Blood demo |
| `reference/` | Lean exporters, proof and export fixtures and comparisons with Lean |
| `bench/` | The Mathlib benchmarks, the differential tests, the oracles that put questions to Lean's kernel and a [comparison with Lean](bench/lean/compare.py) of checking time and proof size |
| `site/`, `tools/site/` | The website, and scripts that write its benchmark section, draw its share image and test it |

The layout follows [Blood's style guide](https://github.com/anomalyco/blood/blob/v0.0.28/docs/style.md)
and its first-party apps: the manifest and `main.blood` are in the package
root, folders group one concern and share `namespace loeb`, and tests are in
`*_tests.blood` files next to the code. The kernel decides proof acceptance. The
manifest limits the program to its arguments, files and the terminal.

## Kernel

Parsers, tactics and importers build terms. Only a kernel check of the actual
proof can report an accepted replay. Semantic findings have a separate path.

1. **Terms and universes.** [`Expr`](kernel/expr.blood) has sorts, bound
   variables (de Bruijn), free variables, constants with universe levels,
   applications, lambdas, dependent products, typed lets, projections, and
   `Nat` and string literals. Terms that the kernel builds are stored once,
   so it compares them by id. [levels.blood](kernel/levels.blood) is a port of
   `level.cpp` from Lean's kernel. It compares normal forms as Lean does, so
   some levels that are equal for all values are not equal for the kernel.
2. **Type checking and conversion.** [check.blood](kernel/check.blood),
   [reduce.blood](kernel/reduce.blood), [iota.blood](kernel/iota.blood) and
   [conversion.blood](kernel/conversion.blood) are a port of
   `type_checker.cpp`, function by function and in the same order of tests,
   because the order decides some verdicts. A binder is entered with a fresh
   free variable. Conversion unfolds definitions lazily: reducibility hints
   choose the side that unfolds, and theorems unfold like definitions. It
   knows projections, η for functions and for structures, unit-like types,
   proof irrelevance and the K rule. Results are cached for one declaration.
3. **Inductive types.** [inductive.blood](kernel/inductive.blood) and the
   files next to it are a port of `inductive.cpp`. `Kernel.begin_inductive`
   checks the types of a block and `Kernel.finish_inductive` checks the
   constructors: parameters, universes and strict positivity. The kernel then
   generates the recursors and their rules, decides whether a proposition
   eliminates into types, and rewrites nested occurrences into a mutual block
   and back.
4. **Literals and quotients.** A `Nat` literal is a number of any size
   ([bignum.blood](kernel/bignum.blood)). [literal.blood](kernel/literal.blood)
   computes `Nat.add`, `Nat.mul`, `Nat.pow` and the other operations that
   Lean's kernel computes, on literals. [quot.blood](kernel/quot.blood)
   declares `Quot` with its three constants and their reduction rule, after it
   checked the form of `Eq`.
5. **Declarations.** `Kernel.add_definition`, `add_theorem`, `add_opaque` and
   `add_axiom` check a declaration once for all values of its universe
   parameters, and each use instantiates it. A failed admission leaves the
   kernel as it was. Two files hold the rules that `loeb import` adds for
   files from anyone: [axioms.blood](kernel/axioms.blood) admits the three
   standard axioms with Lean's statements and nothing else, and
   [pins.blood](kernel/pins.blood) computes the SHA-256 digest of a
   declaration with everything it depends on, to compare it with Lean's own.
6. **The 37 constants of the `.proof` format.**
   [builtin.blood](kernel/builtin.blood) declares `Eq`, `And`, `Or`, `Iff`,
   `Exists`, `True`, `False`, `Nat`, `Bool` and `List` as the inductive types
   they are in Lean, through the same check as any other type. A `.proof`
   file cannot supply or replace them.

## Lean source

`loeb check FILE.lean` elaborates a Lean 4 file and gives every declaration
to the kernel. It reads the imports of the file as the `.olean` files that
Lean 4.35.0 (`.olean` v2) or 4.37.1 (`.olean` v4) compiled, so it needs the
project's toolchain through `elan`, and for a project its built packages. `loeb check DIR` checks a folder or a Lake project.
Löb reads `lakefile.toml` and can extract static package and library settings
from `lakefile.lean` without running it. Use `-D NAME=VALUE` for options that
need to be supplied manually. `--search DIR` adds a folder of compiled modules.

```sh
loeb check examples/Tactic.lean
loeb check examples/project -j 1
```

It prints `checked: FILE` and exits with 0 only when every command of the
file elaborated and the kernel accepted every declaration. The output names
each axiom beyond Lean's three and counts the imported proofs that were not
checked again; `--deep` checks them, and `--pure` (or `LOEB_WORKER=0`) forces
the pure-Blood VM instead of the optional native Lean tactic worker. A file
that needs a feature Löb does not have yet ends with `not supported yet` and
exit status 3.

Highlights of version 0.4.0:

- **Multi-file checks.** With `-j 1`, files in the same project share imported
  modules in memory. Löb can pass newly checked modules to later files without
  rebuilding the project first. See [project mode](elab/project_mode.md).
- **Tactics and elaboration.** Löb now handles more uses of `omega`, `simp`
  and `norm_cast`, and can run `ring_nf`, `gcongr` and `convert` natively
  in supported proofs. It also handles `dsimp%` and more type class searches.
- **Safety and resource limits.** The [kernel](kernel/fuel.blood) accounts for
  storage and work as well as steps. The elaborator limits its arena growth.
  Löb can check supported `unsafe` and `partial` declarations while keeping
  their implementations out of safe proofs. See [Limits](#limits).

These measurements predate 0.4.0. They compare the name, type and value of
every declaration that Lean 4.35.0 creates for a file:

| Sample | Matched | Complete files | Wrong types |
| --- | --- | --- | --- |
| Six core and Mathlib files (`Init.Prelude`, `Init.Core`, four Mathlib modules) | **5,020 of 5,020** | 6 of 6 | 0 |
| Guided 80-file library sample (`463c3078`) | 6,776 of 6,979 (97.1%) | 40 of 80 | 0 |
| Fresh 400-file random library sample (`463c3078`) | 20,992 of 27,244 (77.1%, 95% CI 71.2%–82.2%) | 139 of 400 (22 empty excluded) | 40 in 9 files |

The earlier 8-tactic benchmark from v0.2.0 (`f6e930a7` + `elab/native-arith`,
1,600 kernel-checked theorems with 0 VM startups) measured total CPU of
**41.95 s vs Lean 62.35 s (1.49× faster overall)** and average peak RAM of
**1,464 MB vs 1,670 MB (−12.3%)**:

| Tactic (200 theorems each) | Löb CPU / RAM | Lean CPU / RAM | Ratio |
| --- | --- | --- | --- |
| `bound` | 3.08 s / 1,356 MB | 10.55 s / 1,824 MB | 3.43× CPU, −26% RAM |
| `nlinarith` | 7.23 s / 1,812 MB | 14.88 s / 1,884 MB | 2.06× CPU, −4% RAM |
| `omega` | 1.57 s / 362 MB | 3.21 s / 532 MB | 2.04× CPU, −32% RAM |
| `linarith` | 6.10 s / 1,692 MB | 10.13 s / 1,875 MB | 1.66× CPU, −10% RAM |
| `norm_num` | 3.15 s / 1,440 MB | 4.12 s / 1,752 MB | 1.31× CPU, −18% RAM |
| `positivity` | 5.20 s / 1,521 MB | 6.18 s / 1,820 MB | 1.19× CPU, −16% RAM |
| `ring` | 6.58 s / 1,643 MB | 6.19 s / 1,814 MB | 0.94× CPU, −9% RAM |
| `field_simp` | 9.04 s / 1,885 MB | 7.09 s / 1,849 MB | 0.78× CPU, +2% RAM |

What is not there yet:

- Where Löb does not follow Lean yet, it refuses a file that Lean accepts. In
  a few places, such as the visibility rules of modules, it accepts a file
  that Lean refuses. The kernel checks every declaration in both cases.
- In a small fraction of files, Löb can still produce another declaration type
  than Lean does.
- Some tactics run compiled Lean code in the Blood VM or an optional local
  worker. The kernel checks returned proof terms, but this does not make it
  safe to check projects you do not trust.

Lean checks every `.lean` file in [examples](examples) as part of `make verify`.

### The small source language

The package also has a small language for one theorem, with a stated
proposition and a term or a `by` script. It needs no Lean toolchain. It was
`check` up to release 0.1.1; in version 0.2.0 it is the function
`loeb.check_source`, which the tests of the kernel and the
[demo](examples/demo.blood) use. For example:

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
constants that are not primitives. The format has no inductive declarations
of its own: use a `lean4export` file for those. The kernel checks a
declaration once for all values of its universe parameters. A failed import
installs nothing. The older [single-term format](reference/Export.lean) remains for
terms without constants.

## Mathlib benchmark

`make benchmark-export MATHLIB=DIR` takes the public theorems of 12 built
modules of Mathlib v4.35.0. For each theorem,
[Closures.lean](bench/export/Closures.lean) writes a `lean4export` file with
the theorem and every declaration it depends on, down to the axioms and the
inductive types of Lean core. `loeb import` checks each file in a fresh
kernel. [Replay.lean](bench/export/Replay.lean) gives the same file to the
kernel of Lean 4.35.0. The list of modules is in
[benchmark.py](bench/mathlib/benchmark.py).

| Result | Theorems |
| --- | --- |
| Scanned | 1,139 |
| Written by `lean4export` and accepted by Lean's kernel | 1,139 |
| Accepted by Löb | 1,139 |
| Rejected by Löb | 0 |
| Crashes and timeouts | 0 |

The 1,139 files hold 182,212 declarations in 572 MB. 631 of them declare
axioms, and only `propext`, `Classical.choice` and `Quot.sound`. In one run
on a busy machine, Löb took 75 ms for a file on average and 3.2 s at most,
with at most 80 MB of memory.

The same command checks the closures of 189 declarations of Lean core, chosen
to cover the rules of the kernel: structures and projections, `Decidable`
instances, `Nat` and string literals, quotients, well-founded recursion,
mutual and nested inductive types and universe polymorphism
([core.txt](bench/export/core.txt)). Löb accepts all 189, which hold 28,429
declarations.

These numbers are for 12 modules of basic logic, functions, `Nat`, `Bool` and
`List`. They are not an estimate for all of Mathlib.

`make benchmark MATHLIB=DIR` is the older benchmark of the `.proof` format.
Its exporter cannot write inductive declarations, so it writes 181 of the
1,139 theorems. The kernel accepts those 181.

## Differential test

Both tests give the same input to Löb and to the kernel of Lean 4.35.0 and
compare the two verdicts. A test fails when one verdict is different, in
either direction.

### Exports

`make differential-export MATHLIB=DIR` mutates the files of the two corpora
of the [Mathlib benchmark](#mathlib-benchmark). [fuzz.py](bench/export/fuzz.py)
changes one thing in a file: a variable index, the two sides of an
application, the name or the universe levels of a constant, a sort, `lam` and
`forallE`, a projection, a `Nat` literal, the hint of a definition, a theorem
and a definition, the place of a declaration, or a part of an `inductive`
line (the counts, a constructor type, the order of constructors, a recursor
rule, the K flag). Every mutant is still a file of the format.

Results for seed 1, with 20 mutants for each file:

| Corpus | Mutants | Accepted by both | Rejected by both | Refused by Löb's stricter rules only | Different verdict | Crashes |
| --- | --- | --- | --- | --- | --- | --- |
| Lean core, 189 files | 3,754 | 205 | 3,535 | 14 | 0 | 0 |
| Mathlib, 1,139 files | 22,780 | 1,386 | 21,377 | 17 | 0 | 0 |

The 31 are mutants that Lean's kernel accepts and that Löb refuses by a rule
of its own (see [Limits](#limits)): 30 change a universe level or a numeral
inside `Nat`, `Nat.div`, `Bool`, `List`, `Char` or `String`, or inside what
they depend on (mostly `String.utf8EncodeChar` and `Nat.isValidChar`), and one
changes the axiom `Classical.choice`. They are not counted as different verdicts.

[oracle.py](bench/inductive/oracle.py) asks Lean's kernel about 133
hand-written inductive declarations, 46 of which it rejects. Löb gives the
same verdict on each, the same recursor types and the same rules.
`make verify-export` checks this.

### The `.proof` format

`make differential MATHLIB=DIR` gives the same proof bundles to both kernels.
[Replay.lean](bench/differential/Replay.lean) adds each declaration of a
bundle through Lean's kernel API, without the elaborator. It has three parts:

1. **Universe levels.** [levels.py](bench/differential/levels.py) generates
   proofs that use levels in every place where the kernel looks at them, and
   typed terms whose `let` variables must unfold.
2. **Primitives.** [Primitives.lean](bench/differential/Primitives.lean) has
   173 definitions and theorems that use all 37 primitives.
3. **Mathlib.** The 181 theorems of the older benchmark of the `.proof`
   format.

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
source found. `make verify` checks them. Löb gives Lean's verdict on all 160.

## Limits

`loeb import` is stricter than Lean's kernel in four places, on purpose:

- **Axioms.** It admits `propext`, `Classical.choice` and `Quot.sound` with
  Lean's statements, and no other axiom. Lean's kernel admits every
  well-typed axiom.
- **Names that the kernel knows.** Lean's kernel finds 32 constants by
  name, such as `Nat`, `Nat.add`, `String` and `outParam`, to compute with
  them or to read them as type annotations. Löb compares what a file
  declares under these names with Lean 4.35.0 and 4.37.1, and refuses a file
  with a difference. The kernel itself also refuses an inductive type named
  `outParam`, `semiOutParam`, `optParam` or `autoParam`.
- **Unsafe and partial declarations** are refused.
- **`mdata`.** Files written with `--export-mdata` are refused. Lean's kernel
  does not ignore `mdata` inside an inductive declaration, and Löb's terms
  have no such node.

Other limits:

- Each declaration has a budget of 6,000,000, whatever command checks it: one
  for each step of the type checker and one for each new term. `OutOfFuel`
  means the check is not complete. It does not mean the proof is wrong.
- A file from anyone must end with an answer and not with a crash
  ([#15](https://github.com/junhoyeo/loeb/issues/15)). The reader refuses a
  name longer than 4,096 bytes, a universe level with more than 4,096 nodes,
  a term higher than 20,000 and a numeral with more than 65,536 digits. The
  type checker nests at most 10,000 calls. Arithmetic on literals pays for
  the size of its numbers, so `2 ^ 1000000` is not computed. Lean has none
  of these limits. `make hostile` exercises both the reader and the elaborator.
- The kernel also budgets 1,250,000,000 bytes of storage per admission or
  query. By default, the elaborator limits estimated arena growth to 1,024 MiB
  per file and 1,536 MiB total. These are not limits on total process memory.
  Memory still grows with the input.
- `loeb check` and `loeb-elab` check an object of an imported `.olean` file
  when they read it: its bounds, tag, size, text and backward pointers, but
  not that a pointer leads to the start of an object. Damage in a part that is
  never read is not reported. `loeb check --deep` checks every object of every
  imported file, and `loeb-replay-olean` checks the whole file first.
- `loeb check` neither compares nor checks the compiled code of imports, the
  `.ir` and `.ir.sig` files. Tactics run from it, so damaged code can make a
  valid proof fail. It cannot make a wrong proof pass: the kernel checks the
  finished terms, whatever produced them.
- Unlike `loeb import`, `loeb check` can admit supported `unsafe` and
  `partial` definitions, including mutual blocks. Safe proofs cannot use
  their unsafe or partial implementations. The opaque interface of a
  `partial` function remains available. The compiler-only `._unsafe_rec`
  copy does not go to the kernel.
- For `loeb check`, a name inside an imported module means what that module
  could see. When several modules below it declare that name and they are not
  the same theorem, the file ends with `not supported yet` and exit status 3.
- Different modules can prove a theorem of the same name. When a file sees
  several of them, `loeb check` names the axioms of all and `--deep` checks all.
- A compiled tactic such as `omega` runs Lean's own code, from `.ir` files that
  are checked in the same way, object by object when they are read. The state of that
  code after Lean's initializers is kept in `$XDG_CACHE_HOME/loeb`, or
  `~/.cache/loeb`, and only in a folder that no other user can open. Löb uses
  the file when the program, each module file of Lean that the state comes
  from and its search order are the same: it compares size, times, inode and
  device, and the contents where those differ. So it does not see a change
  that keeps all of them. Whoever can write to that folder can make a tactic
  fail or give another term, but the kernel checks every term that a tactic
  gives, with or without the file. The folder holds at most 200 MB: a new
  file replaces those of programs that are gone, then the oldest. Delete it
  at any time.
- Lean's code of a tactic can read files, environment variables, the clock and
  random bytes, but it cannot change files, processes or the environment: such
  a call gives the tactic an error. The only files that it writes are the
  module files that Löb itself saves. What a tactic prints goes to stderr, after
  `printed by a tactic:`. A tactic that adds an axiom is not supported, also
  when nothing uses the axiom.
- Without `--deep`, both `module` and non-`module` files trust imported safe
  `.Theorem`/`.Opaque` bodies by type while `axiom_report` scans `.olean`
  pointer-graph dependencies directly on clean theorems (falling back to full
  reverse-edge traversal if any non-standard axiom or `sorryAx` is reachable).
  `loeb check --deep` rechecks every imported proof body.
- When built locally via `sh runtime/live/bundle.sh`, `runtime/compiled/loeb-worker`
  (and `runtime/compiled/v4.37.1/loeb-worker` for 4.37.1) runs compiled tactics
  in a separate Lean process. It uses `/usr/bin/sandbox-exec` on macOS or
  `/usr/bin/bwrap` on Linux when available. Without the platform helper, the
  worker runs without that sandbox. Pass `--pure` or set `LOEB_WORKER=0` to
  force the pure-Blood VM. Prebuilt release tarballs omit `loeb-worker` because
  it dynamically links a machine-specific Lean `leanshared` rpath.
- The Lean side of compiled tactics is in `runtime/compiled`. The program looks
  for it in `LOEB_RUNTIME_DIR` if that is set, then beside the program, then
  beside the folder of the program. It never looks in the current folder, which
  can belong to the project that is checked.
- Lean's kernel keeps a universe level as it is when an instantiation puts the
  same object back into it. Löb has no such object identity and always
  simplifies. A proof whose verdict depends on this can differ.
- `Kernel.infer` on a `Nat` or string literal fails when `Nat` or `String` is
  not declared. Lean's kernel answers with the constant. No checked
  declaration is affected.
- Term, level and declaration IDs are `u64` values of one `Kernel`. Do not mix
  them between kernels.

## Labs, grants & sponsorship

Löb is built independently. If your team uses Lean 4 for AI math or formal verification, I am open to research grants, lab sponsorships, and focused engineering engagements:

- **RL-scale verification:** cutting cold-start latency, peak RAM, and tactic CPU on large Lean 4.35 / 4.37.1 proof-search loops, or prioritizing specific Mathlib modules and native Blood tactics.
- **Semantic spec auditing:** custom `loeb audit` (`--against`) pipelines, axiom policies, and literal/operator integrity checks for benchmarks and AI-generated proof submissions.
- **Sponsorship & grants:** support ongoing Lean 4 compatibility via [GitHub Sponsors](https://github.com/sponsors/junhoyeo) or reach out directly at [`i@junho.io`](mailto:i@junho.io).

## License

Löb is licensed under the [Apache License 2.0](LICENSE). [NOTICE](NOTICE)
lists the material from other projects in this repository.

Löb is an independent project. It is not affiliated with the developers of
Lean or of Blood, and they do not endorse it.
