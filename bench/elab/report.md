# Source elaboration benchmark · 2026-12-31

**Strict: 1,798 / 5,020 declarations (35.8%). With recovery: 2,878 / 5,020 (57.3%).**
Strict matched 1,374 exactly and 424 up to binder names. With recovery, 2,075
matched exactly, 799 up to names and four up to names and let flags. Neither
total includes alternative bodies that merely typechecked (23 strict; 29 with
recovery) or the 1,789 restored names reported across the six files. No file
completed in strict mode, so the recorded times are not a speed comparison.

The first strict repair candidate in Prelude is the command defining `rfl`
(line 333): it stops on `set_option linter.defProp`. Its missing output has
63 direct later unsuccessful users and 946 direct or transitive users (260
reached, 686 not reached). Core's first candidate is `ReflBEq` (24). Counts
are local to each file. See the per-file priorities below and the
[complete ranked command list](strict-priorities.csv) for every positive score.

Benchmark build: `8bb2d653b33a615b5377bbe765a5fd8f7d05da8c`, built once from
base `785e1d7` plus commands `df62e4d`, terms `97f4e82`, parser `1a79f13`,
meta `f35f64e`, match `d54b350`, and tactics `2bbda7d`. Blood 0.0.28
release build (Apple Clang 21), Lean 4.35.0, Mathlib
`56a005855ea17e0b0958f73ec801ae140b0a1679`, Darwin arm64 with 10 logical CPUs.
The only frontend argument changed between the two runs was `--trust-olean`.
Neither run received syntax or boundaries from Lean. All 60 timed Löb runs
reproduced their mode's verified command evidence.

## Source coverage


| Module | Lean constants | Strict matched | With recovery matched | Difference | Restored names (no credit) |
| --- | --- | --- | --- | --- | --- |
| Init.Prelude | 2340 | 800 (34.2%) | 1710 (73.1%) | +910 | 501 |
| Init.Core | 1141 | 794 (69.6%) | 870 (76.2%) | +76 | 167 |
| Mathlib.Basic.Logic.Basic | 365 | 63 (17.3%) | 86 (23.6%) | +23 | 253 |
| Mathlib.Logic.Function.Basic | 376 | 73 (19.4%) | 108 (28.7%) | +35 | 232 |
| Mathlib.Data.List.Basic | 505 | 30 (5.9%) | 37 (7.3%) | +7 | 428 |
| Mathlib.Logic.Relation | 293 | 38 (13.0%) | 67 (22.9%) | +29 | 208 |

Strict is the headline result. Both modes use the same source, binary, imports, and independent Lean oracle. Recovery may provide prerequisites to later commands; restored constants themselves never earn credit.

| Module (strict / recovery per cell) | Exact | Names only | Flags only | Names + flags | Checked different body | Different type | Unsupported | Error | Not reached |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 657 / 1303 | 143 / 403 | 0 / 0 | 0 / 4 | 2 / 8 | 2 / 3 | 329 / 418 | 64 / 148 | 1143 / 53 |
| Init.Core | 576 / 592 | 218 / 278 | 0 / 0 | 0 / 0 | 10 / 10 | 0 / 0 | 80 / 138 | 32 / 57 | 225 / 66 |
| Mathlib.Basic.Logic.Basic | 50 / 61 | 13 / 25 | 0 / 0 | 0 / 0 | 4 / 4 | 2 / 2 | 114 / 244 | 34 / 17 | 148 / 12 |
| Mathlib.Logic.Function.Basic | 48 / 62 | 25 / 46 | 0 / 0 | 0 / 0 | 2 / 2 | 6 / 7 | 110 / 214 | 30 / 27 | 155 / 18 |
| Mathlib.Data.List.Basic | 16 / 19 | 14 / 18 | 0 / 0 | 0 / 0 | 5 / 5 | 2 / 2 | 136 / 397 | 33 / 32 | 299 / 32 |
| Mathlib.Logic.Relation | 27 / 38 | 11 / 29 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 0 | 69 / 188 | 39 / 30 | 146 / 8 |

Each denominator includes generated and private constants, and excludes imports. A different body that Lean's kernel accepts is not an exact match. Import and parser failures before a named declaration leave it not reached.

| Module (strict) | First differences in oracle name order | First unmatched failure |
| --- | --- | --- |
| Init.Prelude | `Array` (unsupported); `BitVec` (unsupported); `ByteArray` (unsupported) | unsupported: attribute unbox |
| Init.Core | `LawfulBEq` (unsupported); `LawfulSingleton` (unsupported); `ReflBEq` (unsupported) | unsupported: inherited or unresolved field |
| Mathlib.Basic.Logic.Basic | `Xor'` (not reached); `and_forall_ne` (unsupported); `and_iff_not_or_not` (unsupported) | unsupported: null |
| Mathlib.Logic.Function.Basic | `cast_bijective` (different type); `cast_inj` (unsupported); `eq_mp_bijective` (different type) | unsupported: missing inherited field or unresolved default |
| Mathlib.Data.List.Basic | `List.append_cons_inj_of_notMem` (not reached); `List.bind_eq_flatMap` (different type); `List.choose_mem` (unsupported) | unsupported: instance name with parent projection |
| Mathlib.Logic.Relation | `flip_eq_iff` (unsupported); `irrefl_iff_le_ne` (unsupported); `irrefl_iff_subrelation_ne` (not reached) | unsupported: Batteries.Tactic.Alias.alias |

## Strict repair priorities: later declarations that depend on each failed command

