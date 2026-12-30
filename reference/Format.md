# Blean interchange v1

The Lean command `#blean_export Name` serializes one declaration. Importing
this format is different from parsing a source file. The header contains
`blean 1` and then `name IDENT` on separate lines. Instructions follow, one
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
`N` is an unsigned decimal integer without leading zeros: a parameter ordinal or a de Bruijn index
(0 is the nearest binder). The stack contains no pointers or environment IDs.
For example, this file checks `Prop : Type`:

```text
blean 1
name propExample
zero
succ
sort
zero
sort
end
```

The exporter targets closed, constant-free terms. It does not transport a
Lean environment, axioms, inductive declarations, or dependencies. The name
is descriptive only. To authenticate a particular statement compare the
inferred type against the expected statement, not the file name or label.
