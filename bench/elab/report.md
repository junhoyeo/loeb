# Six-module integration benchmark

**Strict: 2,747 / 5,020 (54.7%). With recovery: 3,305 / 5,020 (65.8%).**
The 1,263 restored names earn no credit. These six files are tuning targets;
see the separate [80-file library survey](library.md) for broader strict coverage.

Integration base: `a3362de84aaff39bb89c5cc0b70377f4b5fd2ca8`; Blood 0.0.28 release, Apple Clang 21, Lean 4.35.0.
The only frontend argument changed between modes was `--trust-olean`.
Timed frontend evidence stable across the five runs per mode: yes.
The [complete strict repair-priority CSV](strict-priorities.csv) includes generated siblings and transitive dependencies.

## Integration history

| Base | Strict | With recovery |
| --- | ---: | ---: |
| `41fb32a4a` | 2,707 | 3,299 |
| `8f52b4544` | 2,728 | 3,305 |
| `a3362de84` | 2,747 | 3,305 |

## Source coverage


| Module | Lean constants | Strict matched | With recovery matched | Difference | Restored names (no credit) |
| --- | --- | --- | --- | --- | --- |
| Init.Prelude | 2340 | 1456 (62.2%) | 1898 (81.1%) | +442 | 319 |
| Init.Core | 1141 | 908 (79.6%) | 932 (81.7%) | +24 | 96 |
| Mathlib.Basic.Logic.Basic | 365 | 124 (34.0%) | 153 (41.9%) | +29 | 139 |
| Mathlib.Logic.Function.Basic | 376 | 129 (34.3%) | 154 (41.0%) | +25 | 166 |
| Mathlib.Data.List.Basic | 505 | 55 (10.9%) | 74 (14.7%) | +19 | 365 |
| Mathlib.Logic.Relation | 293 | 75 (25.6%) | 94 (32.1%) | +19 | 178 |

Strict is the headline result. Both modes use the same source, binary, imports, and independent Lean oracle. Recovery may provide prerequisites to later commands; restored constants themselves never earn credit.

| Module (strict / recovery per cell) | Exact | Names only | Flags only | Names + flags | Checked different body | Different type | Unsupported | Error | Not reached |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 1072 / 1381 | 382 / 512 | 0 / 0 | 2 / 5 | 6 / 8 | 1 / 1 | 200 / 275 | 52 / 93 | 625 / 65 |
| Init.Core | 601 / 613 | 307 / 319 | 0 / 0 | 0 / 0 | 10 / 10 | 8 / 8 | 44 / 78 | 27 / 34 | 144 / 79 |
| Mathlib.Basic.Logic.Basic | 96 / 113 | 28 / 40 | 0 / 0 | 0 / 0 | 5 / 5 | 0 / 0 | 58 / 134 | 36 / 22 | 142 / 51 |
| Mathlib.Logic.Function.Basic | 75 / 81 | 54 / 73 | 0 / 0 | 0 / 0 | 4 / 5 | 0 / 0 | 59 / 150 | 37 / 29 | 147 / 38 |
| Mathlib.Data.List.Basic | 30 / 37 | 25 / 37 | 0 / 0 | 0 / 0 | 10 / 10 | 0 / 0 | 108 / 327 | 39 / 42 | 293 / 52 |
| Mathlib.Logic.Relation | 34 / 44 | 41 / 50 | 0 / 0 | 0 / 0 | 1 / 1 | 0 / 0 | 55 / 164 | 24 / 20 | 138 / 14 |

Each denominator includes generated and private constants, and excludes imports. A different body that Lean's kernel accepts is not an exact match. Import and parser failures before a named declaration leave it not reached.

| Module (strict) | First differences in oracle name order | First unmatched failure |
| --- | --- | --- |
| Init.Prelude | `Dvd` (unsupported); `Monad` (error); `String` (unsupported) | unsupported: attribute unbox |
| Init.Core | `_aux_Init_Core___macroRules_Lean_Parser_Tactic_tacticRfl_1` (not reached); `«_aux_Init_Core___macroRules_term_!=__1»` (not reached); `«_aux_Init_Core___macroRules_term_!=__2»` (not reached) | unsupported: inherited or unresolved field |
| Mathlib.Basic.Logic.Basic | `Xor'` (not reached); `and_forall_ne` (unsupported); `and_symm_left` (unsupported) | unsupported: null |
| Mathlib.Logic.Function.Basic | `cast_inj` (unsupported); `eq_rec_inj` (unsupported); `eq_rec_on_bijective` (same type and the kernel accepts the value) | unexpected declaration |
| Mathlib.Data.List.Basic | `List.append_cons_inj_of_notMem` (not reached); `List.concat_eq_reverse_cons` (unsupported); `List.cons_head!_tail` (error) | unsupported: instance name with parent projection |
| Mathlib.Logic.Relation | `flip_eq_iff` (unsupported); `irrefl_iff_le_ne` (unsupported); `irrefl_iff_subrelation_ne` (not reached) | unsupported: Batteries.Tactic.Alias.alias |

## Strict repair priorities: later declarations that depend on each failed command

Lean's post-command environments identify exactly which local constants each command introduced, including generated declarations. Starting with the unavailable constants of each failed strict command, follow reverse references in Lean's types, bodies, projections, inductive metadata and recursor rules. Count a later declaration once per command, even along multiple paths. Exclude same-command siblings, constants already provided by strict mode (including as intermediate links), successful later declarations and independently accepted alternative bodies. The score is dependency exposure, not a promise that one fix will make every dependent pass. Rankings overlap. Ties prefer more direct users, then earlier source order.