Lean's post-command environments identify exactly which local constants each command introduced, including generated declarations. Starting with the unavailable constants of each failed strict command, follow reverse references in Lean's types, bodies, projections, inductive metadata and recursor rules. Count a later declaration once per command, even along multiple paths. Exclude same-command siblings, constants already provided by strict mode (including as intermediate links), successful later declarations and independently accepted alternative bodies. The score is dependency exposure, not a promise that one fix will make every dependent pass. Rankings overlap. Ties prefer more direct users, then earlier source order.

**Init.Prelude** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 333 | rfl | unsupported: set_option linter.defProp | 1 | 946 | 63 | 260 / 686 | id_eq |
| 1376 | OfNat | unsupported: anonymous declaration binder hygiene | 11 | 886 | 231 | 279 / 607 | instOfNatNat |
| 1395 | instOfNatNat | unsupported: default_instance attribute parameters | 1 | 885 | 230 | 278 / 607 | Nat.mul |
| 592 | eq_of_heq | error: 25244: unknown identifier: rfl | 1 | 861 | 109 | 216 / 645 | Prod.mk.noConfusion |
| 1878 | Nat.add | unsupported: field receiver has no type namespace | 5 | 813 | 5 | 240 / 573 | instAddNat |
| 1916 | Nat.pow | unsupported: missing builtin: OfNat | 5 | 779 | 3 | 226 / 553 | instNatPowNat |
| 1899 | Nat.mul | unsupported: missing builtin: OfNat | 5 | 752 | 8 | 211 / 541 | instMulNat |
| 1697 | NatPow | unsupported: inductive declaration modifier | 11 | 720 | 2 | 192 / 528 | instPowNat |
| 1808 | instPowNat | unsupported: postponed elaboration | 1 | 718 | 22 | 190 / 528 | Nat.pow_pos |
| 1928 | instNatPowNat | unsupported: postponed elaboration | 1 | 718 | 22 | 190 / 528 | Nat.pow_pos |
| 2496 | BitVec | unsupported: missing builtin: OfNat | 11 | 700 | 78 | 185 / 515 | BitVec.decEq |
| 364 | Eq.symm | error: 15010: unknown identifier: rfl | 1 | 691 | 56 | 214 / 477 | Eq.ndrec_symm |
| 3096 | List | unsupported: missing builtin: Eq.symm | 18 | 655 | 212 | 185 / 470 | instInhabitedList |
| 405 | congrArg | error: 17068: unknown identifier: rfl | 1 | 641 | 10 | 192 / 449 | funext |
| 1892 | instAddNat | unsupported: field receiver has no type namespace | 1 | 638 | 25 | 199 / 439 | Nat.succ_le_succ |
| 1975 | Nat.decEq | error: 79746: unknown identifier: eq_of_beq_eq_true | 3 | 620 | 6 | 177 / 443 | instDecidableEqNat |
| 2056 | Nat.succ_le_succ | error: 81771: unknown identifier: succ_le_succ | 3 | 616 | 5 | 186 / 430 | Nat.zero_lt_succ |
| 1962 | _private.Init.Prelude.0.noConfusion_of_Nat.aux | error: 78742: unknown identifier: noConfusion_of_Nat.aux | 3 | 613 | 1 | 178 / 435 | noConfusion_of_Nat |
| 1966 | noConfusion_of_Nat | error: 79091: unknown identifier: congrArg | 1 | 612 | 5 | 177 / 435 | Nat.le_of_ble_eq_true |
| 2052 | Nat.zero_le | unsupported: missing builtin: OfNat | 3 | 610 | 4 | 180 / 430 | Nat.zero_lt_succ |

**Init.Core** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 781 | ReflBEq | unsupported: inductive declaration modifier | 7 | 24 | 14 | 9 / 15 | BEq.rfl |
| 1621 | Lean.injEq_helper | unsupported: intro pattern | 2 | 19 | 19 | 0 / 19 | DoResultPR.pure.injEq |
| 1818 | Quot.indep | unsupported: unassigned declaration metavariable | 1 | 15 | 3 | 14 / 1 | Quot.indepCoherent |
| 1539 | PSigma.eta | unsupported: proof-dependent substitution motive | 1 | 15 | 1 | 14 / 1 | Quot.indepCoherent |
| 1823 | Quot.indepCoherent | unsupported: inherited or unresolved field | 1 | 14 | 2 | 13 / 1 | Quot.liftIndepPr1 |
| 1829 | Quot.liftIndepPr1 | unsupported: inherited or unresolved field | 1 | 13 | 1 | 12 / 1 | Quot.rec |
| 1837 | Quot.rec | unsupported: inherited or unresolved field | 1 | 12 | 4 | 11 / 1 | Quot.recOn |
| 795 | LawfulBEq | unsupported: auto-bound implicit local | 8 | 10 | 10 | 3 / 7 | instLawfulBEqBool |
| 1147 | decidable_of_decidable_of_iff | unsupported: monad lift or missing coercion | 3 | 10 | 6 | 9 / 1 | decidable_of_decidable_of_eq |
| 786 | BEq.rfl | unsupported: postponed elaboration | 1 | 10 | 3 | 6 / 4 | BEq.refl |
| 1586 | Setoid.refl | unsupported: inherited or unresolved field | 1 | 10 | 3 | 7 / 3 | Quotient.lift₂ |
| 1590 | Setoid.symm | unsupported: inherited or unresolved field | 1 | 7 | 1 | 5 / 2 | _private.Init.Core.0.Quotient.rel |
| 1594 | Setoid.trans | unsupported: inherited or unresolved field | 1 | 7 | 1 | 5 / 2 | _private.Init.Core.0.Quotient.rel |
| 2117 | Quotient.lift₂ | unsupported: inherited or unresolved field | 3 | 7 | 1 | 6 / 1 | Quotient.liftOn₂ |
| 2134 | Quotient.liftOn₂ | unsupported: inherited or unresolved field | 1 | 6 | 1 | 5 / 1 | _private.Init.Core.0.Quotient.rel |
| 1460 | instDecidableEqProd | unsupported: unresolved scoped pattern head | 4 | 5 | 2 | 4 / 1 | instBEqProd |
| 2191 | _private.Init.Core.0.Quotient.rel | unsupported: inherited or unresolved field | 2 | 5 | 2 | 4 / 1 | _private.Init.Core.0.Quotient.rel.refl |
| 1880 | Quot.recOnSubsingleton | error: 73523: inductive elimination target expected | 2 | 4 | 3 | 3 / 1 | Quotient.recOnSubsingleton |
| 2199 | _private.Init.Core.0.Quotient.rel.refl | unsupported: postponed elaboration | 1 | 4 | 1 | 3 / 1 | _private.Init.Core.0.Quotient.rel_of_eq |
| 1493 | Prod.map | unsupported: unresolved scoped pattern head | 1 | 3 | 3 | 3 / 0 | Prod.map_apply |

