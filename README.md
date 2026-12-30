# Blean

Blean is an experimental Lean-style dependent type kernel written in
[Anomaly Blood](https://github.com/anomalyco/blood). It checks terms built
in memory. It does **not** read `.lean` files or verify Lean exports.

## Run

Use [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28),
pinned in `package.blood`. If you use the Blood launcher, run
`blood toolchain install 0.0.28` first. No package dependencies are needed.

```sh
blood check
blood test --engine vm
blood test --engine native
blood lint
blood run blean.demo.main
```

The [demo](demo.blood) constructs the proposition `∀ P : Prop, P → P`.
It checks `fun (P : Prop) (p : P) => p` and requires the checker to reject
`fun (P : Prop) (p : P) => P` with `TypeMismatch`. In the second term the
body is a proposition of type `Prop`, not a proof of `P`.

[Lean reference cases](reference/Kernel.lean) can be run separately with
`elan run leanprover/lean4:v4.35.0 lean reference/Kernel.lean`. These are
handwritten comparisons, not a Lean import pipeline or a soundness proof.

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

## API and limits

`Kernel.new(budget)` starts an empty environment with universe zero at ID 0.
Use `parameter`, `successor`, `maximum` and `imaximum` to create levels, and
`term` to append expressions. Only previously allocated children are valid.
Term, level and declaration IDs are local to one kernel. They are all `u64`;
do not mix them. `expr` inspects an expression. `define` returns a **term**
ID for the new constant. Failed checks do not install declarations.

Each top-level query resets its budget. Inference, conversion and weak-head
reduction consume fuel; `OutOfFuel` is an inconclusive error, not inequality.
The demo uses 10,000 steps. The arena retains intermediate terms. Fuel does
not bound allocation, recursion depth, universe comparison or substitution.
Use small, trusted inputs. This is not a production proof checker.

Universe parameters are symbolic within a kernel, not declarations with
per-use universe instantiation. Equality of unresolved symbolic `imax`
expressions is conservative and can miss equivalent levels. No inductives,
recursors, ι reduction, quotients, structures, parser, elaborator, tactics or
Mathlib support yet.