**Init.Prelude** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2161 | Nat.ble_succ_eq_true | unsupported: missing case requiring contradiction search | 3 | 596 | 1 | 171 / 425 | Nat.ble_eq_true_of_le |
| 2165 | Nat.ble_eq_true_of_le | unsupported: field receiver has no type namespace | 3 | 595 | 1 | 170 / 425 | Nat.not_le_of_not_ble_eq_true |
| 2152 | Nat.le_of_ble_eq_true | error: 85326: unknown identifier: le_of_ble_eq_true | 3 | 594 | 1 | 169 / 425 | Nat.decLe |
| 2170 | Nat.not_le_of_not_ble_eq_true | unsupported: field receiver has no type namespace | 1 | 594 | 1 | 169 / 425 | Nat.decLe |
| 2196 | Nat.decLe | unsupported: field receiver has no type namespace | 2 | 592 | 14 | 168 / 424 | Nat.decLt |
| 2066 | Nat.le_trans | unsupported: inaccessible explicit index variable | 3 | 582 | 5 | 178 / 404 | Nat.lt_of_lt_of_le |
| 2098 | Nat.pred_le_pred | unsupported: field receiver has no type namespace | 2 | 573 | 1 | 170 / 403 | Nat.le_of_succ_le_succ |
| 2103 | Nat.le_of_succ_le_succ | error: 83301: unknown identifier: pred_le_pred | 1 | 572 | 6 | 169 / 403 | Nat.le_of_lt_succ |
| 2214 | Nat.decLt | error: 87939: unknown identifier: decLe | 1 | 567 | 30 | 161 / 406 | Nat.div |
| 3147 | instDecidableEqList | unsupported: inherited or unresolved field | 10 | 551 | 7 | 151 / 400 | List.length |
| 2132 | Nat.not_succ_le_self | error: 84444: unknown identifier: le_of_succ_le_succ | 3 | 545 | 1 | 157 / 388 | Nat.lt_irrefl |
| 2136 | Nat.lt_irrefl | unsupported: field receiver has no type namespace | 1 | 544 | 2 | 156 / 388 | Nat.le_antisymm |
| 2271 | Nat.sub_le | unsupported: field receiver has no type namespace | 1 | 542 | 1 | 154 / 388 | Nat.sub_lt |
| 2070 | Nat.lt_of_lt_of_le | unsupported: field receiver has no type namespace | 1 | 541 | 2 | 153 / 388 | Nat.div_rec_lemma |
| 2274 | Nat.sub_lt | unsupported: field receiver has no type namespace | 2 | 541 | 1 | 153 / 388 | Nat.div_rec_lemma |
| 2106 | Nat.le_of_lt_succ | error: 83391: unknown identifier: le_of_succ_le_succ | 1 | 540 | 1 | 152 / 388 | Nat.div_rec_fuel_lemma |
| 2282 | Nat.div_rec_lemma | error: 90147: unknown identifier: sub_lt | 2 | 540 | 1 | 152 / 388 | Nat.div_rec_fuel_lemma |
| 2286 | Nat.div_rec_fuel_lemma | unsupported: field receiver has no type namespace | 1 | 539 | 6 | 151 / 388 | Nat.div |
| 2290 | Nat.div | unsupported: attribute irreducible | 6 | 534 | 3 | 150 / 384 | Nat.instDiv |
| 2109 | Nat.eq_or_lt_of_le | unsupported: field receiver has no type namespace | 4 | 531 | 1 | 149 / 382 | Nat.lt_or_ge |

**Init.Core** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1539 | PSigma.eta | unsupported: proof-dependent substitution motive | 1 | 15 | 1 | 14 / 1 | Quot.indepCoherent |
| 1823 | Quot.indepCoherent | unsupported: inherited or unresolved field | 1 | 14 | 2 | 13 / 1 | Quot.liftIndepPr1 |
| 1829 | Quot.liftIndepPr1 | unsupported: inherited or unresolved field | 1 | 13 | 1 | 12 / 1 | Quot.rec |
| 1837 | Quot.rec | unsupported: inherited or unresolved field | 1 | 12 | 4 | 11 / 1 | Quot.recOn |
| 1147 | decidable_of_decidable_of_iff | unsupported: monad lift or missing coercion | 3 | 10 | 6 | 9 / 1 | decidable_of_decidable_of_eq |
| 1590 | Setoid.symm | unsupported: stuck instance: Setoid | 1 | 7 | 1 | 5 / 2 | _private.Init.Core.0.Quotient.rel |
| 1594 | Setoid.trans | unsupported: stuck instance: Setoid | 1 | 7 | 1 | 5 / 2 | _private.Init.Core.0.Quotient.rel |
| 2117 | Quotient.lift₂ | error: 82995: unsolved metavariable | 3 | 7 | 1 | 6 / 1 | Quotient.liftOn₂ |
| 2134 | Quotient.liftOn₂ | unsupported: inherited or unresolved field | 1 | 6 | 1 | 5 / 1 | _private.Init.Core.0.Quotient.rel |
| 2191 | _private.Init.Core.0.Quotient.rel | unsupported: inherited or unresolved field | 2 | 5 | 2 | 4 / 1 | _private.Init.Core.0.Quotient.rel.refl |
| 1880 | Quot.recOnSubsingleton | error: 73523: inductive elimination target expected | 2 | 4 | 3 | 3 / 1 | Quotient.recOnSubsingleton |
| 2199 | _private.Init.Core.0.Quotient.rel.refl | unsupported: postponed elaboration | 1 | 4 | 1 | 3 / 1 | _private.Init.Core.0.Quotient.rel_of_eq |
| 792 | not_eq_of_beq_eq_false | error: 0: could not assign tactic goal | 1 | 3 | 2 | 2 / 1 | instDecidableEqOfLawfulBEq |
| 1858 | Quot.recOn | unsupported: inherited or unresolved field | 1 | 3 | 2 | 3 / 0 | Quot.hrecOn |
| 1005 | apply_eqRec | unsupported: monad lift or missing coercion | 1 | 3 | 1 | 2 / 1 | Quot.pliftOn |
| 1067 | Or.symm | unsupported: under-applied eliminator | 1 | 3 | 1 | 2 / 1 | Or.comm |
| 2202 | _private.Init.Core.0.Quotient.rel_of_eq | unsupported: postponed elaboration | 1 | 3 | 1 | 2 / 1 | Quotient.exact |
| 90 | Empty.elim | unsupported: under-applied eliminator | 1 | 2 | 2 | 0 / 2 | instDecidableEqEmpty |
| 1395 | Subtype.instBEq | unsupported: lambda in generated instance name | 1 | 2 | 2 | 0 / 2 | Subtype.instReflBEq |
| 1068 | Or.comm | unsupported: inherited or unresolved field | 1 | 2 | 1 | 1 / 1 | or_comm |

