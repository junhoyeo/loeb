# Commands above twice Lean's time on 86ec84a

332 of 4676 compared commands, largest loss first. Single runs in a quiet period, milliseconds. *Cause* is the part that
takes most of the time: `start`, `repeat`, `tactic` and `kernel per addDecl` belong to the machine for compiled tactics (its
start, the repetition of earlier commands, the tactic itself, a new kernel for each declaration). *Tactics* are the words in
the text of a command that uses the machine; plain `simp`, `simpa`, `rintro` and the like are left out, so an empty cell
means that only such tactics or none are there. Commands under 20 ms are counted here, but not in the table.

| Command | Kind | Löb | Lean | Cause | Tactics |
| --- | --- | --- | --- | --- | --- |
| `IntermediateField.eq_of_le_of_finrank_le''` (Mathlib.FieldTheory.IntermediateField.Algebraic:87) | theorem | 38206 | 423 | repeat | nlinarith |
| `Module.Basis.orientation_unitsSMul` (Mathlib.LinearAlgebra.Orientation:175) | theorem | 20386 | 128 | repeat | norm_cast |
| `FormalMultilinearSeries.applyComposition_ones._proof_1_1` (Mathlib.Analysis.Analytic.Composition:107) | theorem | 20148 | 96 | repeat | lia, congrm |
| `Set.powersetCard.permOfDisjoint.congr_simp` (Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:377) | lemma | 16874 | 269 | tactic | aesop |
| `Metric.measure_closedBall_pos_iff` (Mathlib.MeasureTheory.Measure.OpenPos:219) | lemma | 15546 | 19 | start | contrapose! |
| `List.erase_getElem._proof_1_1` (Mathlib.Data.List.Basic:1044) | theorem | 14777 | 325 | tactic | grind |
| `MeasureTheory.MeasurePreserving.comp_left_iff` (Mathlib.Dynamics.Ergodic.MeasurePreserving:121) | theorem | 13625 | 43 | start | convert |
| `Relation.Join.eq_1` (Mathlib.Logic.Relation:942) | theorem | 12950 | 114 | tactic | grind |
| `InformationTheory.rnDeriv_compProd_mul_log_eq_mul_add` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:102) | lemma | 12492 | 42 | start | filter_upwards |
| `setOfPred_liouville_eq_irrational_inter_iInter_iUnion` (Mathlib.NumberTheory.Transcendental.Liouville.Residual:47) | theorem | 10883 | 30 | start | norm_cast |
| `OmegaCompletePartialOrder.ContinuousHom.congr_fun` (Mathlib.Order.OmegaCompletePartialOrder:534) | theorem | 10231 | 5.5 | repeat |  |
| `Equiv.Perm.subtypeCongr.eq_def` (Mathlib.Logic.Equiv.Basic:96) | theorem | 10225 | 45 | start | grind |
| `FormalMultilinearSeries.compChangeOfVariables.eq_1` (Mathlib.Analysis.Analytic.Composition:607) | theorem | 9938 | 77 | repeat | grind |
| `tangentConeAt_mono._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:31) | theorem | 9497 | 33 | start | gcongr |
| `Con.toSetoid_injective` (Mathlib.GroupTheory.Congruence.Defs:117) | lemma | 8823 | 29 | start | congr! |
| `Filter.Tendsto.atTop_mul_pos` (Mathlib.Topology.Algebra.Order.Field:36) | theorem | 8628 | 39 | start | filter_upwards, order |
| `Sum.instLawfulFunctor_mathlib` (Mathlib.Control.Basic:176) | instance | 8481 | 13 | repeat |  |
| `Multiset.pow_smul_esymm` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:85) | lemma | 7991 | 47 | start |  |
| `ComputablePred.decide` (Mathlib.Computability.RE:136) | lemma | 7912 | 57 | start | convert |
| `List.length_eq_succ_iff._proof_1_1` (Mathlib.Data.List.Basic:97) | theorem | 7647 | 49 | start | grind |
| `instCompactIccSpaceOrderDual` (Mathlib.Topology.Order.Compact:70) | instance | 7347 | 31 | start |  |
| `OmegaCompletePartialOrder.Chain.instFunLikeNat._proof_1` (Mathlib.Order.OmegaCompletePartialOrder:79) | instance | 7242 | 36 | start | congr! |
| `Equiv.subtypeEquiv_symm._proof_1` (Mathlib.Logic.Equiv.Basic:281) | theorem | 7185 | 13 | repeat | grind |
| `Equiv.finite_right` (Mathlib.Basic.Finite.Prod:62) | instance | 7055 | 7.5 | start | convert |
| `Filter.EventuallyConst.of_monotone_of_lt_cof` (Mathlib.SetTheory.Cardinal.EventuallyConst:37) | theorem | 7106 | 71 | start | contrapose!, by_contra!, lift |
| `Mathlib.Tactic.CategoryTheory.ToApp.toNatTrans_congr` (Mathlib.Tactic.CategoryTheory.ToApp:95) | lemma | 6843 | 9.1 | start |  |
| `mul_padicValNat_le` (Mathlib.NumberTheory.Padics.PadicVal.Defs:82) | theorem | 6816 | 17 | start | bound |
| `Relator.RightUnique.eq_1` (Mathlib.Logic.Relation:535) | theorem | 6673 | 91 | tactic | grind |
| `MeasureTheory.MeasurePreserving.measure_symmDiff_preimage_iterate_le` (Mathlib.Dynamics.Ergodic.MeasurePreserving:197) | lemma | 6595 | 97 | tactic |  |
| `tendsto_nhdsLT_zero_of_comp_inv_tendsto_atBot._proof_1_1` (Mathlib.Topology.Algebra.Order.Field:200) | theorem | 6514 | 24 | repeat | grind, convert |
| `List.cons_sublist_cons'._proof_1_1` (Mathlib.Data.List.Basic:524) | lemma | 6649 | 164 | tactic | grind |
| `ApplicativeTransformation.ext._proof_1_1` (Mathlib.Control.Traversable.Basic:120) | theorem | 6338 | 21 | start | grind |
| `Function.hfunext._proof_1_1` (Mathlib.Logic.Function.Basic:121) | lemma | 6141 | 15 | start | grind |
| `List.monotone_filter_right._proof_1_1` (Mathlib.Data.List.Basic:976) | theorem | 5850 | 111 | tactic | grind |
| `xor_true._proof_1_1` (Mathlib.Basic.Logic.Basic:307) | theorem | 5706 | 13 | start | grind |
| `List.mem_getLast?_eq_getLast.match_1_1` (Mathlib.Data.List.Basic:338) | theorem | 5813 | 184 | tactic | grind |
| `List.mem_dropLast_of_mem_of_ne_getLast._proof_1_1` (Mathlib.Data.List.Basic:381) | theorem | 4891 | 102 | tactic | grind |
| `List.mem_getLast?_append_of_mem_getLast?._proof_1_1` (Mathlib.Data.List.Basic:378) | theorem | 4808 | 110 | tactic | grind |
| `Std.Refl.rel_of_ne_imp._proof_1_1` (Mathlib.Logic.Relation:67) | theorem | 4704 | 9.3 | start | grind |
| `Set.infinite_prod._simp_1_1` (Mathlib.Basic.Finite.Prod:167) | theorem | 4696 | 33 | repeat | by_contra! |
| `ExteriorAlgebra.ιMulti._proof_1` (Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:266) | def | 4527 | 114 | kernel per `addDecl` |  |
| `Relation.iff_comp._proof_1_1` (Mathlib.Logic.Relation:166) | theorem | 4236 | 8.5 | repeat | grind |
| `Matroid.Spanning.union_right._auto_1` (Mathlib.Combinatorics.Matroid.Closure:863) | lemma | 4248 | 47 | repeat |  |
| `tangentConeAt_closure` (Mathlib.Analysis.Calculus.TangentCone.Basic:91) | theorem | 4052 | 131 | tactic |  |
| `Lean.Grind.leftInv.congr_simp` (Mathlib.Logic.Function.Basic:247) | lemma | 3834 | 60 | tactic | grind |
| `ProbabilityTheory.uniformOn_pi._simp_1_1` (Mathlib.Probability.UniformOn:220) | lemma | 3831 | 68 | tactic | lift |
| `OmegaCompletePartialOrder.ωSup_le_iff` (Mathlib.Order.OmegaCompletePartialOrder:215) | theorem | 3715 | 8.2 | repeat |  |
| `List.length_eq_two'._proof_1_1` (Mathlib.Data.List.Basic:121) | theorem | 3723 | 92 | tactic | grind |
| `tendsto_nhdsGT_zero_of_comp_inv_tendsto_atTop._proof_1_1` (Mathlib.Topology.Algebra.Order.Field:69) | theorem | 3469 | 39 | tactic | grind, convert |
| `tangentConeAt_mono_field._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:37) | theorem | 3445 | 113 | tactic |  |
| `List.IsSuffix.idxOf_add_length_le._proof_1_1` (Mathlib.Data.List.Basic:601) | theorem | 3387 | 123 | tactic | grind |
| `IsStrictOrderedRing.toContinuousInv₀` (Mathlib.Topology.Algebra.Order.Field:97) | instance | 2924 | 81 | tactic | positivity, filter_upwards |
| `Set.finite_image2._proof_1_1` (Mathlib.Basic.Finite.Prod:233) | lemma | 2726 | 23 | tactic | grind, contrapose! |
| `List.getLast_append_of_right_ne_nil._proof_1_1` (Mathlib.Data.List.Basic:310) | theorem | 2732 | 87 | tactic | grind |
| `IsTrans.map._proof_1_1` (Mathlib.Logic.Relation:255) | lemma | 2531 | 47 | tactic | grind |
| `Std.Sat.AIG.Ref.cast_eq._proof_1` (Std.Sat.AIG.Lemmas:31) | theorem | 2326 | 11 | start | omega |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastReplicate.aux1._proof_1_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:33) | theorem | 2235 | 9.6 | start | omega, simp_all |
| `Nat.mod_add_mod_lt._proof_1_1` (Init.Data.Nat.Div.Lemmas:26) | theorem | 2221 | 17 | start | omega |
| `Nat.anyM.loop._f` (Init.Data.Nat.Control:96) | def | 2125 | 13 | repeat | omega, order, bound |
| `Matroid.Spanning.union_left._auto_1` (Mathlib.Combinatorics.Matroid.Closure:860) | lemma | 2156 | 68 | tactic |  |
| `MeasureTheory.hasFiniteIntegral_prod_iff._simp_1_1` (Mathlib.MeasureTheory.Integral.Prod:195) | theorem | 2146 | 63 | kernel per `addDecl` | filter_upwards |
| `NumberField.Ideal.tendsto_norm_le_and_mk_eq_div_atTop_aux₁._simp_1_1` (Mathlib.NumberTheory.NumberField.Ideal.Asymptotics:44) | theorem | 2373 | 323 | own elaboration |  |
| `Nat.forM.loop.match_1` (Init.Data.Nat.Control:19) | def | 2058 | 28 | start | order, bound |
| `Relation.bicompl_map_bicompl_eq_bicompl._proof_1_2` (Mathlib.Logic.Relation:351) | theorem | 1886 | 23 | repeat | grind |
| `List.eq_cons_of_length_one._proof_1` (Mathlib.Data.List.Basic:689) | theorem | 1890 | 67 | tactic | grind, lia, convert |
| `Relation.map_bicompl_map_eq_map._proof_1_2` (Mathlib.Logic.Relation:342) | theorem | 1778 | 30 | tactic | grind |
| `MeasureTheory.AEStronglyMeasurable.integral_prod_right'` (Mathlib.MeasureTheory.Integral.Prod:139) | theorem | 1762 | 27 | kernel per `addDecl` | filter_upwards |
| `Relation.map_map._proof_1_1` (Mathlib.Logic.Relation:228) | lemma | 1745 | 32 | tactic | grind |
| `List.eq_of_tail_eq_of_dropLast_eq._proof_1_1` (Mathlib.Data.List.Basic:515) | theorem | 1761 | 57 | tactic | grind |
| `InformationTheory.klDiv_compProd_left` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:179) | lemma | 1801 | 102 | kernel per `addDecl` | fun_prop, continuity, filter_upwards |
| `Relation.ReflGen.instIsPreorderOfIsTrans._proof_1` (Mathlib.Logic.Relation:429) | instance | 1705 | 13 | repeat | grind |
| `Relation.map_onFun_le._proof_1_1` (Mathlib.Logic.Relation:328) | lemma | 1646 | 20 | repeat | grind |
| `List.getElem_mem_tail._proof_1_1` (Mathlib.Data.List.Basic:499) | theorem | 1675 | 57 | tactic | grind |
| `MeasureTheory.hasFiniteIntegral_prod_iff'` (Mathlib.MeasureTheory.Integral.Prod:213) | theorem | 1657 | 43 | tactic | filter_upwards |
| `List.succ_idxOf_lt_length_of_mem_dropLast._proof_1_1` (Mathlib.Data.List.Basic:615) | theorem | 1686 | 78 | tactic | grind |
| `List.IsSuffix.idxOf_le._proof_1_1` (Mathlib.Data.List.Basic:596) | theorem | 1669 | 81 | tactic | grind |
| `Relation.map_bicompl_le._proof_1_2` (Mathlib.Logic.Relation:323) | theorem | 1598 | 21 | tactic | grind |
| `dite_ne_left_iff._proof_1_1` (Mathlib.Basic.Logic.Basic:906) | theorem | 1588 | 15 | repeat | grind |
| `OmegaCompletePartialOrder.ContinuousHom.forall_forall_merge` (Mathlib.Order.OmegaCompletePartialOrder:640) | theorem | 1531 | 18 | repeat | bound |
| `List.dropLast_eq_nil_iff._proof_1_1` (Mathlib.Data.List.Basic:506) | theorem | 1568 | 55 | tactic | grind |
| `List.ext_getElem?'._proof_1_1` (Mathlib.Data.List.Basic:646) | theorem | 1545 | 61 | tactic | grind |
| `List.or_exists_of_exists_mem_cons._proof_1_1` (Mathlib.Data.List.Basic:166) | theorem | 1486 | 18 | repeat | grind |
| `List.tail_eq_nil_iff._proof_1_1` (Mathlib.Data.List.Basic:503) | theorem | 1514 | 53 | tactic | grind |
| `Function.bicompl.eq_1` (Mathlib.Logic.Relation:297) | theorem | 1485 | 36 | tactic | grind |
| `Matroid.Spanning.closure_eq_of_superset` (Mathlib.Combinatorics.Matroid.Closure:856) | lemma | 1482 | 36 | repeat |  |
| `Relation.ReflTransGen.cases_head._proof_1_1` (Mathlib.Logic.Relation:526) | theorem | 1397 | 9.5 | repeat | grind |
| `Relation.bicompl_map_bicompl_iff_bicompl._proof_1_2` (Mathlib.Logic.Relation:360) | theorem | 1395 | 15 | repeat | grind |
| `Matroid.mem_closure_iff_forall_mem_isFlat._auto_1` (Mathlib.Combinatorics.Matroid.Closure:168) | lemma | 1347 | 20 | repeat |  |
| `zero_mem_tangentConeAt` (Mathlib.Analysis.Calculus.TangentCone.Basic:147) | theorem | 1349 | 50 | kernel per `addDecl` | fun_prop |
| `Relation.map_le_iff_le_onFun._proof_1_1` (Mathlib.Logic.Relation:301) | theorem | 1316 | 35 | tactic | grind |
| `Std.Sat.AIG.mkGate_decl_eq._proof_1` (Std.Sat.AIG.Lemmas:102) | theorem | 1278 | 18 | kernel per `addDecl` | omega |
| `List.mem_dropLast_of_mem_of_ne_getLastD._proof_1_1` (Mathlib.Data.List.Basic:385) | theorem | 1265 | 52 | tactic | grind |
| `Nat.allM.loop.match_1` (Init.Data.Nat.Control:83) | def | 1209 | 17 | repeat | omega, order, bound |
| `List.idxOf_eq_zero_iff_eq_nil_or_head_eq._proof_1_1` (Mathlib.Data.List.Basic:565) | theorem | 1201 | 54 | tactic | grind |
| `List.mem_dropLast_of_mem_of_ne_getLast?._proof_1_1` (Mathlib.Data.List.Basic:389) | theorem | 1150 | 44 | tactic | grind |
| `Nat.mod_add_mod_eq._proof_1_1` (Init.Data.Nat.Div.Lemmas:31) | theorem | 1139 | 51 | tactic | omega |
| `Function.Injective.ite._proof_1_1` (Mathlib.Basic.Logic.Basic:1026) | theorem | 1125 | 40 | tactic | grind |
| `Nat.forRevM._proof_1` (Init.Data.Nat.Control:40) | def | 1093 | 12 | repeat | order, bound |
| `Matroid.subset_closure_iff_forall_subset_isFlat._auto_1` (Mathlib.Combinatorics.Matroid.Closure:172) | lemma | 1088 | 17 | repeat |  |
| `List.length_eraseIdx_add_one._proof_1_1` (Mathlib.Data.List.Basic:1050) | theorem | 1092 | 31 | tactic | grind |
| `List.eq_of_head?_eq_of_tail_eq._proof_1_1` (Mathlib.Data.List.Basic:509) | theorem | 1072 | 40 | tactic | grind |
| `MeasureTheory.Integrable.integral_prod_left` (Mathlib.MeasureTheory.Integral.Prod:334) | theorem | 1055 | 36 | kernel per `addDecl` | filter_upwards |
| `MeasureTheory.AEStronglyMeasurable.prodMk_left` (Mathlib.MeasureTheory.Integral.Prod:147) | theorem | 1037 | 23 | kernel per `addDecl` | filter_upwards |
| `List.length_eraseP_add_one._proof_1_1` (Mathlib.Data.List.Basic:1019) | theorem | 1054 | 41 | tactic | grind |
| `Nat.foldRevM.loop._f` (Init.Data.Nat.Control:72) | def | 1023 | 13 | repeat | omega, order |
| `List.mem_head?_append_of_mem_head?._proof_1_1` (Mathlib.Data.List.Basic:429) | theorem | 1033 | 27 | tactic | grind |
| `List.IsPrefix.mem_iff_idxOf_lt_length._proof_1_1` (Mathlib.Data.List.Basic:589) | theorem | 1051 | 46 | tactic | grind |
| `Equivalence.eqvGen_iff._proof_1_1` (Mathlib.Logic.Relation:992) | theorem | 1014 | 16 | tactic | grind |
| `Relation.comp_assoc._proof_1_2` (Mathlib.Logic.Relation:174) | theorem | 1017 | 23 | tactic | grind |
| `Relation.le_onFun_map._proof_1_1` (Mathlib.Logic.Relation:310) | lemma | 995 | 18 | tactic | grind |
| `mem_aux._simp_1_1` (Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear:227) | theorem | 1067 | 147 | own elaboration |  |
| `List.mem_take_iff_idxOf_lt._proof_1_1` (Mathlib.Data.List.Basic:606) | theorem | 950 | 41 | tactic | grind |
| `List.IsPrefix.idxOf_le._proof_1_1` (Mathlib.Data.List.Basic:580) | theorem | 943 | 41 | tactic | grind |
| `Nat.succ_div_of_not_dvd._proof_1_1` (Init.Data.Nat.Div.Lemmas:145) | theorem | 941 | 45 | tactic | omega |
| `Nat.foldM.loop.match_1` (Init.Data.Nat.Control:61) | def | 871 | 16 | repeat | omega, order |
| `Matroid.not_spanning_iff_closure_ssubset._auto_1` (Mathlib.Combinatorics.Matroid.Closure:845) | lemma | 799 | 23 | repeat |  |
| `List.idxOf_eq_length_iff._proof_1_1` (Mathlib.Data.List.Basic:558) | theorem | 761 | 26 | tactic | grind |
| `Relation.bicompl_map_eq_of_injective._proof_1_2` (Mathlib.Logic.Relation:314) | theorem | 725 | 18 | tactic | grind |
| `FormalMultilinearSeries.applyComposition_single` (Mathlib.Analysis.Analytic.Composition:117) | theorem | 761 | 84 | tactic | convert |
| `Relation.map_bicompl_eq_of_surjective._proof_1_2` (Mathlib.Logic.Relation:332) | theorem | 673 | 19 | tactic | grind |
| `List.get_tail._proof_1` (Mathlib.Data.List.Basic:494) | theorem | 676 | 33 | tactic | lia |
| `Nat.base_induction._proof_1_1` (Init.Data.Nat.Div.Lemmas:256) | theorem | 663 | 20 | tactic | omega |
| `Nat.div_mul_self_eq_mod_sub_self._proof_1_1` (Init.Data.Nat.Div.Lemmas:83) | theorem | 657 | 18 | tactic | omega |
| `Nat.le_mul_iff_le_left._proof_1_1` (Init.Data.Nat.Div.Lemmas:63) | theorem | 641 | 29 | tactic | omega |
| `List.exists_mem_cons_iff._proof_1_1` (Mathlib.Data.List.Basic:169) | theorem | 632 | 24 | tactic | grind |
| `AccPt.of_mem_tangentConeAt_ne_zero` (Mathlib.Analysis.Calculus.TangentCone.Basic:174) | theorem | 616 | 32 | kernel per `addDecl` |  |
| `MeasureTheory.StronglyMeasurable.integral_prod_right` (Mathlib.MeasureTheory.Integral.Prod:62) | theorem | 643 | 67 | imported declarations in the kernel |  |
| `UniqueDiffWithinAt.accPt._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:179) | theorem | 630 | 91 | tactic | gcongr |
| `Relation.map_apply_apply._proof_1_1` (Mathlib.Logic.Relation:232) | lemma | 538 | 13 | tactic | grind |
| `tangentConeAt_mono_nhds._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:63) | theorem | 587 | 66 | tactic | gcongr |
| `List.concat_eq_reverse_cons._proof_1_1` (Mathlib.Data.List.Basic:286) | theorem | 531 | 10 | repeat | grind |
| `List.idxOf_append_of_mem._proof_1_1` (Mathlib.Data.List.Basic:575) | theorem | 515 | 16 | tactic | grind |
| `Relation.bicompl_le_of_le_map._proof_1_2` (Mathlib.Logic.Relation:269) | theorem | 512 | 13 | tactic | grind |
| `List.idxOf_append_of_notMem._proof_1_1` (Mathlib.Data.List.Basic:577) | theorem | 526 | 28 | tactic | grind |
| `Nat.lt_div_mul_self._proof_1_1` (Init.Data.Nat.Div.Lemmas:91) | theorem | 513 | 21 | tactic | omega |
| `Sum.instLawfulMonad_mathlib` (Mathlib.Control.Basic:179) | instance | 504 | 21 | repeat |  |
| `groupCohomology.map_cochainsFunctor_shortExact._simp_1_1` (Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence:48) | lemma | 592 | 126 | imported declarations in the kernel |  |
| `ProbabilityTheory.Kernel.integral_integral_indicator` (Mathlib.Probability.Kernel.SetIntegral:27) | lemma | 494 | 28 | imported declarations in the kernel |  |
| `MeasureTheory.MeasurePreserving.comp_right_iff` (Mathlib.Dynamics.Ergodic.MeasurePreserving:127) | theorem | 514 | 50 | tactic | convert |
| `irrefl_iff_le_ne._proof_1_1` (Mathlib.Logic.Relation:83) | theorem | 461 | 10.0 | tactic | grind |
| `Nat.mod_add_mod_lt_of_add_mod_eq_sub_one._proof_1_1` (Init.Data.Nat.Div.Lemmas:184) | theorem | 465 | 35 | tactic | omega |
| `InformationTheory.concatFn.eq_1` (Mathlib.InformationTheory.Coding.KraftMcMillan:49) | lemma | 491 | 62 | macro code |  |
| `FormalMultilinearSeries.id.match_1` (Mathlib.Analysis.Analytic.Composition:339) | def | 482 | 69 | imported declarations in the kernel |  |
| `refl_iff_eq_le._proof_1_1` (Mathlib.Logic.Relation:77) | theorem | 419 | 11 | tactic | grind |
| `Function.LeftInverse.cast_eq._proof_1_1` (Mathlib.Logic.Function.Basic:1233) | theorem | 400 | 7.3 | repeat | grind |
| `dite_dite_comm._proof_1_1` (Mathlib.Basic.Logic.Basic:985) | theorem | 403 | 17 | tactic | grind |
| `Nat.lt_of_div_eq_zero._proof_1_1` (Init.Data.Nat.Div.Lemmas:76) | theorem | 381 | 13 | tactic | omega |
| `Nat.div_le_iff_le_mul._proof_1_1` (Init.Data.Nat.Div.Lemmas:59) | theorem | 370 | 23 | tactic | omega |
| `IntermediateField.algebraAdjoinAdjoin.algebraMap_eq_gen_self` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:43) | theorem | 364 | 20 | macro code |  |
| `List.tail_append_singleton_of_ne_nil._proof_1_1` (Mathlib.Data.List.Basic:437) | theorem | 368 | 24 | tactic | grind |
| `Nat.add_mod_eq_sub._proof_1_1` (Init.Data.Nat.Div.Lemmas:47) | theorem | 360 | 21 | tactic | omega |
| `FormalMultilinearSeries.applyComposition_apply_prod` (Mathlib.Analysis.Analytic.Composition:169) | theorem | 385 | 52 | macro code |  |
| `Relation.comp_iff._proof_1_1` (Mathlib.Logic.Relation:170) | theorem | 338 | 8.5 | tactic | grind |
| `Nat.div_lt_of_lt._proof_1_1` (Init.Data.Nat.Div.Lemmas:199) | theorem | 327 | 21 | tactic | omega |
| `Mathlib.Tactic.CategoryTheory.ToApp.catAppSimp` (Mathlib.Tactic.CategoryTheory.ToApp:38) | def | 284 | 12 | macro code |  |
| `apply_ite_left._proof_1_1` (Mathlib.Basic.Logic.Basic:973) | theorem | 274 | 7.4 | repeat | grind |
| `List.flatMap_congr` (Mathlib.Data.List.Basic:709) | theorem | 282 | 17 | kernel per `addDecl` |  |
| `xor_not_not._proof_1_1` (Mathlib.Basic.Logic.Basic:327) | theorem | 267 | 8.7 | tactic | grind |
| `groupCohomology.cocyclesMkOfCompEqD._proof_1` (Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence:110) | abbrev | 365 | 115 | own elaboration |  |
| `Matroid.spanning_iff_ground_subset_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:841) | lemma | 266 | 20 | tactic |  |
| `xor_not_left._proof_1_1` (Mathlib.Basic.Logic.Basic:323) | theorem | 254 | 9.6 | tactic | grind |
| `Equiv.subtypeEquiv_trans._proof_1` (Mathlib.Logic.Equiv.Basic:286) | theorem | 248 | 13 | tactic |  |
| `xor_not_right._proof_1_1` (Mathlib.Basic.Logic.Basic:325) | theorem | 243 | 8.9 | tactic | grind |
| `CategoryTheory.ObjectProperty.instContainsZeroTopOfHasZeroObject` (Mathlib.CategoryTheory.ObjectProperty.ContainsZero:59) | instance | 242 | 13 | macro code |  |
| `Subalgebra.IsAlgebraic.toIntermediateField._proof_1` (Mathlib.FieldTheory.IntermediateField.Algebraic:28) | def | 248 | 26 | macro code |  |
| `xor_self._proof_1_1` (Mathlib.Basic.Logic.Basic:321) | theorem | 224 | 9.1 | repeat | grind |
| `range_pow_padicValNat_subset_divisors._simp_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:555) | theorem | 232 | 23 | tactic | lia |
| `UniqueFactorizationMonoid.span_notMem_kaplanskySet` (Mathlib.RingTheory.UniqueFactorizationDomain.Kaplansky:66) | theorem | 255 | 46 | macro code |  |
| `Prod.finite_iff.match_1_1` (Mathlib.Basic.Finite.Prod:42) | lemma | 207 | 7.9 | macro code |  |
| `Con.instFunLikeForallProp._proof_1` (Mathlib.GroupTheory.Congruence.Defs:123) | instance | 210 | 19 | macro code |  |
| `MeasureTheory.Measure.IsOpenPosMeasure.comap` (Mathlib.MeasureTheory.Measure.OpenPos:153) | theorem | 208 | 19 | macro code |  |
| `IsEmpty.oriented._proof_1` (Mathlib.LinearAlgebra.Orientation:105) | instance | 222 | 35 | macro code |  |
| `Prop.instDistribLattice._proof_1` (Mathlib.Order.PropInstances:20) | instance | 200 | 13 | macro code |  |
| `Matrix.instNatCastOfZero` (Mathlib.Data.Matrix.Diagonal:127) | instance | 198 | 12 | macro code |  |
| `GroupTopology.instTop._proof_1` (Mathlib.Topology.Algebra.Group.GroupTopology:93) | instance | 199 | 15 | macro code |  |
| `Multiset.esymm_pair_one` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:95) | lemma | 211 | 27 | macro code |  |
| `PositiveLinearMap.ofClass._proof_1` (Mathlib.Algebra.Order.Module.PositiveLinearMap:49) | def | 220 | 40 | macro code |  |
| `Plausible.Rat.shrinkable` (Mathlib.Testing.Plausible.Sampleable:31) | instance | 198 | 19 | macro code |  |
| `ULiftable.symm` (Mathlib.Control.ULiftable:58) | abbrev | 186 | 8.7 | macro code |  |
| `PointedCone.toConvexCone._proof_1` (Mathlib.Geometry.Convex.Cone.Pointed:104) | def | 201 | 26 | macro code |  |
| `computablePred_iff_computable_decide` (Mathlib.Computability.RE:144) | lemma | 206 | 31 | macro code |  |
| `Matrix.J.congr_simp` (Mathlib.LinearAlgebra.SymplecticGroup:100) | def | 211 | 37 | macro code |  |
| `Subfield.rangeOfWType._proof_1` (Mathlib.SetTheory.Cardinal.Subfield:53) | def | 224 | 51 | macro code |  |
| `MvPolynomial.esymm` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:200) | def | 180 | 8.2 | macro code |  |
| `MeasureTheory.MeasurePreserving.add_measure` (Mathlib.Dynamics.Ergodic.MeasurePreserving:180) | theorem | 185 | 15 | macro code |  |
| `FixedBy.subfield._proof_1` (Mathlib.FieldTheory.Fixed:46) | def | 233 | 66 | macro code |  |
| `CompactIccSpace.mk'` (Mathlib.Topology.Order.Compact:61) | lemma | 193 | 36 | macro code |  |
| `xor_false._proof_1_1` (Mathlib.Basic.Logic.Basic:309) | theorem | 167 | 13 | tactic | grind |
| `groupCohomology.mapShortComplex₁._proof_1` (Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence:63) | abbrev | 169 | 23 | imported declarations in the kernel |  |
| `ProbabilityTheory.cond._proof_1` (Mathlib.Probability.ConditionalProbability:70) | def | 158 | 13 | imported declarations in the kernel |  |
| `MeasureTheory.MeasurePreserving` (Mathlib.Dynamics.Ergodic.MeasurePreserving:42) | structure | 163 | 21 | imported declarations in the kernel |  |
| `List.uniqueOfIsEmpty.match_1` (Mathlib.Data.List.Basic:38) | instance | 189 | 52 | macro code |  |
| `xor_comm._proof_1_1` (Mathlib.Basic.Logic.Basic:311) | theorem | 148 | 13 | tactic | grind |
| `List.idxOf_getLast` (Mathlib.Data.List.Basic:620) | theorem | 157 | 25 | kernel per `addDecl` |  |
| `ProbabilityTheory.uniformOn` (Mathlib.Probability.UniformOn:52) | def | 156 | 30 | imported declarations in the kernel |  |
| `Lean.ParserCompiler.CombinatorAttribute` (Lean.ParserCompiler.Attribute:17) | structure | 127 | 5.6 | imported declarations in the kernel |  |
| `Lean.Elab.Recall.mkRecallSuggestion.match_1` (Lean.Elab.Recall:24) | def | 136 | 20 | imported declarations in the kernel |  |
| `List.length_injective_iff` (Mathlib.Data.List.Basic:101) | lemma | 143 | 29 | kernel per `addDecl` | subsingleton |
| `OmegaCompletePartialOrder.ContinuousHom.congr_arg` (Mathlib.Order.OmegaCompletePartialOrder:537) | theorem | 118 | 5.5 | tactic |  |
| `Lean.throwReservedNameNotAvailable` (Lean.ResolveName:26) | def | 122 | 12 | imported declarations in the kernel |  |
| `Set.finite_prod` (Mathlib.Basic.Finite.Prod:177) | theorem | 132 | 22 | tactic | contrapose! |
| `Lean.Meta.Grind.Arith.Linear.initFn._@.Lean.Meta.Tactic.Grind.Arith.Linear.1206742861._hygCtx._hyg.2` (Lean.Meta.Tactic.Grind.Arith.Linear:46) | builtin_initialize | 107 | 1.3 | imported declarations in the kernel |  |
| `Lean.initFn._@.Lean.OriginalConstKind.2239415342._hygCtx._hyg.2` (Lean.OriginalConstKind:16) | builtin_initialize | 98 | 2.4 | imported declarations in the kernel |  |
| `Lean.Meta.Grind.Order.initFn._@.Lean.Meta.Tactic.Grind.Order.2371102220._hygCtx._hyg.2` (Lean.Meta.Tactic.Grind.Order:27) | builtin_initialize | 96 | 1.2 | imported declarations in the kernel |  |
| `GroupTopology` (Mathlib.Topology.Algebra.Group.GroupTopology:34) | structure | 118 | 24 | own elaboration |  |
| `FixedBy.subfield.eq_1` (Mathlib.FieldTheory.Fixed:100) | def | 149 | 57 | own elaboration |  |
| `ProbabilityTheory.finite_of_uniformOn_ne_zero` (Mathlib.Probability.UniformOn:77) | theorem | 110 | 20 | macro code |  |
| `MeasureTheory.Measure.IsOpenPosMeasure` (Mathlib.MeasureTheory.Measure.OpenPos:38) | class | 112 | 24 | imported declarations in the kernel |  |
| `Lean.Meta.isCanonicalInstance._sparseCasesOn_1` (Mathlib.Util.DelabNonCanonical:23) | def | 95 | 7.2 | imported declarations in the kernel |  |
| `FirstOrder.Field.eqZero.eq_1` (Mathlib.ModelTheory.Algebra.Field.CharP:40) | theorem | 120 | 36 | imported declarations in the kernel |  |
| `Lean.Elab.Tactic.getMainTarget''` (Mathlib.Lean.Elab.Tactic.Basic:19) | def | 90 | 6.7 | imported declarations in the kernel |  |
| `Lean.AttrM` (Lean.Attributes:20) | abbrev | 83 | 0.6 | imported declarations in the kernel |  |
| `Xor.or._proof_1_1` (Mathlib.Basic.Logic.Basic:329) | theorem | 85 | 4.4 | tactic | grind |
| `Lean.initFn._@.Lean.Modifiers.2938752216._hygCtx._hyg.2` (Lean.Modifiers:15) | builtin_initialize | 82 | 1.9 | imported declarations in the kernel |  |
| `Lean.MVarId.let` (Mathlib.Lean.Meta:23) | def | 89 | 11 | imported declarations in the kernel |  |
| `Relation.ReflTransGen.cases_head_iff` (Mathlib.Logic.Relation:529) | theorem | 87 | 9.6 | tactic |  |
| `Lean.errorExplanationExt.match_1` (Lean.ErrorExplanation:53) | builtin_initialize | 81 | 5.4 | imported declarations in the kernel |  |
| `Lean.Elab.Command.withWeakNamespace` (Mathlib.Util.WithWeakNamespace:32) | def | 82 | 6.9 | imported declarations in the kernel |  |
| `Lean.isAutoDeclOrPrivate_Internal._sparseCasesOn_1` (Lean.AutoDecl:20) | def | 98 | 24 | imported declarations in the kernel |  |
| `OmegaCompletePartialOrder.Chain` (Mathlib.Order.OmegaCompletePartialOrder:68) | structure | 91 | 18 | own elaboration |  |
| `setOfPred_liouville_eq_iInter_iUnion._simp_1_1` (Mathlib.NumberTheory.Transcendental.Liouville.Residual:27) | theorem | 128 | 56 | imported declarations in the kernel |  |
| `Mathlib.Tactic.Polynomial.initFn._@.Mathlib.Tactic.Polynomial.Core.131907669._hygCtx._hyg.2` (Mathlib.Tactic.Polynomial.Core:28) | initialize | 85 | 14 | imported declarations in the kernel |  |
| `Plausible.InjectiveFunction` (Mathlib.Testing.Plausible.Functions:146) | inductive | 83 | 12 | own elaboration |  |
| `Lean.initFn._@.Lean.ProjFns.2268652983._hygCtx._hyg.2` (Lean.ProjFns:30) | builtin_initialize | 71 | 1.3 | imported declarations in the kernel |  |
| `Lean.MessageData.visitTraceNodesM._auto_1` (Mathlib.Tactic.DefEqAbuse:75) | def | 86 | 17 | imported declarations in the kernel |  |
| `LinearMap.rank_diagonal` (Mathlib.LinearAlgebra.Matrix.Diagonal:81) | theorem | 125 | 55 | imported declarations in the kernel |  |
| `DFA` (Mathlib.Computability.DFA:57) | structure | 85 | 16 | own elaboration |  |
| `Lean.initFn._@.Lean.AuxRecursor.3890270560._hygCtx._hyg.2` (Lean.AuxRecursor:26) | builtin_initialize | 67 | 1.4 | imported declarations in the kernel |  |
| `Matrix.proj_diagonal` (Mathlib.LinearAlgebra.Matrix.Diagonal:37) | theorem | 107 | 41 | imported declarations in the kernel |  |
| `nat_log_eq_padicValNat_iff._proof_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:527) | lemma | 79 | 15 | tactic | lia |
| `Lean.namespacesExt._sparseCasesOn_1` (Lean.Namespace:20) | builtin_initialize | 89 | 26 | imported declarations in the kernel |  |
| `Matrix.J_inv` (Mathlib.LinearAlgebra.SymplecticGroup:82) | theorem | 80 | 18 | imported declarations in the kernel |  |
| `Lean.Meta.RefinedDiscrTree.withTreeCtx` (Mathlib.Lean.Meta.RefinedDiscrTree:110) | def | 65 | 7.8 | imported declarations in the kernel |  |
| `ExteriorAlgebra.ι` (Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:67) | abbrev | 72 | 17 | imported declarations in the kernel |  |
| `Lean.initFn._@.Lean.Class.903839608._hygCtx._hyg.2` (Lean.Class:66) | builtin_initialize | 57 | 2.5 | imported declarations in the kernel |  |
| `AlgEquiv.fintype._proof_1` (Mathlib.FieldTheory.Fixed:323) | instance | 80 | 26 | imported declarations in the kernel |  |
| `Lean.Compiler.LCNF.Renaming` (Lean.Compiler.LCNF.Renaming:14) | abbrev | 54 | 0.9 | imported declarations in the kernel |  |
| `Std.Async.ContextAsync` (Std.Async.ContextAsync:23) | abbrev | 52 | 0.9 | imported declarations in the kernel |  |
| `Lean.SubExpr.PosMap` (Lean.SubExpr:173) | abbrev | 50 | 1.0 | imported declarations in the kernel |  |
| `Std.Http.Protocol.H1.Message.Head` (Std.Http.Protocol.H1.Message:51) | def | 50 | 1.1 | imported declarations in the kernel |  |
| `Std.DTreeMap.iter` (Std.Data.DTreeMap.Iterator:18) | def | 50 | 2.0 | imported declarations in the kernel |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastUmod.match_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Umod:27) | def | 64 | 17 | macro code |  |
| `ExteriorAlgebra` (Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:58) | abbrev | 67 | 21 | imported declarations in the kernel |  |
| `Rep.indToCoindAux._proof_1` (Mathlib.RepresentationTheory.FiniteIndex:41) | def | 85 | 40 | imported declarations in the kernel |  |
| `Lean.Compiler.LCNF.Param.applyRenaming._sparseCasesOn_1` (Lean.Compiler.LCNF.Renaming:19) | def | 47 | 3.9 | imported declarations in the kernel |  |
| `Mathlib.Tactic.modifyMetavarDecl.match_1` (Mathlib.Util.Tactic:25) | def | 59 | 18 | imported declarations in the kernel |  |
| `FirstOrder.Field.eqZero` (Mathlib.ModelTheory.Algebra.Field.CharP:35) | def | 57 | 20 | imported declarations in the kernel |  |
| `AddCon` (Mathlib.GroupTheory.Congruence.Defs:60) | structure | 55 | 18 | own elaboration |  |
| `MeasureTheory.Measure.eqOn_open_of_ae_eq._simp_1_1` (Mathlib.MeasureTheory.Measure.OpenPos:113) | theorem | 72 | 35 | imported declarations in the kernel |  |
| `IntermediateField.algebra_adjoin_le_adjoin` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:30) | theorem | 54 | 18 | imported declarations in the kernel |  |
| `PointedCone._proof_1` (Mathlib.Geometry.Convex.Cone.Pointed:32) | abbrev | 49 | 15 | imported declarations in the kernel |  |
| `PerfectRing.one` (Mathlib.FieldTheory.Perfect:55) | instance | 55 | 21 | own elaboration |  |
| `CategoryTheory.Bundled` (Mathlib.CategoryTheory.ConcreteCategory.Bundled:35) | structure | 42 | 8.9 | own elaboration |  |
| `MvPolynomial.IsSymmetric` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:109) | def | 40 | 7.9 | imported declarations in the kernel |  |
| `Orientation._proof_1` (Mathlib.LinearAlgebra.Orientation:49) | abbrev | 50 | 20 | imported declarations in the kernel |  |
| `MeasureTheory.MeasurePreserving.restrict_image_emb` (Mathlib.Dynamics.Ergodic.MeasurePreserving:86) | theorem | 38 | 8.8 | own elaboration |  |
| `Lean.ErrorExplanation.summaryWithSeverity` (Lean.ErrorExplanation:46) | def | 29 | 2.3 | macro code |  |
| `Equiv.Perm.subtypeCongr.congr_simp` (Mathlib.Logic.Equiv.Basic:70) | theorem | 34 | 7.9 | own elaboration |  |
| `Lean.ParserCompiler.CombinatorAttribute.runDeclFor._sparseCasesOn_1` (Lean.ParserCompiler.Attribute:51) | def | 31 | 5.1 | macro code |  |
| `Lean.MVarId.existsi._sparseCasesOn_1` (Mathlib.Lean.Meta:28) | def | 46 | 21 | macro code |  |
| `PointedCone.toConvexCone.eq_1` (Mathlib.Geometry.Convex.Cone.Pointed:114) | theorem | 43 | 18 | own elaboration |  |
| `Lean.Meta.RefinedDiscrTree.findImportMatches.match_1` (Mathlib.Lean.Meta.RefinedDiscrTree:114) | def | 41 | 18 | imported declarations in the kernel |  |
| `UniqueFactorizationMonoid.kaplanskySet` (Mathlib.RingTheory.UniqueFactorizationDomain.Kaplansky:32) | def | 42 | 19 | imported declarations in the kernel |  |
| `IsOpen.measure_eq_zero_iff._simp_1_1` (Mathlib.MeasureTheory.Measure.OpenPos:56) | theorem | 41 | 19 | own elaboration |  |
| `Std.HashSet.Raw.instDecidableEquiv._proof_1` (Std.Data.HashSet.RawDecidableEquiv:22) | def | 28 | 6.4 | imported declarations in the kernel |  |
| `Continuous.bddBelow_range_of_hasCompactMulSupport` (Mathlib.Topology.Order.Compact:336) | theorem | 40 | 19 | own elaboration |  |
| `ProbabilityTheory.cond_isProbabilityMeasure_of_finite._simp_1_1` (Mathlib.Probability.ConditionalProbability:151) | theorem | 37 | 16 | own elaboration |  |
| `MeasureTheory.VectorMeasure.AbsolutelyContinuous` (Mathlib.MeasureTheory.VectorMeasure.Relations:43) | def | 38 | 17 | imported declarations in the kernel |  |
| `Lean.ConstantInfo.value!` (Lean.Declaration:502) | def | 26 | 5.7 | macro code |  |
| `Set.Ico_disjoint_Ico_same` (Mathlib.Order.Interval.Set.Disjoint:56) | theorem | 26 | 7.8 | imported declarations in the kernel |  |
| `Lean.CollectLevelParams.State` (Lean.Util.CollectLevelParams:17) | structure | 25 | 8.0 | imported declarations in the kernel |  |
| `Lean.isAuxRecursorWithSuffix._sparseCasesOn_1` (Lean.AuxRecursor:39) | def | 20 | 2.9 | macro code |  |
| `Lean.SubExpr.Pos.fromString?._sparseCasesOn_1` (Lean.SubExpr:130) | def | 23 | 6.1 | imported declarations in the kernel |  |
| `Prop.le_total` (Mathlib.Order.PropInstances:47) | instance | 26 | 9.0 | own elaboration |  |
| `Matroid.ground_subset_closure_iff._simp_1_1` (Mathlib.Combinatorics.Matroid.Closure:158) | lemma | 25 | 8.8 | imported declarations in the kernel |  |
| `Lean.registerInternalExceptionId` (Lean.InternalExceptionId:24) | def | 21 | 5.1 | macro code |  |
| `Subgroup.comap_center_subst` (Mathlib.GroupTheory.Nilpotent:823) | theorem | 28 | 12 | imported declarations in the kernel |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.ExtractTarget` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:28) | structure | 25 | 11 | imported declarations in the kernel |  |
| `PointedCone.ext` (Mathlib.Geometry.Convex.Cone.Pointed:123) | lemma | 24 | 11 | imported declarations in the kernel |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.OverflowInput` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Carry:30) | structure | 23 | 10 | imported declarations in the kernel |  |
| `Std.Async.ContextAsync.raceAll._proof_1` (Std.Async.ContextAsync:172) | def | 23 | 11 | macro code |  |
| `IsGδ.setOfPred_liouville` (Mathlib.NumberTheory.Transcendental.Liouville.Residual:38) | theorem | 21 | 10 | imported declarations in the kernel |  |
| `DFA.instInhabited` (Mathlib.Computability.DFA:71) | instance | 21 | 9.8 | own elaboration |  |
| `MvPolynomial.IsSymmetric.neg` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:173) | theorem | 21 | 10 | imported declarations in the kernel |  |
