# Universe level cases

Small proof bundles that record how the kernel of Lean 4.35.0 treats universe
levels, and what Löb did at commit 71dc46f. `cases.json` has one object for each
bundle:

| Key | Meaning |
| --- | --- |
| `file` | the bundle, in format v2 |
| `lean` | the verdict of the real kernel, `accepted` or `rejected` |
| `lean_message` | the text of the kernel exception, cut at 500 characters |
| `loeb_at_71dc46f` | the verdict of `.build/loeb import` at that commit |
| `what` | what the bundle tests |

Löb is correct when its verdict equals `lean` for every bundle.

160 bundles: 80 accepted by both, 34 rejected by both, 33 accepted by Löb only,
13 accepted by Lean only. No bundle crashed Löb.

`Replay.lean` answers `malformed`, not `rejected`, for the ten bundles
`count-*` and `param-undeclared-*`: it tests the number of levels and the range
of a parameter itself, before the kernel sees the declaration. Their
`lean_message` comes from the real kernel through a copy of `Replay.lean`
without these two tests. A script that compares verdicts must count `malformed`
as `rejected`.

`param N` is the rank of the parameter name in the order of Lean's `name::cmp`.
No block has more than four parameters, so `u0` to `u3` have that order.

## Behaviours

Lean files are in `src/kernel` at tag v4.35.0. "Löb" is commit 71dc46f.
**A** marks a difference that lets Löb accept what Lean rejects, **R** one that
lets Löb reject what Lean accepts.

### Levels

| Behaviour | Lean | Löb | Same? | Effect and cases |
| --- | --- | --- | --- | --- |
| Level as written | `level.cpp`: `mk_max_core`, `mk_imax_core` keep the cell | `levels.blood`: `lmax`, `imax` build a normal form at once; `interchange/proof.blood` `step` calls them | different | **A**. The source of most rows below. `sort-imax-one-max` |
| Equality | `is_equivalent`: `==`, or `normalize` on both sides and `==` | `level_eq`: `struct_eq` of the normal forms | different | **A** and **R**. All `sort-*` |
| `imax u 1` and `max u 1` | `normalize` returns `mk_imax(..)`, here `max u 1`, and does not sort it; the normal form of `max u 1` is `max 1 u` | `imax` calls `lmax`, which sorts | different | **A**. `sort-imax-one-max`, `sort-imax-one-max-sorted` |
| `imax 1 u` | `mk_imax`: `is_one(l1)` gives `u` | `imax` tests `is_zero(a)` only and keeps the node | different | **R**. `sort-one-imax-param`, `pi-nat-to-param` |
| `imax 0 u`, `imax u u`, `imax u 0` | `mk_imax` | `imax` | same | `sort-zero-imax-param`, `sort-imax-self`, `sort-imax-zero` |
| `imax a (imax a b)`, `imax a (imax b a)` | `mk_imax` keeps the node | `imax` drops the outer `a` | different | **A**. `sort-imax-imax-collapse`, `sort-imax-imax-inner`, `pi-nested-same-params` |
| `max` up to order, grouping, repetition, offset and numerals | `normalize`: `push_max_args`, `std::sort`, subsumption | `norm_pairs`, `prune` | same | `sort-max-*`, `sort-succ-max`, `sort-numerals` |
| Successor of an `imax` that became a `max` | `normalize` puts `mk_succ` around the result of `mk_imax`, but inside each argument of a `max` | `from_offset`, `norm_pairs` | different | **A**. Lean: `a = b` does not give `a+1 = b+1`. `sort-succ-not-congruent-base` against `sort-succ-not-congruent`, `const-list-succ-lost` |
| `max` with a hidden zero | `max (imax v 0) (imax u 1)` is sorted, `imax u 1` is not | both are one node | different | **A**. `sort-zero-max-imax-one` |
| `imax u (max v w)` and `max (imax u v) (imax u w)`; `max v (imax u v)` and `imax u v` | not proved | not proved | same | equal for all values, rejected by both. `sort-imax-distributes`, `sort-max-imax-absorb` |
| Levels with different values | rejected | rejected | same | `sort-imax-max`, `sort-imax-swap`, `sort-two-imax-param`, `sort-numerals-differ`, `sort-imax-max-right` |
| Order of parameters | `is_norm_lt`: `name::cmp`; the kind order is zero, succ, max, imax, param | `base_lt`: the id | different | **A**. In Lean the verdict depends on the order; in Löb it never does. `order-imax-succ-forward` against `order-imax-succ-backward`, `order-three-flat` against `order-three-rotated` and `order-three-reversed`, `order-four` against `order-four-swapped` |
| `is_prop` | `type_checker::is_prop`: `normalizes_to_zero` | `level_eq(u, 0)` in `convert`, `check(ty, Prop)` in `specialize` | same | both are true exactly when the level is 0 for all values. `prop-*`, `irrel-*` |

