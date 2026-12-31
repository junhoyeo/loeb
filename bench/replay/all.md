# All modules of Lean 4.35.0 and Mathlib

Status: the run is not finished; its table goes here. See `all_run.py` for how it works.

## Not checked: unsafe and partial declarations

The 11,595 modules have 828,186 declarations. The run checks at most 822,763 of them. It counts
the other 5,423 and leaves them out:

| | Declarations | Partial | Unsafe |
| --- | ---: | ---: | ---: |
| Lean (2,546 modules) | 219,486 | 3,128 | 580 |
| Mathlib and packages (9,049 modules) | 608,700 | 1,468 | 247 |
| Total | 828,186 | 4,596 | 827 |

Lean's kernel type-checks them when a file is compiled (`environment.cpp`, v4.35.0), so this is
an open item. `leanchecker` skips them too (`Lean/Replay.lean`), so it is no reference for them.
All partial ones are definitions, 4,538 of them `_unsafe_rec`. The unsafe ones are 765
definitions, 16 opaque declarations, 8 axioms, and 8 inductive types with 11 constructors and
19 recursors.

The reader is not what is missing: it decodes these declarations with their safety
(`module_safety` in `elab/module_const.blood`). `Bridge.admit`, `command_admit_tree` and
`replay/graph.blood` then refuse or skip them, because the kernel has no rule for them:

| What the kernel needs | Lean | Declarations that need it |
| --- | --- | ---: |
| The body is checked when the header is already in the environment, for one definition or for a block | `add_definition` for unsafe ones, `add_mutual` | 4,645 (4,596 partial, 49 unsafe), 832 of them in blocks with several members |
| A safety for each declaration and for the check: a safe declaration must not use an unsafe or partial one, a partial one must not use an unsafe one | `infer_constant` | all; 770 definitions mention another unsafe or partial declaration |
| Unsafe inductive types, without the check of positivity | `add_inductive`, `m_is_unsafe` | 38 (8 types, 11 constructors, 19 recursors) |

Only 40 need nothing but the mark (16 definitions, 16 opaque declarations and 8 axioms). The mark must come first: without
the second rule, a definition that uses itself proves `False` as soon as a safe declaration can use it.

```sh
python3 bench/replay/all_run.py .build/data/plan.json --files > .build/data/files.txt
lean --run bench/replay/all_unsafe.lean .build/data/files.txt > .build/data/unsafe.jsonl
```