**Mathlib.Basic.Logic.Basic** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 213 | em | unsupported: Batteries.Tactic.Alias.alias | 1 | 9 | 7 | 7 / 2 | em' |
| 281 | Iff.not | unsupported: Batteries.Tactic.Alias.alias | 1 | 6 | 3 | 3 / 3 | Iff.not_left |
| 745 | forall_true_left | unsupported: simp proposition preprocessing | 2 | 4 | 2 | 4 / 0 | mem_dite |
| 229 | by_contradiction | unsupported: active scoped type class instances | 1 | 4 | 1 | 3 / 1 | by_contra |
| 503 | heq_of_eq_cast | unsupported: intro rfl | 1 | 4 | 1 | 0 / 4 | eq_cast_iff_heq |
| 208 | dec_em | unsupported: Batteries.Tactic.Alias.alias | 1 | 3 | 2 | 3 / 0 | dec_em' |
| 270 | Not.decidable_imp_symm | unsupported: Batteries.Tactic.Alias.alias | 1 | 3 | 2 | 3 / 0 | Not.imp_symm |
| 906 | dite_ne_left_iff | unsupported: Lean.Parser.Tactic.grind | 2 | 3 | 2 | 3 / 0 | ite_ne_left_iff |
| 235 | by_contra | unsupported: Batteries.Tactic.Alias.alias | 1 | 3 | 1 | 3 / 0 | of_not_not |
| 505 | eq_cast_iff_heq | unsupported: unassigned declaration metavariable | 1 | 3 | 1 | 0 / 3 | heq_iff_exists_eq_cast |
| 285 | Iff.not_right | unsupported: inherited or unresolved field | 1 | 2 | 2 | 1 / 1 | Iff.ne_right |
| 420 | not_and_or | unsupported: active scoped type class instances | 1 | 2 | 2 | 2 / 0 | xor_iff_or_and_not_and |
| 430 | not_xor | unsupported: simp proposition preprocessing | 7 | 2 | 2 | 2 / 0 | xor_iff_not_iff |
| 232 | by_cases | unsupported: active scoped type class instances | 1 | 2 | 1 | 1 / 1 | Prop.exists |
| 264 | of_not_not | error: 10946: unknown identifier: by_contra | 1 | 2 | 1 | 2 / 0 | Ne.dite_eq_left_iff |
| 399 | peirce | unsupported: active scoped type class instances | 1 | 2 | 1 | 1 / 1 | Classical.byContradiction' |
| 507 | heq_iff_exists_eq_cast | error: 20500: unknown identifier: eq_cast_iff_heq.mpr | 1 | 2 | 1 | 0 / 2 | _private.Mathlib.Basic.Logic.Basic.0.heq_iff_exists_cast_eq._simp_1_1 |
| 741 | Iff.eq | unsupported: Batteries.Tactic.Alias.alias | 1 | 2 | 1 | 2 / 0 | if_ctx_congr |
| 851 | not_forall₂_of_exists₂_not | unsupported: constructor pattern arguments or result type | 2 | 2 | 1 | 2 / 0 | Decidable.not_forall₂ |
| 890 | dite_eq_iff | unsupported: Lean.Parser.Tactic.open | 3 | 2 | 1 | 2 / 0 | ite_eq_iff |