### Substitution of parameters

| Behaviour | Lean | Löb | Same? | Effect and cases |
| --- | --- | --- | --- | --- |
| Use of a constant | `instantiate_type_lparams`, `instantiate_value_lparams` (`instantiate.cpp`) on the stored term | `interchange/bundle.blood` `specialize` replays the program | different | see the next rows |
| `max` and `imax` with a parameter | `replace_level_fn`, `update_max`: rebuilt with `mk_max`, `mk_imax` | `step` with `lmax`, `imax` | different | **A** and **R**. `P.{u0, 1}` of `Sort (imax a b)` is `Sort (max u0 1)`, not `Sort (imax u0 1)`. `inst-imax-one-max`, `inst-imax-one-imax`, `inst-one-imax`, `inst-type-only-imax`, `order-instantiate-imax` |
| A definition at its own parameters | rebuilt too, so `P.{u0}` is not equal to its own value `Sort (imax u0 1)` | equal | different | **A**. `inst-own-param-imax`, `inst-own-param-max`. See "Pointer equality" |
| All parameters at once, nested constants too | `instantiate` | `specialize` | same | `inst-max-swap`, `inst-max-self`, `inst-imax-zero`, `inst-nested`, `inst-type-only`, `const-theorem-same` |
| Subterm without parameters | kept | normalized | same verdicts | a level without parameters always normalizes to a numeral. `inst-closed-node` |
| Is an instance checked again? | no | yes, `Kernel.define` for each tuple | different in work, see next row | Lean's equality is not stable under substitution, so a second check with Lean's equality would reject `inst-equality-lost` (unconfirmed). `inst-equality-lost-direct` shows the lost equality |
| Number of tuples | one check for each block | one check for each tuple, bounded by the budget | different | **R**, `OutOfFuel`. `inst-many-tuples`, and `inst-many-tuples-short` below the bound |
| Levels that share subterms | pointers and hashes | arena ids | same | 2^60 nodes as a tree, a few hundred as a graph. A port that walks the tree does not end. `inst-shared-imax`, `inst-shared-max` |
| Wrong number of levels | `infer_constant` | `read_instruction`: `BadLevel` | same | `count-*` |
| Undeclared parameter | `check_level`, `get_undef_param`, also under `imax _ 0` | `read_instruction`: `BadLevel` | same | `param-undeclared-*`. An unused parameter is allowed: `param-unused` |

### Type inference