**Mathlib.Basic.Logic.Basic** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 213 | em | unsupported: Batteries.Tactic.Alias.alias | 1 | 9 | 7 | 7 / 2 | em' |
| 281 | Iff.not | unsupported: Batteries.Tactic.Alias.alias | 1 | 6 | 3 | 3 / 3 | Iff.not_left |
| 503 | heq_of_eq_cast | unsupported: intro rfl | 1 | 4 | 1 | 0 / 4 | eq_cast_iff_heq |
| 208 | dec_em | unsupported: Batteries.Tactic.Alias.alias | 1 | 3 | 2 | 3 / 0 | dec_em' |
| 270 | Not.decidable_imp_symm | unsupported: Batteries.Tactic.Alias.alias | 1 | 3 | 2 | 3 / 0 | Not.imp_symm |
| 906 | dite_ne_left_iff | unsupported: Lean.Parser.Tactic.grind | 2 | 3 | 2 | 3 / 0 | ite_ne_left_iff |
| 235 | by_contra | unsupported: Batteries.Tactic.Alias.alias | 1 | 3 | 1 | 3 / 0 | of_not_not |
| 505 | eq_cast_iff_heq | error: 20329: unknown identifier: heq_of_eq_cast | 1 | 3 | 1 | 0 / 3 | heq_iff_exists_eq_cast |
| 285 | Iff.not_right | unsupported: inherited or unresolved field | 1 | 2 | 2 | 1 / 1 | Iff.ne_right |
| 264 | of_not_not | error: 10946: unknown identifier: by_contra | 1 | 2 | 1 | 2 / 0 | Ne.dite_eq_left_iff |
| 507 | heq_iff_exists_eq_cast | error: 20500: unknown identifier: eq_cast_iff_heq.mpr | 1 | 2 | 1 | 0 / 2 | _private.Mathlib.Basic.Logic.Basic.0.heq_iff_exists_cast_eq._simp_1_1 |
| 741 | Iff.eq | unsupported: Batteries.Tactic.Alias.alias | 1 | 2 | 1 | 2 / 0 | if_ctx_congr |
| 890 | dite_eq_iff | unsupported: expected unhygienic identifier | 3 | 2 | 1 | 2 / 0 | ite_eq_iff |
| 113 | _private.Mathlib.Basic.Logic.Basic.0.instSubsingletonSubtype_mathlib.match_1 | unsupported: generalizing elimination target | 2 | 1 | 1 | 1 / 0 | Subtype.subsingleton_iff |
| 210 | dec_em' | unsupported: set_option linter.unusedDecidableInType | 1 | 1 | 1 | 1 / 0 | Decidable.ne_or_eq |
| 215 | em' | error: 8877: unknown identifier: em | 1 | 1 | 1 | 1 / 0 | ne_or_eq |
| 283 | Iff.not_left | unsupported: inherited or unresolved field | 1 | 1 | 1 | 0 / 1 | Iff.ne_left |
| 311 | xor_comm | unsupported: Lean.Parser.Tactic.grind | 2 | 1 | 1 | 0 / 1 | instCommutativeXor |
| 323 | xor_not_left | unsupported: Lean.Parser.Tactic.grind | 3 | 1 | 1 | 1 / 0 | xor_iff_not_iff' |
| 325 | xor_not_right | unsupported: Lean.Parser.Tactic.grind | 3 | 1 | 1 | 1 / 0 | xor_iff_iff_not |

**Mathlib.Logic.Function.Basic** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 682 | Function.forall_update_iff | unsupported: simp configuration or location | 1 | 14 | 3 | 7 / 7 | Function.exists_update_iff |
| 849 | Function.extend_def | unsupported: Lean.Parser.Term.letMVar | 1 | 14 | 2 | 10 / 4 | Function.FactorsThrough.extend_apply |
| 857 | Function.FactorsThrough.extend_apply | unsupported: Lean.Parser.Tactic.classical | 2 | 11 | 3 | 9 / 2 | Function.Injective.extend_apply |
| 863 | Function.Injective.extend_apply | unsupported: inherited or unresolved field | 1 | 8 | 5 | 8 / 0 | Function.extend_id |
| 525 | Function.invFun_eq | unsupported: simp rule syntax | 3 | 8 | 4 | 8 / 0 | Function.apply_invFun_apply |
| 692 | Function.update_eq_iff | error: 29083: unknown identifier: forall_update_iff | 1 | 8 | 2 | 1 / 7 | Function.update_eq_self_iff |
| 162 | Function.instIsTransSwapProp | unsupported: lambda in generated instance name | 1 | 7 | 3 | 0 / 7 | Function.instIsEquivSwapProp |
| 1143 | forall_existsUnique_iff | error: 48607: expected an inductive type | 1 | 7 | 1 | 0 / 7 | _private.Mathlib.Logic.Function.Basic.0.forall_existsUnique_iff'._simp_1_1 |
| 1077 | Function.Involutive.eq_1 | unsupported: simproc: reduceCtorEq | 4 | 6 | 2 | 0 / 6 | Function.symmetric_apply_eq_iff |
| 1154 | _private.Mathlib.Logic.Function.Basic.0.forall_existsUnique_iff'._simp_1_1 | error: 49095: unknown identifier: forall_existsUnique_iff | 3 | 5 | 1 | 0 / 5 | Std.Symm.forall_existsUnique_iff' |
| 546 | Function.leftInverse_invFun | error: 22842: unknown identifier: invFun_eq | 1 | 4 | 3 | 4 / 0 | Function.invFun_surjective |
| 147 | Function.instReflSwapProp | unsupported: lambda in generated instance name | 1 | 4 | 2 | 0 / 4 | Function.instIsEquivSwapProp |
| 700 | Function.update_eq_self_iff | error: 29390: unknown identifier: update_eq_iff | 3 | 4 | 2 | 0 / 4 | Function.eq_update_self_iff |
| 1161 | Std.Symm.forall_existsUnique_iff' | error: 49561: unknown identifier: forall_existsUnique_iff' | 2 | 4 | 2 | 0 / 4 | Symmetric.forall_existsUnique_iff' |
| 868 | Function.extend_apply' | unsupported: Lean.Parser.Tactic.classical | 1 | 3 | 2 | 2 / 1 | Function.Injective.extend_comp |
| 150 | Function.instIrreflSwapProp | unsupported: lambda in generated instance name | 1 | 3 | 1 | 0 / 3 | Function.instIsStrictOrderSwapProp |
| 696 | Function.eq_update_iff | error: 29273: unknown identifier: forall_update_iff | 1 | 3 | 1 | 3 / 0 | Function.update_comp_eq_of_injective' |
| 792 | Function.update.hcongr_6 | unsupported: Lean.Parser.Tactic.grind | 8 | 3 | 1 | 0 / 3 | Function.update_left_injective |
| 919 | Function.extend_comp | unsupported: inherited or unresolved field | 1 | 3 | 1 | 3 / 0 | Function.Injective.surjective_comp_right' |
| 109 | Function.instIsStrictOrderOnFun | unsupported: missing inherited field or unresolved default | 1 | 2 | 2 | 1 / 1 | Function.instIsStrictWeakOrderOnFun |

