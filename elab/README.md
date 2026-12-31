# Löb's elaborator

`elab/` turns Lean 4 source into terms that the kernel checks, without Lean. It is in development
([#13](https://github.com/junhoyeo/loeb/issues/13)). `loeb check FILE.lean` uses it. `frontend/` is the
older reader for one theorem per file, which no command uses any more.

`loeb check` names every axiom below the file that is not `propext`, `Classical.choice` or
`Quot.sound`, with the declarations that use it, and `sorryAx` is an error. The proofs behind a
`module` import are read for this, but not checked: the output counts them, and `--deep` checks them.
Exit status: 0 checked, 1 refused, 3 not supported yet.

The reference is Lean 4.35.0: the same source must give the same declarations. Nothing here is
trusted. The code is in the namespace `loeb.elab`, so it can use only the public API of the kernel,
and only `bridge.blood` does.

| File | Content | Lean |
| --- | --- | --- |
| `name.blood`, `term.blood` | Interned names, levels and terms; substitution | `Name`, `Level`, `Expr` |
| `state.blood` | Syntax trees, local contexts, metavariables, the environment, `State` | `Syntax`, `LocalContext`, `MetavarContext`, `Environment` |
| `parser*.blood` | Tokens, the extensible parser, notations and macros | `Lean.Parser`, `Lean.Elab.Syntax` |
| `meta*.blood` | Metavariables, type inference, reduction, unification | `Lean.Meta` |
| `instances*.blood` | Type class resolution | `SynthInstance` |
| `term_elab*.blood` | Terms, implicit arguments, binders, coercions | `Lean.Elab.Term` |
| `match*.blood` | Pattern matching, recursion | `Lean.Meta.Match`, `Lean.Elab.PreDefinition` |
| `inductive*.blood` | `inductive`, `structure` and `class` | `Lean.Elab.Inductive`, `Lean.Elab.Structure` |
| `tactic*.blood` | Tactics | `Lean.Elab.Tactic` |
| `scope*.blood`, `command*.blood` | Commands, namespaces, sections, declarations | `Lean.Elab.Command` |
| `module*.blood` | Imports: `.olean` files | `Lean.importModules` |
| `bridge*.blood` | Terms for the kernel | |
| `syntax_dump.blood` | Read the syntax trees of Lean's own parser, for tests | |

Names, levels, terms, syntax nodes, free variables and metavariables are `u64` ids in the arenas of
one `State`. Equal names, levels and terms have equal ids. A syntax tree has the node kinds and the
child layout of Lean's parser, so `bench/elab/DumpSyntax.lean` shows what an elaborator receives.
A feature that is missing fails with `ElabError.Unsupported` and its name.