| Behaviour | Lean (`type_checker.cpp`) | Löb (`kernel/check.blood`) | Same? | Effect and cases |
| --- | --- | --- | --- | --- |
| Type of a sort | `infer_type_core`: `mk_succ` | `infer_core`: `succ` | same | all definitions of a sort |
| Sort of a product | `infer_pi`: `mk_imax` from the innermost binder out | `infer_core` `.Pi`: `imax` | different | **A** and **R**. Lean: `α → Nat` has the sort `max u0 1` and not `imax u0 1`; `Nat → α` has the sort `u0`. `pi-*` |
| `ensure_sort`, `ensure_pi` | `whnf`, then a test of the head | `sort_of`, `whnf_core` | same | the level of the sort is not simplified. `whnf-sort-of-domain` |
| Lambda | `infer_lambda`: the domain must have a sort | `infer_core` `.Lam` | same | every case with a binder |
| Type of a constant | `infer_constant` | `env[id].ty` of the instance | different | the instance has normal levels. **A** and **R**. `const-*` |
| Local definition | `infer_let`: the variable has the *declared* type | `.Let` puts the value into the body first, so the level comes from the type of the *value* | different | **A** today, hidden behind the level equality. Unconfirmed: it stays after a port of `level.cpp` alone, because `mk_imax 0 u` is `u`. `let-declared-sort-lost`, `let-declared-sort-kept` |
| Inference inside conversion | `infer_type`: `infer_only`, arguments are not checked again | `infer_core` checks everything | same verdicts today | Löb's present equality is a congruence, so the second check passes. Unconfirmed: with Lean's equality the second check fails where Lean accepts. `beta-argument-not-rechecked` |

### Conversion

| Behaviour | Lean (`type_checker.cpp`) | Löb (`kernel/conversion.blood`) | Same? | Effect and cases |
| --- | --- | --- | --- | --- |
| Two sorts | `quick_is_def_eq`, `is_def_eq(level, level)` | `convert` `.Sort`: `level_eq` | different | follows the equality. `sort-*`, `order-*` |
| Two constants | same name and `is_def_eq(levels, levels)`, after delta | one id for each class of equal tuples (`same_levels`) | different | **A** and **R**. `const-eq-levels-only` differs in the level of a constant and nowhere else |
| Definition with a parameter that it ignores | delta on both sides | `whnf_core` unfolds both | same | `const-definition-phantom` |
| Same definition on both sides, applied | `lazy_delta_reduction_step`: with a regular hint it compares levels and arguments first and unfolds only if that fails; with an `abbrev` hint it unfolds at once | always unfolds | different | the verdict of Lean depends on the hint, see "Reducibility hints". `delta-levels-first`, `delta-levels-first-same` |
| Proof irrelevance | `is_def_eq_proof_irrel`, before delta | end of `convert`, after the structural tests | same | `irrel-*`, `const-theorem-phantom` |
| Binder under conversion | `is_def_eq_binding` declares the variable with the domain of the *right* side | `binders_equal` and `eta_equal` push the domain of the *left* side | different | unconfirmed. The two domains are equal, but their levels can differ as cells. No bundle found where this changes a verdict |
| Unfolding a theorem | `is_delta`: `constant_info::has_value` is true for a theorem | theorems never unfold | different | **R**. No level is involved. `other-theorem-major`, and `other-definition-major` for the definition |

### Built-in constants