**Mathlib.Logic.Function.Basic** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 829 | Function.extend | unsupported: active scoped type class instances | 1 | 17 | 15 | 11 / 6 | Function.extend_def |
| 682 | Function.forall_update_iff | error: 28616: unsolved metavariable | 1 | 14 | 3 | 7 / 7 | Function.exists_update_iff |
| 849 | Function.extend_def | unsupported: postponed elaboration | 1 | 14 | 2 | 10 / 4 | Function.FactorsThrough.extend_apply |
| 518 | Function.invFun | unsupported: active scoped type class instances | 1 | 11 | 10 | 10 / 1 | Function.invFun.eq_1 |
| 857 | Function.FactorsThrough.extend_apply | unsupported: postponed elaboration | 2 | 11 | 3 | 9 / 2 | Function.Injective.extend_apply |
| 863 | Function.Injective.extend_apply | unsupported: postponed elaboration | 1 | 8 | 5 | 8 / 0 | Function.extend_id |
| 525 | Function.invFun_eq | unsupported: stuck term Lean.Parser.Term.paren at 22076: nonconstant | 3 | 8 | 4 | 8 / 0 | Function.apply_invFun_apply |
| 692 | Function.update_eq_iff | unsupported: inherited or unresolved field | 1 | 8 | 2 | 1 / 7 | Function.update_eq_self_iff |
| 162 | Function.instIsTransSwapProp | unsupported: lambda in generated instance name | 1 | 7 | 3 | 0 / 7 | Function.instIsEquivSwapProp |
| 279 | Function.Surjective.forall | unsupported: let pattern or equations | 2 | 7 | 3 | 7 / 0 | Function.Surjective.forall₂ |
| 1143 | forall_existsUnique_iff | error: 48607: expected an inductive type | 1 | 7 | 1 | 0 / 7 | _private.Mathlib.Logic.Function.Basic.0.forall_existsUnique_iff'._simp_1_1 |
| 1048 | Function.Involutive.leftInverse | unsupported: unassigned declaration metavariable | 1 | 6 | 2 | 4 / 2 | Function.Involutive.leftInverse_iff |
| 1077 | Function.Involutive.eq_1 | unsupported: simproc: reduceCtorEq | 4 | 6 | 2 | 0 / 6 | Function.symmetric_apply_eq_iff |
| 263 | Function.Surjective.of_comp_left | unsupported: let pattern or equations | 2 | 5 | 3 | 4 / 1 | Function.Injective.bijective₂_of_surjective |
| 1154 | _private.Mathlib.Logic.Function.Basic.0.forall_existsUnique_iff'._simp_1_1 | error: 49095: unknown identifier: forall_existsUnique_iff | 3 | 5 | 1 | 0 / 5 | Std.Symm.forall_existsUnique_iff' |
| 308 | Function.Surjective.injective_comp_right | unsupported: inherited or unresolved field | 1 | 4 | 3 | 4 / 0 | Function.injective_comp_right_iff_surjective |
| 546 | Function.leftInverse_invFun | unsupported: stuck term Lean.Parser.Term.paren at 22808: nonconstant | 1 | 4 | 3 | 4 / 0 | Function.invFun_surjective |
| 1056 | Function.Involutive.injective | unsupported: unassigned declaration metavariable | 1 | 4 | 3 | 2 / 2 | Function.Involutive.bijective |
| 147 | Function.instReflSwapProp | unsupported: lambda in generated instance name | 1 | 4 | 2 | 0 / 4 | Function.instIsEquivSwapProp |
| 213 | Function.Injective.of_comp_right | error: 7371: could not assign tactic goal | 1 | 4 | 2 | 3 / 1 | Function.Surjective.bijective₂_of_injective |

**Mathlib.Data.List.Basic** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 38 | List.uniqueOfIsEmpty | unsupported: distinct structure source type | 3 | 37 | 9 | 21 / 16 | List.eq_replicate_length |
| 737 | Function.LeftInverse.list_map | unsupported: stuck term Lean.Parser.Term.paren at 27795: nonconstant | 2 | 14 | 3 | 9 / 5 | Function.RightInverse.list_map |
| 1088 | List.forall_cons | unsupported: unresolved scoped pattern head | 2 | 10 | 4 | 4 / 6 | List.forall_append |
| 763 | Function.Injective.list_map | unsupported: stuck term Lean.Parser.Term.paren at 28747: nonconstant | 3 | 7 | 2 | 3 / 4 | List.map_injective_iff |
| 575 | List.idxOf_append_of_mem | unsupported: unassigned declaration metavariable | 2 | 7 | 1 | 6 / 1 | List.IsPrefix.idxOf_eq_of_mem |
| 584 | List.IsPrefix.idxOf_eq_of_mem | unsupported: unassigned declaration metavariable | 1 | 6 | 2 | 5 / 1 | List.IsPrefix.mem_iff_idxOf_lt_length |
| 742 | Function.RightInverse.list_map | unsupported: unsafe, partial or nonrec declaration | 1 | 6 | 1 | 4 / 2 | Function.Surjective.list_map |
| 777 | Function.Surjective.list_map | unsupported: stuck term Lean.Parser.Term.paren at 29176: nonconstant | 2 | 5 | 2 | 3 / 2 | List.map_surjective_iff |
| 558 | List.idxOf_eq_length_iff | unsupported: unresolved macro-scoped identifier: _@.Mathlib.Data.List.Basic._hyg.4 | 2 | 5 | 1 | 4 / 1 | List.idxOf_of_notMem |
| 272 | List.reverse_involutive | unsupported: simp proposition preprocessing | 2 | 4 | 3 | 3 / 1 | List.reverse_injective |
| 770 | List.map_injective_iff | unsupported: inherited or unresolved field | 2 | 4 | 3 | 1 / 3 | List.map_bijective_iff |
| 121 | List.length_eq_two' | error: 4158: unknown identifier: length_eq_two | 18 | 4 | 2 | 2 / 2 | List.getLast_append_of_right_ne_nil |
| 561 | List.idxOf_of_notMem | unsupported: unresolved macro-scoped identifier: _@.Mathlib.Data.List.Basic._hyg.2 | 1 | 4 | 2 | 3 / 1 | List.idxOf_eq_zero_iff_eq_nil_or_head_eq |
| 750 | List.map_leftInverse_iff | unsupported: inherited or unresolved field | 2 | 4 | 2 | 2 / 2 | List.map_rightInverse_iff |
| 960 | List.filter_subset_self | unsupported: inherited or unresolved field | 2 | 4 | 2 | 1 / 3 | List.filter_subset' |
| 580 | List.IsPrefix.idxOf_le | unsupported: unassigned declaration metavariable | 2 | 4 | 1 | 4 / 0 | List.IsPrefix.mem_iff_idxOf_lt_length |
| 589 | List.IsPrefix.mem_iff_idxOf_lt_length | unsupported: unassigned declaration metavariable | 2 | 3 | 1 | 3 / 0 | List.mem_take_iff_idxOf_lt |
| 1126 | List.disjoint_pmap | error: 42317: too many alternative parameters | 2 | 3 | 1 | 2 / 1 | List.disjoint_map |
| 381 | List.mem_dropLast_of_mem_of_ne_getLast | unsupported: Lean.Parser.Tactic.grind | 12 | 2 | 2 | 2 / 0 | List.mem_dropLast_of_mem_of_ne_getLastD |
| 968 | List.mem_of_mem_filter | error: 36683: unknown identifier: filter_subset_self | 1 | 2 | 2 | 0 / 2 | List.filter_attach' |

