# Genuine Mathlib theorems in the Blean core fragment

These three Mathlib theorems have a type and a value that use only what Blean's kernel
has: sorts, de Bruijn variables, lambda, pi, let and application. No constants,
so nothing needs unfolding (not even `id`). They are exported from the real
declarations that Lean loads from the Mathlib `.olean` files; nothing is restated.

Provenance: `leanprover-community/mathlib4`, tag `v4.35.0`, commit
`56a005855ea17e0b0958f73ec801ae140b0a1679`, Lean 4.35.0. None of the three
depends on an axiom (`collectAxioms` is empty, checked by `Mathlib.lean`).

| Declaration | Source (pinned commit) | Type | Universe parameters | Program |
| --- | --- | --- | --- | --- |
| `Mathlib.Tactic.GCongr.imp_mono` | `Mathlib/Tactic/GCongr.lean:22-24` | `∀ {a b c d : Prop}, (c → a) → (c → b → d) → (a → b) → c → d` | none | 69 lines |
| `BAll.imp_left` | `Mathlib/Basic/Logic/Basic.lean:837-838` | `∀ {α : Sort u} {r p q : α → Prop}, (∀ x, p x → q x) → (∀ x, q x → r x) → ∀ x, p x → r x` | `u` | 103 lines |
| `BAll.imp_right` | `Mathlib/Basic/Logic/Basic.lean:831-832` | `∀ {α : Sort u} {p : α → Prop} {P Q : ∀ x, p x → Prop}, (∀ x h, P x h → Q x h) → (∀ x h, P x h) → ∀ x h, Q x h` | `u` | 143 lines |

`BAll.imp_left` composes three proposition-valued functions on `α`.
`BAll.imp_right` is the more dependent one: `P` and `Q` are families of
propositions over a proof `h : p x`.

## Reproduce

For the committed streams, `make test` needs only Blood. To regenerate them
from the original declarations, use Lean 4.35.0 and an existing checkout of
[mathlib4 at the pinned commit](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679).
The checkout must have built `Mathlib.Basic.Logic.Basic` and
`Mathlib.Tactic.GCongr` and their dependencies. The optional target also
requires Python 3, Git and `elan`:

```sh
make verify-mathlib MATHLIB=/path/to/.lake/packages/mathlib
```

The target checks the checkout revision. The Python helper assembles the
Lean imports, exporter and [test cases](Mathlib.lean), using the existing Lake
build paths. Lean checks the defining modules and axiom dependencies, then
exports the three proof terms. The target compares their concatenated output
byte for byte with the fixtures and imports each fixture using the native CLI.
No download or Mathlib rebuild is performed. Use a trusted, clean build since
the Git revision alone cannot authenticate compiled `.olean` files.

Two negative controls, `Mathlib.Tactic.GCongr.and_mono` and `bex_def`, must
fail export specifically because their terms reference unsupported constants.
This is a compatibility sample, not an estimate of Mathlib coverage.