**Mathlib.Data.List.Basic** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 38 | List.uniqueOfIsEmpty | unsupported: stuck coercion: Eq | 3 | 32 | 7 | 18 / 14 | List.eq_replicate_length |
| 737 | Function.LeftInverse.list_map | unsupported: stuck term Lean.Parser.Term.paren at 27795: nonconstant | 2 | 14 | 3 | 9 / 5 | Function.RightInverse.list_map |
| 763 | Function.Injective.list_map | unsupported: stuck term Lean.Parser.Term.paren at 28747: nonconstant | 3 | 7 | 2 | 3 / 4 | List.map_injective_iff |
| 575 | List.idxOf_append_of_mem | unsupported: Lean.Parser.Tactic.grind | 2 | 7 | 1 | 6 / 1 | List.IsPrefix.idxOf_eq_of_mem |
| 584 | List.IsPrefix.idxOf_eq_of_mem | error: 22004: unknown identifier: idxOf_append_of_mem | 1 | 6 | 2 | 5 / 1 | List.IsPrefix.mem_iff_idxOf_lt_length |
| 742 | Function.RightInverse.list_map | unsupported: stuck term Lean.Parser.Term.paren at 28027: nonconstant | 1 | 6 | 1 | 4 / 2 | Function.Surjective.list_map |
| 777 | Function.Surjective.list_map | unsupported: stuck term Lean.Parser.Term.paren at 29176: nonconstant | 2 | 5 | 2 | 3 / 2 | List.map_surjective_iff |
| 558 | List.idxOf_eq_length_iff | unsupported: Lean.Parser.Tactic.grind | 2 | 5 | 1 | 4 / 1 | List.idxOf_of_notMem |
| 770 | List.map_injective_iff | unsupported: inherited or unresolved field | 2 | 4 | 3 | 1 / 3 | List.map_bijective_iff |
| 121 | List.length_eq_two' | error: 4158: unknown identifier: length_eq_two | 18 | 4 | 2 | 2 / 2 | List.getLast_append_of_right_ne_nil |
| 561 | List.idxOf_of_notMem | error: 21113: unknown identifier: idxOf_eq_length_iff | 1 | 4 | 2 | 3 / 1 | List.idxOf_eq_zero_iff_eq_nil_or_head_eq |
| 750 | List.map_leftInverse_iff | unsupported: inherited or unresolved field | 2 | 4 | 2 | 2 / 2 | List.map_rightInverse_iff |
| 580 | List.IsPrefix.idxOf_le | unsupported: Lean.Parser.Tactic.grind | 2 | 4 | 1 | 4 / 0 | List.IsPrefix.mem_iff_idxOf_lt_length |
| 589 | List.IsPrefix.mem_iff_idxOf_lt_length | unsupported: inherited or unresolved field | 2 | 3 | 1 | 3 / 0 | List.mem_take_iff_idxOf_lt |
| 1126 | List.disjoint_pmap | error: 42317: too many alternative parameters | 2 | 3 | 1 | 2 / 1 | List.disjoint_map |
| 381 | List.mem_dropLast_of_mem_of_ne_getLast | unsupported: Lean.Parser.Tactic.grind | 12 | 2 | 2 | 2 / 0 | List.mem_dropLast_of_mem_of_ne_getLastD |
| 101 | List.length_injective_iff | error: 3445: unknown identifier: x | 2 | 2 | 1 | 0 / 2 | List.length_injective |
| 440 | List.cons_head?_tail | unsupported: contradiction search for empty types and disequalities | 2 | 2 | 1 | 2 / 0 | List.cons_head!_tail |
| 446 | List.head!_mem_head? | unsupported: contradiction search for empty types and disequalities | 2 | 2 | 1 | 2 / 0 | List.cons_head!_tail |
| 506 | List.dropLast_eq_nil_iff | unsupported: Lean.Parser.Tactic.grind | 2 | 2 | 1 | 1 / 1 | List.eq_of_tail_eq_of_dropLast_eq |