**Mathlib.Logic.Relation** — top 20 by unique later affected declarations.

| Line | Failed command / representative constant | Strict diagnostic | Missing constants | Later affected | Direct | Reached / not reached | Example later dependent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 482 | Relation.ReflTransGen.single | unsupported: inherited or unresolved field | 1 | 36 | 7 | 18 / 18 | Relation.ReflTransGen.le_reflTransGen |
| 394 | Relation.EqvGen | unsupported: postponed elaboration | 17 | 24 | 24 | 7 / 17 | Relation.EqvGen.is_equivalence |
| 476 | Relation.ReflTransGen.trans | error: 17232: could not assign tactic goal | 1 | 20 | 4 | 9 / 11 | Relation.ReflTransGen.trans_induction_on |
| 541 | Relation.transGen_le_reflTransGen | unsupported: inherited or unresolved field | 1 | 20 | 1 | 8 / 12 | Relation.TransGen.to_reflTransGen |
| 549 | Relation.TransGen.to_reflTransGen | error: 19816: unknown identifier: transGen_le_reflTransGen | 1 | 19 | 4 | 7 / 12 | Relation.TransGen.head |
| 297 | Relation.map_le_iff_le_bicompl | unsupported: stuck instance: LE | 3 | 17 | 6 | 6 / 11 | Relation.bicompl_map_eq_of_injective |
| 562 | Relation.TransGen.tail' | error: 20235: could not assign tactic goal | 1 | 13 | 3 | 3 / 10 | Relation.TransGen.trans_right |
| 488 | Relation.ReflTransGen.head | error: 17541: could not assign tactic goal | 1 | 12 | 4 | 8 / 4 | Relation.ReflTransGen.stdSymm |
| 380 | Relation.ReflGen | missing generated | 1 | 12 | 3 | 0 / 12 | Relation.ReflGen.instIsPreorderOfIsTrans |
| 516 | Relation.ReflTransGen.trans_induction_on | unsupported: inherited or unresolved field | 1 | 12 | 2 | 6 / 6 | Relation.ReflTransGen.lift |
| 807 | Relation.EqvGen.is_equivalence | unsupported: stuck term Lean.Parser.Term.paren at 28594: nonconstant | 1 | 12 | 2 | 2 / 10 | Relation.EqvGen.instIsEquiv |
| 552 | Relation.TransGen.trans_left | error: 19940: could not assign tactic goal | 1 | 11 | 2 | 7 / 4 | Relation.TransGen.head' |
| 739 | Relation.reflTransGen_eq_self | error: 26470: unknown identifier: single | 1 | 10 | 3 | 4 / 6 | Relation.ReflTransGen.lift' |
| 810 | Relation.EqvGen.instIsEquiv | unsupported: stuck term Lean.Parser.Term.paren at 28703: nonconstant | 1 | 9 | 7 | 0 / 9 | Relation.EqvGen.symmGen_le_eqvGen |
| 753 | Relation.instIsPreorderReflTransGen | unsupported: inherited or unresolved field | 1 | 9 | 4 | 3 / 6 | Relation.ReflTransGen.lift' |
| 559 | Relation.TransGen.head' | error: 20126: unknown identifier: trans_left | 1 | 9 | 2 | 6 / 3 | Relation.TransGen.head |
| 722 | Relation.reflTransGen_iff_eq_or_transGen | error: 25683: unknown identifier: h | 1 | 9 | 2 | 0 / 9 | Relation.reflGen_transGen |
| 567 | Relation.TransGen.head | error: 20416: unknown identifier: head' | 1 | 7 | 4 | 4 / 3 | Relation.TransGen.head_induction_on |
| 732 | Relation.ReflTransGen.lift | error: 26009: unknown identifier: trans_induction_on | 1 | 7 | 2 | 5 / 2 | Relation.ReflTransGen.mono |
| 828 | Relation.EqvGen.eqvGen_le | unsupported: postponed elaboration | 3 | 6 | 5 | 0 / 6 | Relation.EqvGen.eqvGen_reflGen |

## Strict: leading causes by number of declarations

Each named Lean constant contributes its first reported blocker or comparison failure once. The ranking shows the top 20 per file. Unreached constants have no individual diagnosis; their count and the first unmatched command failure are shown separately.

