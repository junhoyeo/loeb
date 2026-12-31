# Lean literal and quotient fixtures

Use Lean v4.35.0 and `lean4export` 3.1.0. From the repository root:

```sh
make build
python3 bench/literals/replay.py /path/to/lean4export .build/loeb
```

`LiteralRules.lean` contains 33 theorems covering the kernel's Nat primitives,
Nat successor offset conversion, Nat and String constructor views, quotient
elimination, and the three standard axioms. The script first checks them in
Lean, then exports their combined closure and expects Löb to accept it.

For the three negative cases, the script exports individual theorem closures
and changes only the right operand in each theorem's equality type. It leaves
the proof term and all dependencies untouched. A passing replay must reject
all three with `Error.TypeMismatch`:

| Declaration | Incorrect right operand |
| --- | --- |
| `LoebLiterals.natAdd` | `18446744078004518943` |
| `LoebLiterals.stringConstructor` | `"Bé🙂"` |
| `LoebLiterals.quotLift` | `436` |

`BigNatOracle.lean` generates a separate Blood unit test table. Its seed is
`20261231`. The table contains 28 arithmetic cases and a 1,025-digit decimal
conversion test. The generator header gives the command to regenerate it.