**Mathlib.Logic.Relation** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 394 | Relation.EqvGen | unsupported: postponed elaboration | 17 | 24 | 24 | 7 / 17 | Relation.EqvGen.is_equivalence |
| 297 | Relation.map_le_iff_le_bicompl | unsupported: stuck instance: LE | 3 | 17 | 6 | 6 / 11 | Relation.bicompl_map_eq_of_injective |
| 380 | Relation.ReflGen | missing generated | 1 | 12 | 3 | 0 / 12 | Relation.ReflGen.instIsPreorderOfIsTrans |
| 807 | Relation.EqvGen.is_equivalence | unsupported: stuck term Lean.Parser.Term.paren at 28594: nonconstant | 1 | 12 | 2 | 2 / 10 | Relation.EqvGen.instIsEquiv |
| 739 | Relation.reflTransGen_eq_self | unsupported: postponed elaboration | 1 | 10 | 3 | 4 / 6 | Relation.ReflTransGen.lift' |
| 810 | Relation.EqvGen.instIsEquiv | unsupported: stuck term Lean.Parser.Term.paren at 28703: nonconstant | 1 | 9 | 7 | 0 / 9 | Relation.EqvGen.symmGen_le_eqvGen |
| 722 | Relation.reflTransGen_iff_eq_or_transGen | error: 25683: unknown identifier: h | 1 | 9 | 2 | 0 / 9 | Relation.reflGen_transGen |
| 828 | Relation.EqvGen.eqvGen_le | unsupported: postponed elaboration | 3 | 6 | 5 | 0 / 6 | Relation.EqvGen.eqvGen_reflGen |
| 834 | Relation.EqvGen.eqvGen_mono | unsupported: postponed elaboration | 3 | 5 | 4 | 0 / 5 | Relation.EqvGen.eqvGen_reflGen |
| 94 | Std.Symm.flip_eq | unsupported: Lean.Parser.Term.ellipsis | 1 | 5 | 3 | 3 / 2 | Symmetric.flip_eq |
| 150 | Relation.comp_eq_fun | unsupported: simproc: reduceCtorEq | 2 | 5 | 2 | 3 / 2 | Relation.comp_eq |
| 406 | Relation.reflGen_le_reflTransGen | error: 0: type mismatch | 2 | 5 | 2 | 1 / 4 | Relation.ReflGen.to_reflTransGen |
| 504 | Relation.ReflTransGen.head_induction_on | unsupported: elimination alternative syntax | 1 | 5 | 1 | 4 / 1 | Relation.ReflTransGen.cases_head |
| 526 | Relation.ReflTransGen.cases_head | unsupported: overloaded name or field notation | 3 | 4 | 2 | 3 / 1 | Relation.ReflTransGen.cases_head_iff |
| 629 | Relation.reflGen_eq_self | error: 22708: unknown identifier: reflGen_iff | 3 | 3 | 3 | 0 / 3 | Relation.reflGen_minimal |
| 269 | Relation.bicompl_le_of_le_map | unsupported: stuck instance: LE | 2 | 3 | 2 | 3 / 0 | Relation.onFun_le_of_le_map |
| 278 | Relation.le_map_of_bicompl_le | unsupported: stuck instance: LE | 1 | 3 | 2 | 3 / 0 | Relation.le_map_of_onFun_le |
| 493 | Relation.ReflTransGen.stdSymm | error: 0: type mismatch | 1 | 3 | 2 | 0 / 3 | Relation.ReflTransGen.symmetric |
| 775 | Relation.reflGen_transGen | unsupported: Mathlib.Tactic.tacticSimp_rw___ | 3 | 3 | 2 | 0 / 3 | Relation.reflTransGen_transGen |
| 779 | Relation.transGen_reflGen | error: 27717: unknown identifier: reflTransGen_eq_self | 1 | 3 | 2 | 0 / 3 | Relation.reflTransGen_reflGen |

## Strict: leading causes by number of declarations

Each named Lean constant contributes its first reported blocker or comparison failure once. The ranking shows the top 20 per file. Unreached constants have no individual diagnosis; their count and the first unmatched command failure are shown separately.

**Init.Prelude**: 253 attributed; 625 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: field receiver has no type namespace | 53 |
| unsupported: postponed elaboration | 28 |
| unsupported: discriminant type reduction | 25 |
| unsupported: auto-bound implicit local | 18 |
| unsupported: missing builtin: Lean.Name.mkStr1 | 14 |
| unsupported: inherited or unresolved field | 11 |
| unsupported: dotted identifier expected type | 9 |
| unsupported: declaration body syntax | 5 |
| unsupported: Lean.Parser.Term.inferInstanceAs | 4 |
| unsupported: inductive universe constraint | 4 |
| error: type mismatch | 3 |
| error: unavailable local dependency or sorry: _private.Init.Prelude.0.noConfusion_of_Nat.aux.match_1 | 3 |
| error: unknown identifier: Syntax | 3 |
| unsupported: Lean.Parser.Term.letrec | 3 |
| unsupported: attribute csimp | 3 |
| unsupported: attribute never_extract | 3 |
| unsupported: attribute tagged_return | 3 |
| error: declaration metadata differs | 2 |
| error: unknown identifier: le_of_succ_le_succ | 2 |
| unsupported: attribute export | 2 |

**Init.Core**: 79 attributed; 144 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: inherited or unresolved field | 16 |
| different type | 8 |
| error: inductive elimination target expected | 5 |
| unsupported: postponed elaboration | 4 |
| unsupported: stuck coercion: Eq | 4 |
| error: unavailable local dependency or sorry: _private.Init.Core.0.And.symm.match_1_1 | 2 |
| error: unknown identifier: not_eq_of_beq_eq_false | 2 |
| unsupported: Lean.Parser.Term.letMVar | 2 |
| unsupported: match_pattern result type | 2 |
| unsupported: monad lift or missing coercion | 2 |
| unsupported: proof-dependent substitution motive | 2 |
| unsupported: stuck instance: Setoid | 2 |
| unsupported: under-applied eliminator | 2 |
| error: could not assign tactic goal | 1 |
| error: type mismatch | 1 |
| error: unavailable local dependency or sorry: Prod.map.match_1 | 1 |
| error: unavailable local dependency or sorry: Subsingleton.elim | 1 |
| error: unavailable local dependency or sorry: _private.Init.Core.0.Exists.of_psigma_prop.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Init.Core.0.Subtype.exists_of_subtype.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Init.Core.0.Subtype.ext.match_1_1 | 1 |