**Init.Prelude**: 395 attributed; 1143 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: postponed elaboration | 97 |
| unsupported: field receiver has no type namespace | 57 |
| unsupported: missing builtin: OfNat | 39 |
| unsupported: auto-bound implicit local | 32 |
| error: unknown identifier: rfl | 22 |
| unsupported: unsafe, partial or nonrec declaration | 18 |
| unsupported: missing builtin: Lean.Name.mkStr1 | 14 |
| unsupported: discriminant type reduction | 13 |
| unsupported: dotted identifier expected type | 9 |
| unsupported: declaration body syntax | 4 |
| unsupported: missing builtin: Eq.symm | 4 |
| error: type mismatch | 3 |
| error: unknown identifier: Syntax | 3 |
| unsupported: attribute csimp | 3 |
| unsupported: attribute tagged_return | 3 |
| unsupported: inherited or unresolved field | 3 |
| different type | 2 |
| error: unknown identifier: congrArg | 2 |
| error: unknown identifier: dite | 2 |
| error: unknown identifier: ite | 2 |

**Init.Core**: 112 attributed; 225 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: inherited or unresolved field | 26 |
| error: declaration metadata differs | 15 |
| unsupported: postponed elaboration | 13 |
| error: inductive elimination target expected | 5 |
| unsupported: attribute suggest_for | 4 |
| unsupported: simp proposition preprocessing | 4 |
| unsupported: unresolved macro-scoped identifier: _@.Init.Core._hyg.2 | 4 |
| unsupported: attribute noinline | 3 |
| unsupported: Lean.Parser.Term.letMVar | 2 |
| unsupported: auto-bound implicit local | 2 |
| unsupported: match_pattern result type | 2 |
| unsupported: monad lift or missing coercion | 2 |
| unsupported: over-applied eliminator | 2 |
| unsupported: proof-dependent substitution motive | 2 |
| unsupported: stuck coercion: nonconstant | 2 |
| unsupported: unassigned declaration metavariable | 2 |
| unsupported: under-applied eliminator | 2 |
| error: type mismatch | 1 |
| error: unavailable local dependency or sorry: _private.Init.Core.0.And.symm.match_1_1 | 1 |
| error: unavailable local dependency or sorry: _private.Init.Core.0.Exists.of_psigma_prop.match_1 | 1 |

**Mathlib.Basic.Logic.Basic**: 150 attributed; 148 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: active scoped type class instances | 29 |
| unsupported: inherited or unresolved field | 16 |
| unsupported: constructor pattern arguments or result type | 12 |
| unsupported: stuck instance: Decidable | 11 |
| unsupported: Lean.Parser.Tactic.grind | 9 |
| unsupported: Lean.Parser.Tactic.open | 5 |
| error: type class instance expected | 4 |
| error: unknown identifier: em | 4 |
| unsupported: simp proposition preprocessing | 4 |
| unsupported: simp rule syntax | 4 |
| unsupported: simproc: reduceCtorEq | 4 |
| unsupported: with_reducible tactic block | 4 |
| error: declaration metadata differs | 3 |
| unsupported: Lean.Parser.Term.letMVar | 3 |
| different type | 2 |
| error: could not assign tactic goal | 2 |
| error: unavailable local dependency or sorry: _private.Mathlib.Basic.Logic.Basic.0.Exists.fst.match_1 | 2 |
| error: unknown identifier: dite_ne_left_iff.trans | 2 |
| unsupported: proof-dependent substitution motive | 2 |
| unsupported: rewrite instance argument | 2 |

**Mathlib.Logic.Function.Basic**: 146 attributed; 155 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: inherited or unresolved field | 28 |
| unsupported: postponed elaboration | 15 |
| unsupported: let pattern or equations | 12 |
| unsupported: Lean.Parser.Term.cdot | 9 |
| unsupported: unassigned declaration metavariable | 9 |
| different type | 6 |
| error: declaration metadata differs | 6 |
| unsupported: Lean.Parser.Tactic.grind | 6 |
| error: could not assign tactic goal | 4 |
| unsupported: active scoped type class instances | 4 |
| error: unknown identifier: injective_of_subsingleton | 2 |
| error: unknown identifier: update_comp_eq_of_injective' | 2 |
| error: unsolved metavariable | 2 |
| unsupported: Lean.Parser.Tactic.classical | 2 |
| unsupported: constructor pattern arguments or result type | 2 |
| unsupported: simp rule syntax | 2 |
| unsupported: unsolved universe constraints | 2 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Function.Basic.0.Function.Injective.existsUnique_iff_exists.match_1 | 1 |
| error: unavailable local dependency or sorry: _private.Mathlib.Logic.Function.Basic.0.Function.Injective2.eq_iff.match_1 | 1 |
| error: unknown identifier: H.eq | 1 |

**Mathlib.Data.List.Basic**: 171 attributed; 299 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: unassigned declaration metavariable | 26 |
| unsupported: unresolved scoped pattern head | 20 |
| unsupported: inherited or unresolved field | 13 |
| unsupported: Lean.Parser.Tactic.grind | 12 |
| error: type mismatch | 5 |
| unsupported: Mathlib.Tactic.tacticSimp_rw___ | 4 |
| unsupported: simp rule syntax | 4 |
| error: too many alternative parameters | 3 |
| unsupported: let pattern or equations | 3 |
| unsupported: with_reducible tactic block | 3 |
| different type | 2 |
| error: could not assign tactic goal | 2 |
| error: unknown identifier: map_leftInverse_iff | 2 |
| error: unknown identifier: mem_dropLast_of_mem_of_ne_getLast | 2 |
| error: unsolved metavariable | 2 |
| unsupported: Batteries.Tactic.tacticMap_tacs[_;] | 2 |
| unsupported: Lean.Parser.Tactic.lia | 2 |
| unsupported: Lean.Parser.Tactic.open | 2 |
| unsupported: choice | 2 |
| unsupported: constructor pattern arguments or result type | 2 |