| Behaviour | Lean (`inductive.cpp`, `inductive.h`) | Löb (`kernel/builtin`) | Same? | Effect and cases |
| --- | --- | --- | --- | --- |
| Universe of a recursor | `elim_only_at_universe_zero`, `init_elim_level` | fixed types in `basic_type`, `logic_type`, `eq_type`, `list_type` | same | `Or.rec` and `Exists.rec` go into `Prop` only; the other eight into any sort. `elim-*` |
| A motive in a sort that is zero | `Sort (imax u 0)` is `Prop` by `is_equivalent` | `level_eq` | same | `elim-or-imax-zero`, `elim-exists-max-zero` |
| Order of the levels | `get_rec_lparams`: the motive first | same order | same | `elim-eq-swapped-levels`, `elim-list-swapped-levels` |
| Motive or type at another cell for the same level | `is_def_eq` on the argument type | `check_core` | different | **A** and **R**. `elim-list-motive-*`, `elim-list-type-imax-one`, `k-eq-*`, `k-true-*` |
| Rule of a recursor | `inductive_reduce_rec`: `instantiate_lparams` with the levels of the recursor; the levels of the constructor are not compared | `list_reduce` uses `head` again; `builtin_spine` compares the name | same | `rule-list-cons`, `rule-list-cons-max-swap`. The other `rule-*` differ in the type check, not in the rule |
| K rule | `init_K_target` once for the family; `to_cnstr_when_K` compares the type of the major premise with the type of `Eq.refl` | `eq_reduce` compares the endpoints; `basic_reduce` always reduces `True.rec` | same | the levels of the instance do not decide. `k-eq-params`, `k-eq-type-imax-zero`, `k-eq-motive-imax-zero`, `k-eq-irrelevant-endpoints`, `k-eq-relevant-endpoints`, `k-eq-off-diagonal`, `k-true-param`, `k-true-imax-zero` |
| Reuse of an instance | none, each `Const` has its own levels | `Kernel.builtin` returns the first instance with equal levels | different | harmless with an equality that is a congruence. With Lean's equality it is wrong (unconfirmed for Löb): `List.{imax 0 (max u v)}` and `List.{max u v}` have equal levels and unequal types. `const-list-succ-lost` |

### Declarations

| Behaviour | Lean (`environment.cpp`) | Löb (`interchange/bundle.blood`) | Same? | Effect and cases |
| --- | --- | --- | --- | --- |
| Type of a declaration has a sort | `check_constant_val` | `Kernel.check`: `sort_of(expected)` | same | |
| Type of the value | `add_definition`: `is_def_eq(val_type, type)` | `check_core` | different | follows the level equality |
| Type of a theorem is a proposition | `add_theorem`: `is_prop` | `check(ty, Prop)` | same | `prop-theorem-*`, `prop-definition-nat` |
| Repeated parameter names | `check_duplicated_univ_params` | cannot be written in the format | same | |

## Pointer equality

`update_max` keeps a node when both new children are the same objects as the old
ones. So the verdict of the real kernel can depend on which objects a caller
shares. For `P.{u} := Sort (imax u 1)` and `D : P.{u} → Sort (imax u 1) := fun x => x`,
built with the Lean API:

- one `Level.param` object in `P` and in the constant `P.{u}` of `D`: accepted;
- two `Level.param` objects with the same name: rejected.

`Replay.lean` makes a new object for each `param` line, so it always gives the
second answer, and so does the rule that a level never is pointer-equal to the
parameter that it replaces. `inst-own-param-imax` records that answer.

## Reducibility hints

In `delta-levels-first`, `F.{imax 0 (max u0 u1)} 0` meets `F.{max u0 u1} 0`,
where `F.{u} n = Sort (u+1)`. The levels are equal and the unfolded sorts are not.
The real kernel answers:

- `rejected` with the hint `abbrev`, which `Replay.lean` gives to each `def` block;
- `accepted` with the hint `regular 1`, the kind an ordinary Lean `def` has.

Of the 160 bundles only this one changes its verdict between the two hints. The
proof format does not carry the hint, so `cases.json` records the verdict for
`abbrev`.

## Primitive-name cases

The `real_names` cases preserve the names of the bundle's declarations in the Lean oracle.
The definitions of `eagerReduce`, `outParam`, `semiOutParam`, and `optParam` were emitted by
`reference/Bundle.lean` from Lean 4.35.0. The comparison case records a rejected equation.

To replay these cases with the real kernel, from the repository root:

```sh
python3 -c 'import json, pathlib; d = pathlib.Path("bench/differential/cases"); print(*(d / c["file"] for c in json.loads((d / "cases.json").read_text()) if c.get("real_names")), sep="\n")' > /tmp/loeb-real-names.txt
LOEB_REAL_NAMES=1 LOEB_MANIFEST=/tmp/loeb-real-names.txt \
  elan run leanprover/lean4:v4.35.0 lean --run bench/differential/Replay.lean
```