**Mathlib.Basic.Logic.Basic**: 94 attributed; 142 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: stuck instance: Decidable | 11 |
| unsupported: inherited or unresolved field | 10 |
| unsupported: Lean.Parser.Tactic.grind | 9 |
| unsupported: expected unhygienic identifier | 5 |
| error: unknown identifier: em | 4 |
| unsupported: simp rule syntax | 4 |
| unsupported: simproc: reduceCtorEq | 4 |
| unsupported: Lean.Parser.Term.letMVar | 3 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.Exists.fst.match_1 | 2 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.bex_def.match_1 | 2 |
| error: unknown identifier: dite_ne_left_iff.trans | 2 |
| unsupported: proof-dependent substitution motive | 2 |
| error: type mismatch | 1 |
| error: unavailable local dependency or sorry: Decidable.forall_or_left | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.And.exists.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.BEx.elim.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.BEx.imp_left.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.BEx.imp_right.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.exists_and_exists_comm.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.exists_exists_and_eq_and.match_1 | 1 |

**Mathlib.Logic.Function.Basic**: 96 attributed; 147 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: inherited or unresolved field | 12 |
| unsupported: Lean.Parser.Term.cdot | 9 |
| unsupported: Lean.Parser.Tactic.grind | 6 |
| unsupported: postponed elaboration | 5 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Function.Basic.0.Function.const_injective.match_1 | 4 |
| error: unknown identifier: invFun_eq | 4 |
| unsupported: simp rule syntax | 4 |
| error: unknown identifier: forall_update_iff | 3 |
| error: unknown identifier: leftInverse_invFun | 3 |
| unsupported: Lean.Parser.Tactic.classical | 3 |
| unsupported: Lean.Parser.Term.letMVar | 3 |
| unsupported: rewrite relation | 3 |
| error: could not assign tactic goal | 2 |
| error: unknown identifier: update_comp_eq_of_injective' | 2 |
| unsupported: Lean.Parser.Term.ellipsis | 2 |
| unsupported: expected unhygienic identifier | 2 |
| unsupported: unsolved universe constraints | 2 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Function.Basic.0.Function.Injective.existsUnique_iff_exists.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Function.Basic.0.Function.Injective2.eq_iff.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Function.Basic.0.Function.LeftInverse.rightInverse_of_surjective.match_1 | 1 |

**Mathlib.Data.List.Basic**: 147 attributed; 293 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: Lean.Parser.Tactic.grind | 21 |
| unsupported: inherited or unresolved field | 10 |
| unsupported: simp rule syntax | 8 |
| error: type mismatch | 6 |
| unsupported: missing case requiring contradiction search | 5 |
| unsupported: open structural functional | 5 |
| unsupported: Mathlib.Tactic.tacticSimp_rw___ | 4 |
| unsupported: contradiction search for empty types and disequalities | 4 |
| unsupported: simproc: Nat.reduceLT | 4 |
| unsupported: simproc: reduceCtorEq | 4 |
| error: could not assign tactic goal | 3 |
| error: too many alternative parameters | 3 |
| unsupported: Batteries.Tactic.tacticMap_tacs[_;] | 3 |
| unsupported: unassigned declaration metavariable | 3 |
| error: unavailable local dependency or sorry: _private.Mathlib.Data.List.Basic.0.List.surjective_tail.match_1 | 2 |
| error: unknown identifier: map_leftInverse_iff | 2 |
| error: unknown identifier: mem_dropLast_of_mem_of_ne_getLast | 2 |
| unsupported: Lean.Parser.Tactic.lia | 2 |
| unsupported: Lean.Parser.Tactic.simpAll | 2 |
| unsupported: choice | 2 |

**Mathlib.Logic.Relation**: 79 attributed; 138 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: postponed elaboration | 9 |
| unsupported: Lean.Parser.Tactic.grind | 8 |
| unsupported: stuck instance: LE | 6 |
| error: type mismatch | 4 |
| unsupported: inherited or unresolved field | 4 |
| error: unknown identifier: h | 3 |
| unsupported: Lean.Parser.Term.ellipsis | 3 |
| unsupported: elimination alternative syntax | 3 |
| unsupported: mk_iff generator | 3 |
| unsupported: unassigned declaration metavariable | 3 |
| unsupported: unfold equation theorem | 3 |
| error: unknown identifier: reflTransGen_eq_self | 2 |
| unsupported: simproc: reduceCtorEq | 2 |
| error: too many alternative parameters | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Relation.0.Relation.flip_comp.match_1 | 1 |
| error: unknown identifier: EqvGen.is_equivalence | 1 |
| error: unknown identifier: bicompl_le_of_le_map | 1 |
| error: unknown identifier: cases_head_iff | 1 |
| error: unknown identifier: cases_tail_iff | 1 |
| error: unknown identifier: comp_eq_fun | 1 |

The following are the 20 most frequent strict unsupported reasons per file (or all if fewer). Counts are command occurrences, including unnamed commands; they need not equal the number of unsupported constants.

**Init.Prelude**: 63 × `field receiver has no type namespace`; 42 × `postponed elaboration`; 25 × `discriminant type reduction`; 19 × `auto-bound implicit local`; 14 × `missing builtin: Lean.Name.mkStr1`; 12 × `inherited or unresolved field`; 10 × `missing builtin: CoeT`; 9 × `dotted identifier expected type`; 5 × `Lean.Parser.Command.grindPattern`; 5 × `declaration body syntax`; 4 × `inductive universe constraint`; 4 × `Lean.Parser.Term.inferInstanceAs`; 3 × `attribute unbox`; 3 × `attribute never_extract`; 3 × `attribute csimp`; 3 × `batch attribute effects`; 3 × `stuck instance: DecidableRel`; 3 × `Lean.Parser.Term.letrec`; 3 × `attribute tagged_return`; 2 × `attribute irreducible`.

