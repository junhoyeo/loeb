# Löb proof interchange

Löb imports already elaborated terms, not tactic scripts. The first line
selects a version. Source files remain `.lean`; `.proof` is a transport
format for tests and comparisons with Lean, not a programming language.

## Version 2: dependency bundles

Append `#loeb_bundle MyNamespace.result` to a file containing the
[Lean exporter](Bundle.lean) and the declarations. The exporter writes
earlier dependencies first and the requested declaration last. Example:

```text
loeb 2
def My.prop 0
zero
succ
sort
zero
sort
end
def My.alias 0
zero
succ
sort
const My.prop 0
end
```

Each `def NAME K` or `theorem NAME K` block has a fresh name, an unsigned
universe parameter count and a postfix program. `end` must find exactly the
type and value on the stack, in that order. The type of a theorem must also
be a proposition: its sort is zero for all values of the parameters. Definitions are transparent and theorems are opaque. Names can
contain Unicode but cannot contain whitespace.

`param N` (`0 ≤ N < K`) is the universe parameter of the **current block** whose
name has rank N in the order of `name::cmp` in Lean's kernel. Names compare
component by component from the root. A numeric component is less than a string,
numbers compare by value, strings by their UTF-8 bytes, and a proper prefix is
less. The order matters, because Lean sorts parameters by name when it
normalizes a level, and the result can depend on it.

The v1 instructions below are available, plus `const NAME K`. Push the K
universe levels **before** this instruction. The level for `param 0` of the
named block comes first and the last one is on top. For a primitive, the order
is that of the universe parameters in Lean's declaration. The importer consumes them and pushes a term. Term arguments are separate
`app` instructions. The name must be an earlier declaration or a recognized
[kernel primitive](../kernel/builtin.blood) and the arity must match exactly.
There is no opcode to add axioms or arbitrary computation rules. The kernel has
rules of its own for some constants, such as `Nat.add`, and these hold only for
Lean's own declarations. A bundle may declare such a name only as Lean does;
anything else fails with `Error.PrimitiveMismatch`.

The kernel checks each declaration once, at symbolic levels. A reference
instantiates the type and the value and does not check them again, as in Lean.
The format has no reducibility hints: every definition counts as `abbrev`.
A failed bundle rolls back the declarations, instances,
primitives, terms and universe levels it allocated. The CLI starts with an
empty environment; the library can load multiple bundles in one kernel.
Repeated names, forward references and cycles are rejected. The name does not
authenticate a theorem: check the returned term against the intended statement.

The exporter follows every constant a declaration mentions and prints nothing
unless the whole closure can be exported. It refuses axioms (including
`sorry`), inductive types that are not kernel primitives, quotients, raw
structure projections, string literals and `Nat` literals above 256. Smaller
`Nat` literals become `Nat.succ` applications.

Limits: 2 MiB per bundle, 256 blocks, 32 universe parameters per block, 512
input tree levels, 4,096 instructions per block and 65,536 in total.
These limits are for small trusted proof streams, not a sandbox for arbitrary
input.

## Version 1: a single closed declaration

The Lean command `#loeb_export Name` serializes one declaration. Importing
this format is different from parsing a source file. The header contains
`loeb 1` and then `name IDENT` on separate lines. Instructions follow, one
per line, in postfix order on an initially empty typed stack. The leftmost
input below was pushed first. `L` denotes a level, `E` an expression.

| Instruction | Inputs | Output |
| --- | --- | --- |
| `zero`, `param N` | | `L` |
| `succ` | `L` | `L` |
| `max`, `imax` | `L L` | `L` |
| `sort` | `L` | `E` |
| `var N` | | `E` |
| `app` | function, argument | `E` |
| `lam`, `pi` | domain, body | `E` |
| `let` | type, value, body | `E` |
| `end` | exactly type, value | checked declaration |

Names are dot-separated ASCII identifiers (`[A-Za-z_][A-Za-z0-9_]*`).
The prototype importer accepts up to 1,024 opcodes and 65,536 bytes per file.
Use one space before an operand and no blank lines or comments.
`N` is an unsigned decimal integer without leading zeros: the rank of a universe
parameter as in version 2 (at most 32 parameters) or a de Bruijn index (0 is the
nearest binder). The stack contains no pointers or environment IDs.
For example, this file checks `Prop : Type`:

```text
loeb 1
name propExample
zero
succ
sort
zero
sort
end
```

The v1 exporter targets closed, constant-free terms. It does not transport a
Lean environment, axioms, inductive declarations, or dependencies. The name
is descriptive only. To authenticate a particular statement compare the
inferred type against the expected statement, not the file name or label.