**Mathlib.Logic.Relation**: 109 attributed; 146 not reached.

| First observed cause | Declarations |
| --- | --- |
| unsupported: inherited or unresolved field | 12 |
| error: could not assign tactic goal | 8 |
| unsupported: postponed elaboration | 8 |
| unsupported: Lean.Parser.Tactic.grind | 6 |
| unsupported: constructor pattern arguments or result type | 6 |
| unsupported: stuck instance: LE | 6 |
| error: declaration metadata differs | 5 |
| unsupported: unassigned declaration metavariable | 5 |
| unsupported: mk_iff generator | 3 |
| unsupported: unfold equation theorem | 3 |
| error: unknown identifier: reflTransGen_eq_self | 2 |
| error: unknown identifier: single | 2 |
| error: unsolved metavariable | 2 |
| unsupported: Lean.Parser.Term.ellipsis | 2 |
| unsupported: simp proposition preprocessing | 2 |
| unsupported: simproc: reduceCtorEq | 2 |
| unsupported: stuck coercion: nonconstant | 2 |
| different type | 1 |
| error: no applicable constructor | 1 |
| error: too many alternative parameters | 1 |

The following are the 20 most frequent strict unsupported reasons per file (or all if fewer). Counts are command occurrences, including unnamed commands; they need not equal the number of unsupported constants.

**Init.Prelude**: 117 × `postponed elaboration`; 81 × `field receiver has no type namespace`; 39 × `missing builtin: OfNat`; 35 × `auto-bound implicit local`; 18 × `unsafe, partial or nonrec declaration`; 14 × `missing builtin: Lean.Name.mkStr1`; 13 × `discriminant type reduction`; 10 × `missing builtin: CoeT`; 9 × `dotted identifier expected type`; 6 × `missing builtin: Eq.symm`; 5 × `Lean.Parser.Command.grindPattern`; 4 × `declaration body syntax`; 3 × `inherited or unresolved field`; 3 × `attribute unbox`; 3 × `attribute csimp`; 3 × `batch attribute effects`; 3 × `attribute tagged_return`; 2 × `set_option linter.defProp`; 2 × `attribute never_extract`; 2 × `inductive universe constraint`.

**Init.Core**: 28 × `inherited or unresolved field`; 19 × `postponed elaboration`; 13 × `missing builtin: Lean.injEq_helper`; 4 × `attribute suggest_for`; 4 × `unresolved macro-scoped identifier: _@.Init.Core._hyg.2`; 4 × `simp proposition preprocessing`; 3 × `attribute noinline`; 3 × `monad lift or missing coercion`; 3 × `unresolved scoped pattern head`; 2 × `under-applied eliminator`; 2 × `unassigned declaration metavariable`; 2 × `auto-bound implicit local`; 2 × `match_pattern result type`; 2 × `over-applied eliminator`; 2 × `proof-dependent substitution motive`; 2 × `Lean.Parser.Term.letMVar`; 2 × `stuck coercion: nonconstant`; 2 × `unresolved macro-scoped identifier: _@.Init.Core._hyg.3`; 2 × `constructor pattern arguments or result type`; 1 × `attribute csimp`.

**Mathlib.Basic.Logic.Basic**: 29 × `active scoped type class instances`; 23 × `Batteries.Tactic.Alias.alias`; 20 × `inherited or unresolved field`; 12 × `constructor pattern arguments or result type`; 11 × `stuck instance: Decidable`; 9 × `Lean.Parser.Tactic.grind`; 8 × `simp proposition preprocessing`; 7 × `with_reducible tactic block`; 6 × `Lean.Parser.Tactic.open`; 5 × `simp rule syntax`; 4 × `simproc: reduceCtorEq`; 3 × `Batteries.Util.LibraryNote.commandLibrary_note___`; 3 × `Lean.Parser.Term.letMVar`; 2 × `null`; 2 × `Batteries.Tactic.Alias.aliasLR`; 2 × `proof-dependent substitution motive`; 2 × `rewrite instance argument`; 1 × `generalizing elimination target`; 1 × `stuck instance: Subsingleton`; 1 × `match_pattern result type`.

**Mathlib.Logic.Function.Basic**: 31 × `inherited or unresolved field`; 19 × `postponed elaboration`; 15 × `lambda in generated instance name`; 12 × `let pattern or equations`; 9 × `Lean.Parser.Term.cdot`; 9 × `Lean.Parser.Tactic.grind`; 9 × `unassigned declaration metavariable`; 4 × `missing inherited field or unresolved default`; 4 × `active scoped type class instances`; 3 × `constructor pattern arguments or result type`; 3 × `Batteries.Tactic.Alias.alias`; 2 × `simp rule syntax`; 2 × `simproc: reduceCtorEq`; 2 × `Lean.Parser.Tactic.classical`; 2 × `unsolved universe constraints`; 1 × `Lean.Parser.Tactic.rwaAt`; 1 × `with_reducible tactic block`; 1 × `simp proposition preprocessing`; 1 × `unresolved macro-scoped identifier: _@.Mathlib.Logic.Function.Basic._hyg.3`; 1 × `show without from`.