**Init.Core**: 18 × `inherited or unresolved field`; 4 × `stuck coercion: Eq`; 4 × `postponed elaboration`; 3 × `monad lift or missing coercion`; 3 × `lambda in generated instance name`; 2 × `under-applied eliminator`; 2 × `contradiction search for empty types and disequalities`; 2 × `match_pattern result type`; 2 × `proof-dependent substitution motive`; 2 × `Lean.Parser.Term.letMVar`; 2 × `stuck instance: BEq`; 2 × `constructor pattern arguments or result type`; 2 × `stuck instance: Setoid`; 1 × `attribute csimp`; 1 × `attribute unbox`; 1 × `expected inductive constructor`; 1 × `stuck coercion: nonconstant`; 1 × `Lean.Parser.Term.structInst`; 1 × `enclosing declaration name for matcher`; 1 × `auto-bound implicit local`.

**Mathlib.Basic.Logic.Basic**: 23 × `Batteries.Tactic.Alias.alias`; 13 × `inherited or unresolved field`; 11 × `stuck instance: Decidable`; 9 × `Lean.Parser.Tactic.grind`; 6 × `expected unhygienic identifier`; 5 × `simp rule syntax`; 4 × `simproc: reduceCtorEq`; 3 × `Batteries.Util.LibraryNote.commandLibrary_note___`; 3 × `Lean.Parser.Term.letMVar`; 2 × `null`; 2 × `generalizing elimination target`; 2 × `Batteries.Tactic.Alias.aliasLR`; 2 × `proof-dependent substitution motive`; 1 × `stuck instance: Subsingleton`; 1 × `set_option linter.unusedDecidableInType`; 1 × `Lean.Parser.Term.inferInstanceAs`; 1 × `dotted identifier via alias`; 1 × `equation generation requires the owner's exposure in module mode`; 1 × `stuck term Lean.Parser.Term.subst at 19802: nonconstant`; 1 × `intro rfl`.

**Mathlib.Logic.Function.Basic**: 15 × `lambda in generated instance name`; 13 × `inherited or unresolved field`; 10 × `Lean.Parser.Tactic.grind`; 9 × `Lean.Parser.Term.cdot`; 6 × `postponed elaboration`; 4 × `missing inherited field or unresolved default`; 4 × `simp rule syntax`; 4 × `Lean.Parser.Tactic.classical`; 3 × `Lean.Parser.Term.letMVar`; 3 × `rewrite relation`; 3 × `Batteries.Tactic.Alias.alias`; 2 × `Lean.Parser.Term.ellipsis`; 2 × `simproc: reduceCtorEq`; 2 × `expected unhygienic identifier`; 2 × `unsolved universe constraints`; 1 × `Lean.Parser.Tactic.rwaAt`; 1 × `simp pattern indexing`; 1 × `stuck term Lean.Parser.Term.app at 15382: Eq`; 1 × `show without from`; 1 × `stuck coercion: nonconstant`.

**Mathlib.Data.List.Basic**: 22 × `Lean.Parser.Tactic.grind`; 12 × `inherited or unresolved field`; 9 × `simp rule syntax`; 5 × `missing case requiring contradiction search`; 5 × `open structural functional`; 4 × `unassigned declaration metavariable`; 4 × `simproc: reduceCtorEq`; 4 × `contradiction search for empty types and disequalities`; 4 × `simproc: Nat.reduceLT`; 4 × `Mathlib.Tactic.tacticSimp_rw___`; 3 × `Batteries.Tactic.Alias.alias`; 3 × `elimination pre-tactic`; 3 × `Batteries.Tactic.tacticMap_tacs[_;]`; 2 × `stuck coercion: Eq`; 2 × `instance name with parent projection`; 2 × `expected unhygienic identifier`; 2 × `choice`; 2 × `Lean.Parser.Tactic.lia`; 2 × `Lean.Parser.Tactic.simpAll`; 2 × `postponed elaboration`.

**Mathlib.Logic.Relation**: 22 × `postponed elaboration`; 18 × `Batteries.Tactic.Alias.alias`; 11 × `Lean.Parser.Tactic.grind`; 7 × `stuck instance: LE`; 5 × `inherited or unresolved field`; 5 × `unfold equation theorem`; 3 × `Lean.Parser.Term.ellipsis`; 3 × `missing inherited field or unresolved default`; 3 × `simproc: reduceCtorEq`; 3 × `unassigned declaration metavariable`; 3 × `elimination alternative syntax`; 1 × `lambda in generated instance name`; 1 × `explicit mode for non-identifier`; 1 × `structure field equations, where or private declaration`; 1 × `Lean.Parser.Term.inferInstanceAs`; 1 × `overloaded name or field notation`; 1 × `Mathlib.Tactic.useSyntax`; 1 × `elimination pre-tactic`; 1 × `generalized field receiver type`; 1 × `stuck coercion: nonconstant`.

## End-to-end time


Five fresh processes per file for each of Lean, strict Löb, and recovery Löb, rotating their order; CPU is child user + system time. Timings are milliseconds. A partial attempt includes the process startup, imports and work until the driver exits; it is not the time to elaborate the file. A speed comparison requires all terms to match up to binder names and let nondep flags and matching term evidence on every timed run.

| Module | Matched strict / recovery / total | Lean CPU / wall | Strict CPU / wall | Recovery CPU / wall | 1m load before → after | Comparable |
| --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 1456 / 1898 / 2340 | 2800 / 3707 | 274 / 997 | 407 / 1430 | 186.5 → 188.6 | no |
| Init.Core | 908 / 932 / 1141 | 1910 / 3226 | 225 / 1242 | 284 / 1886 | 184.0 → 197.0 | no |
| Mathlib.Basic.Logic.Basic | 124 / 153 / 365 | 2144 / 1670 | 438 / 746 | 444 / 579 | 208.4 → 188.6 | no |
| Mathlib.Logic.Function.Basic | 129 / 154 / 376 | 2523 / 2566 | 493 / 1248 | 550 / 1548 | 185.2 → 189.3 | no |
| Mathlib.Data.List.Basic | 55 / 74 / 505 | 5130 / 3841 | 829 / 1277 | 939 / 1285 | 185.2 → 174.8 | no |
| Mathlib.Logic.Relation | 75 / 94 / 293 | 2605 / 2530 | 422 / 750 | 509 / 710 | 173.4 → 171.7 | no |

Lean phase values are from a separate instrumented run; Löb phases are medians of sums reported during the timed runs. Events may overlap or be nested; they do not sum to CPU or wall time. A dash means the phase was not reported. Earlier drivers charged failed imports to elaboration.

| Module | Lean import / parse / elaborate / kernel | Strict import / parse / elaborate / kernel | Recovery import / parse / elaborate / kernel |
| --- | --- | --- | --- |
| Init.Prelude | 1.26 / 206 / 2180 / 433 | 0.23 / 73 / 240 / 85 | 0.27 / 85 / 380 / 169 |
| Init.Core | 79 / 157 / 2480 / 237 | 14 / 44 / 244 / 77 | 11 / 105 / 356 / 142 |
| Mathlib.Basic.Logic.Basic | 665 / 53 / 559 / 79 | 302 / 29 / 172 / 17 | 270 / 20 / 136 / 16 |
| Mathlib.Logic.Function.Basic | 1320 / 136 / 1100 / 147 | 563 / 58 / 217 / 27 | 571 / 60 / 337 / 53 |
| Mathlib.Data.List.Basic | 963 / 56 / 817 / 449 | 566 / 33 / 425 / 23 | 501 / 34 / 385 / 84 |
| Mathlib.Logic.Relation | 1620 / 83 / 644 / 165 | 380 / 20 / 125 / 8.83 | 368 / 25 / 194 / 33 |

## What Lean executes in Mathlib


Here a declaration is counted once per column, using named InfoTree parent contexts and the *executed* term/tactic handler. “Known code” counts registered tactic elaborators or macros whose declaration was not generated by Lean's auxiliary definition machinery. “Any expansion or tactic” also includes notation, declarative rules and rewrites recorded by term elaborators. The columns overlap.

| Module | Named contexts / constants | Tactic handler | External tactic handler | Known code / all constants | Any expansion or tactic / named contexts |
| --- | --- | --- | --- | --- | --- |
| Mathlib.Basic.Logic.Basic | 242 / 365 | 71 | 0 | 193 (52.9%) | 231 (95.5%) |
| Mathlib.Logic.Function.Basic | 265 / 376 | 69 | 1 | 204 (54.3%) | 240 (90.6%) |
| Mathlib.Data.List.Basic | 231 / 505 | 142 | 14 | 202 (40.0%) | 227 (98.3%) |
| Mathlib.Logic.Relation | 196 / 293 | 80 | 2 | 138 (47.1%) | 167 (85.2%) |

Known code is a lower bound on observed Lean implementation use, not the fraction impossible without an interpreter. A generated macro rule may itself run Lean code, an unnamed command may introduce several constants, and Löb may implement a common handler directly. External means handlers defined in Mathlib, Batteries or Aesop; macros from those packages are not included in that column.

| Module | Interpretation / linting (ms) | Top tactic execution kinds (ms) | Top linter/extension-related interpreted routine (ms) |
| --- | --- | --- | --- |
| Mathlib.Basic.Logic.Basic | 1940 / 168 | refine 17, simp 14, grind 12 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 339 |
| Mathlib.Logic.Function.Basic | 1250 / 216 | refine 38, simp 28, exact 18 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 164 |
| Mathlib.Data.List.Basic | 1930 / 196 | grind 108, simp 69, exact 39 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 229 |
| Mathlib.Logic.Relation | 1440 / 173 | grind 56, exact 49, induction 15 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 203 |

Routine times sum profiler events with the same name. The extension column selects interpreted names containing Ext, Linter, lint or tacticAnalysis; it is not an exhaustive measure of extension costs.

## Reproduce

From the checkout, with the built Mathlib package and its dependencies on
`LEAN_PATH`. Use the same snapshot for the frontend to reproduce the counts;
the current frontend may make different progress. All outputs below go to a
temporary directory. The source trees remain read only.

```sh
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH="$(cat /tmp/loeb-side/LEAN_PATH.txt)"
mathlib=/Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib
results="$(mktemp -d)"
BLOOD_JOBS=1 BLOOD_CC=/usr/bin/clang nice "$HOME/.blood/toolchains/v0.0.28/blood" build loeb.elab.main --release -o "$results/loeb-elab"
nice python3 bench/elab/measure.py --loeb-elab "$results/loeb-elab" --mathlib "$mathlib" --out "$results"
python3 bench/elab/render_report.py "$results" --ranking-csv "$results/strict-priorities.csv"
```

`measure.py` writes individual run CPU/wall times, loads, incomplete coverage,
and detailed profile histograms to one JSON file per module. For one module only:

```sh
mod=Mathlib.Data.List.Basic
file="$mathlib/Mathlib/Data/List/Basic.lean"
nice elan run leanprover/lean4:v4.35.0 lean -R "$mathlib" --profile -Dprofiler=true -Dprofiler.threshold=0 "$file"
nice elan run leanprover/lean4:v4.35.0 lean --run bench/elab/ProfileUses.lean "$file" "$mod"
nice python3 bench/elab/compare.py "$file" --mathlib "$mathlib" --loeb-elab "$results/loeb-elab" --details
```

The feature oracle accepted 72 of the 100 one-feature files and rejected 28.
All outcomes matched the fixture headers. After Lean's checks, `features.py
--replay` ran the installed Löb second checker on all 12 accepted named
theorems: eight passed and four exports were unsupported (the class projection,
the conjunction projection, and the OfNat and HAdd dependencies). None of
those four was checked; these are separate from the source-driver measurements.