**Mathlib.Data.List.Basic**: 30 × `unassigned declaration metavariable`; 20 × `unresolved scoped pattern head`; 14 × `inherited or unresolved field`; 13 × `Lean.Parser.Tactic.grind`; 5 × `unresolved macro-scoped identifier: _@.Mathlib.Data.List.Basic._hyg.2`; 5 × `simp rule syntax`; 4 × `simp proposition preprocessing`; 4 × `with_reducible tactic block`; 4 × `Mathlib.Tactic.tacticSimp_rw___`; 3 × `Batteries.Tactic.Alias.alias`; 3 × `let pattern or equations`; 3 × `unresolved macro-scoped identifier: _@.Mathlib.Data.List.Basic._hyg.3`; 2 × `instance name with parent projection`; 2 × `Lean.Parser.Tactic.open`; 2 × `simp attribute parameters`; 2 × `choice`; 2 × `constructor pattern arguments or result type`; 2 × `simproc: reduceCtorEq`; 2 × `elimination pre-tactic`; 2 × `simproc: Nat.reduceLT`.

**Mathlib.Logic.Relation**: 21 × `postponed elaboration`; 18 × `inherited or unresolved field`; 18 × `Batteries.Tactic.Alias.alias`; 9 × `Lean.Parser.Tactic.grind`; 7 × `stuck instance: LE`; 6 × `constructor pattern arguments or result type`; 5 × `unfold equation theorem`; 5 × `unassigned declaration metavariable`; 3 × `missing inherited field or unresolved default`; 3 × `simproc: reduceCtorEq`; 2 × `Lean.Parser.Term.ellipsis`; 2 × `simp proposition preprocessing`; 2 × `dotted identifier via alias`; 2 × `stuck coercion: nonconstant`; 1 × `lambda in generated instance name`; 1 × `structure field equations, where or private declaration`; 1 × `Lean.Parser.Term.inferInstanceAs`; 1 × `overloaded name or field notation`; 1 × `Mathlib.Tactic.useSyntax`; 1 × `elimination pre-tactic`.

## End-to-end time


Five fresh processes per file for each of Lean, strict Löb, and recovery Löb, rotating their order; CPU is child user + system time. Timings are milliseconds. A partial attempt includes the process startup, imports and work until the driver exits; it is not the time to elaborate the file. A speed comparison requires all terms to match up to binder names and let nondep flags and matching term evidence on every timed run.

| Module | Matched strict / recovery / total | Lean CPU / wall | Strict CPU / wall | Recovery CPU / wall | 1m load before → after | Comparable |
| --- | --- | --- | --- | --- | --- | --- |
| Init.Prelude | 800 / 1710 / 2340 | 2679 / 4527 | 110 / 502 | 353 / 1847 | 204.5 → 193.7 | no |
| Init.Core | 794 / 870 / 1141 | 1820 / 2055 | 173 / 464 | 203 / 330 | 172.2 → 162.6 | no |
| Mathlib.Basic.Logic.Basic | 63 / 86 / 365 | 2247 / 2551 | 411 / 525 | 461 / 912 | 143.5 → 143.5 | no |
| Mathlib.Logic.Function.Basic | 73 / 108 / 376 | 2597 / 3134 | 490 / 794 | 561 / 1638 | 146.4 → 172.9 | no |
| Mathlib.Data.List.Basic | 30 / 37 / 505 | 5494 / 3836 | 841 / 954 | 912 / 1171 | 179.7 → 166.7 | no |
| Mathlib.Logic.Relation | 38 / 67 / 293 | 2382 / 1517 | 400 / 415 | 462 / 479 | 151.4 → 142.7 | no |

Lean phase values are from a separate instrumented run; Löb phases are medians of sums reported during the timed runs. Events may overlap or be nested; they do not sum to CPU or wall time. A dash means the phase was not reported. Earlier drivers charged failed imports to elaboration.

| Module | Lean import / parse / elaborate / kernel | Strict import / parse / elaborate / kernel | Recovery import / parse / elaborate / kernel |
| --- | --- | --- | --- |
| Init.Prelude | 1.85 / 271 / 1920 / 404 | 0.19 / 58 / 108 / 21 | 0.19 / 86 / 437 / 146 |
| Init.Core | 13 / 107 / 1190 / 181 | 13 / 33 / 104 / 41 | 14 / 18 / 110 / 47 |
| Mathlib.Basic.Logic.Basic | 935 / 84 / 783 / 88 | 377 / 14 / 59 / 4.62 | 449 / 36 / 179 / 13 |
| Mathlib.Logic.Function.Basic | 717 / 73 / 775 / 111 | 433 / 42 / 202 / 10 | 750 / 43 / 359 / 21 |
| Mathlib.Data.List.Basic | 1750 / 50 / 983 / 796 | 635 / 16 / 229 / 16 | 653 / 29 / 288 / 25 |
| Mathlib.Logic.Relation | 660 / 69 / 600 / 130 | 324 / 7.54 / 55 / 3.26 | 319 / 8.49 / 100 / 14 |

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
| Mathlib.Basic.Logic.Basic | 1090 / 194 | refine 17, exact 14, simp 12 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 179 |
| Mathlib.Logic.Function.Basic | 1430 / 160 | refine 44, grind 31, simp 31 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 260 |
| Mathlib.Data.List.Basic | 4740 / 610 | simp 398, grind 285, injection 142 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 650 |
| Mathlib.Logic.Relation | 1130 / 135 | grind 64, exact 46, induction 17 | `_private.Mathlib.Tactic.Linter.UnusedTactic.0.Mathlib.Linter.UnusedTactic.unusedTacticLinter._lam_0._boxed` 129 |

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
