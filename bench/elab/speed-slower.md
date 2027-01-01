# The commands on which Löb is slower, base 084f0c6

154 modules: the files of `speed.md` and the target files. Every time is the least over all runs in a quiet period, in
milliseconds, without the import. Lean's time is without parsing, compilation and linters.

## What changed since 86ec84a

7224 commands finish on both. Here a command that reports a missing generated declaration still counts as not finished.

### Slower: 7

| Command | Kind | Before | Now | Lean | File | Merge |
| --- | --- | --- | --- | --- | --- | --- |
| `xor_true._proof_1_1` (Mathlib.Basic.Logic.Basic:307) | theorem | 6735 | 28572 | 19 | 12506 → 33721 | 661ccc28 Merge branch 'elab/commands' into elab/base |
| `MeasureTheory.Integrable.of_comp_snd._simp_1_1` (Mathlib.MeasureTheory.Integral.Prod:310) | theorem | 20917 | 37183 | 808 | 40696 → 47940 | 558a3d94 Merge branch 'elab/integration' into elab/base |
| `Mathlib.Tactic.CategoryTheory.ToApp.toNatTrans_congr` (Mathlib.Tactic.CategoryTheory.ToApp:95) | lemma | 6733 | 21708 | 10 | 6972 → 21884 | 8061825e Merge branch 'elab/match' into elab/base |
| `ProbabilityTheory.uniformOn_pi._simp_1_1` (Mathlib.Probability.UniformOn:220) | lemma | 4720 | 12172 | 98 | 5317 → 12705 | 3d058f99 Merge branch 'elab/integration' into elab/base |
| `Function.LeftInverse.cast_eq._proof_1_1` (Mathlib.Logic.Function.Basic:1233) | theorem | 443 | 3842 | 6.9 | 12671 → 11143 | 3d058f99 Merge branch 'elab/integration' into elab/base |
| `Matroid.spanning_iff_ground_subset_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:841) | lemma | 325 | 1379 | 18 | 3302 → 3626 | 9ea1b391 Merge branch 'elab/mathlib-tactics' into elab/base |
| `zero_mem_tangentConeAt` (Mathlib.Analysis.Calculus.TangentCone.Basic:147) | theorem | 820 | 1305 | 52 | 14417 → 11574 | 558a3d94 Merge branch 'elab/integration' into elab/base |


The commands that finish on both take 675 → 584 s in sum. The merge is the first one on the base at which the command is slow. For
`xor_true`, old and new base ran next to it. The other six were measured in quiet periods against a commit without
the change:

| Command | Without | With |
| --- | --- | --- |
| `zero_mem_tangentConeAt` | 839 (b4623a4) | 1278 (558a3d9) |
| `Integrable.of_comp_snd` | 18500 (b4623a4) | 33026 (558a3d9) |
| `LeftInverse.cast_eq` | 310 (9c3d5c1) | 2896 (3d058f9) |
| `uniformOn_pi` | 3477 (9c3d5c1) | 9961 (3d058f9) |
| `spanning_iff_ground_subset_closure` | 332 (f8a56aa) | 986 (9ea1b39) |
| `toNatTrans_congr` | 88 (ca18056) | 18570 (8061825) |

"Without" is the commit directly before the merge on the base. In all seven files earlier commands finish only since that
same merge, and that is what the command pays for:

- `uniformOn_pi` did not get slower in truth. Before the merge, line 176 of the file started the machine and then failed. Now that line
  needs no machine, and `uniformOn_pi` is the first command that starts it. This table does not show such moves, because
  it has no times of commands that fail; *File* does not count them either.
- In the other six the machine takes most of the time to repeat earlier commands of the file, among them those that
  finish only now.

None of the merges made the tactics themselves slower; the repetition is what costs. What one such command costs, in small
files with the same `grind` theorem at the end (084f0c6, quiet, one run):

| Before the theorem | Repeating | The theorem in all |
| --- | --- | --- |
| nothing | under 50 | 2130 |
| `open Lean Meta Simp` and two small theorems | 57 | 2146 |
| one `library_note` | 1360 | 3582 |
| the same `open` and theorems, and `simproc_decl eqComm` of `Mathlib.Basic.Logic.Basic` | 12298 | 14705 |

### Finish only now: 1057, of them 179 over 100 ms and over 2 times Lean

They are in the list at the end.

### Do not finish any more: 87, from two causes

| Command | What stops it on 084f0c6 | Since | Lost | On 463c307 |
| --- | --- | --- | --- | --- |
| `structure Environment` (Lean.Environment:543) | `unknown identifier: VisibilityMap (private)` | 661ccc2 (`elab/commands`) | 77, all in this file | all 77 finish |
| `ExteriorAlgebra.ιMulti` (Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:266) | `unsupported: Mathlib.Tactic.wlog` | f8a56aa (`attr/simps`) | 10, this one and nine that use it | still lost |

`Mathlib.Geometry.Convex.Cone.Pointed`:30 is not lost. Since 3d058f9 the driver reports that it cannot make the pretty
printer that `local notation3` generates; before, this gap passed without a message.

## Above twice Lean's time: 581

1215 s against 28 s in Lean. 99 of them have `grind` in their text and take 277 s. The parts were measured
with `speed_trace.py` on a busy machine; a command belongs to its largest part.

| Largest part | | Commands | Löb | Lean |
| --- | --- | --- | --- | --- |
| `vm_sync` | the machine repeats earlier commands of the file | 83 | 525.2 s | 3.68 s |
| `vm_tactic` | a compiled tactic in the interpreter | 218 | 424.5 s | 15.51 s |
| `vm_start` | the start of the machine | 39 | 236.2 s | 2.46 s |
| `native` | Löb's own elaboration | 48 | 14.1 s | 3.61 s |
| `kernel_import` | the kernel on imported declarations | 143 | 9.9 s | 2.19 s |
| `macro_code` | compiled code of macros, decoded at the first use | 48 | 4.9 s | 0.99 s |
| `copies` | copies of the state for a command that can fall back to the machine | 1 | 0.4 s | 0.02 s |
| `vm_kernel` | a new kernel for each declaration in the machine | 1 | 0.1 s | 0.02 s |

The 409 over 100 ms. *Tactics* are the words in the text of the command that start the machine; an empty cell means that
none of the common ones is there.

| Command | Kind | Löb | Lean | Largest part | Tactics |
| --- | --- | --- | --- | --- | --- |
| `IntermediateField.fg_top_iff.match_1_1` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:91) | lemma | 52404 | 425 | vm_sync |  |
| `MeasureTheory.Integrable.of_comp_snd._simp_1_1` (Mathlib.MeasureTheory.Integral.Prod:310) | theorem | 37183 | 808 | vm_sync | aesop |
| `Algebra.finite_of_essFiniteType_of_isAlgebraic._simp_1_1` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:182) | lemma | 33717 | 29 | vm_sync |  |
| `Subgroup.nilpotent_iff_finite_ascending_central_series` (Mathlib.GroupTheory.Nilpotent:323) | theorem | 28222 | 27 | vm_sync |  |
| `PointedCone.congr_simp` (Mathlib.Geometry.Convex.Cone.Pointed:364) | theorem | 27194 | 128 | vm_sync | aesop |
| `ProbabilityTheory.inter_pos_of_cond_ne_zero` (Mathlib.Probability.ConditionalProbability:229) | theorem | 27029 | 52 | vm_sync | convert |
| `xor_true._proof_1_1` (Mathlib.Basic.Logic.Basic:307) | theorem | 24390 | 19 | vm_sync | grind |
| `Matroid.subtypeClosure._proof_2` (Mathlib.Combinatorics.Matroid.Closure:112) | def | 24142 | 370 | vm_tactic | aesop, convert |
| `Mathlib.Tactic.CategoryTheory.ToApp.toNatTrans_congr` (Mathlib.Tactic.CategoryTheory.ToApp:95) | lemma | 20682 | 10 | vm_sync |  |
| `SymplecticGroup.fromBlocks_mem_iff._simp_1_1` (Mathlib.LinearAlgebra.SymplecticGroup:225) | theorem | 19249 | 348 | vm_tactic | grind |
| `List.erase_getElem._proof_1_1` (Mathlib.Data.List.Basic:1044) | theorem | 16159 | 291 | vm_tactic | grind |
| `Subgroup.map_isMulCommutative` (Mathlib.Algebra.Group.Subgroup.Map:375) | instance | 15810 | 32 | vm_sync |  |
| `IntermediateField.eq_of_le_of_finrank_le''` (Mathlib.FieldTheory.IntermediateField.Algebraic:87) | theorem | 15904 | 406 | vm_tactic | nlinarith |
| `Relation.Join.eq_1` (Mathlib.Logic.Relation:942) | theorem | 13563 | 167 | vm_tactic | grind |
| `Module.Basis.orientation_unitsSMul` (Mathlib.LinearAlgebra.Orientation:175) | theorem | 13366 | 96 | vm_sync | norm_cast |
| `Equiv.equivEmpty.congr_simp` (Mathlib.SetTheory.Cardinal.SchroederBernstein:45) | theorem | 12587 | 191 | vm_tactic | grind, gcongr |
| `ProbabilityTheory.uniformOn_pi._simp_1_1` (Mathlib.Probability.UniformOn:220) | lemma | 12172 | 98 | vm_start | lift |
| `MeasureTheory.MeasurePreserving.exists_mem_iterate_mem_of_measure_univ_lt_mul_measure` (Mathlib.Dynamics.Ergodic.MeasurePreserving:210) | theorem | 11927 | 79 | vm_sync | wlog |
| `GroupTopology.instBot._proof_1` (Mathlib.Topology.Algebra.Group.GroupTopology:103) | instance | 11693 | 29 | vm_sync | fun_prop |
| `Group.nilpotent_of_surjective` (Mathlib.GroupTheory.Nilpotent:765) | theorem | 11502 | 26 | vm_sync |  |
| `Lean.Data.Trie.matchPrefix._auto_1` (Lean.Data.Trie:168) | def | 11159 | 23 | vm_sync | omega |
| `MvPolynomial.support_esymm''._simp_1_1` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:258) | theorem | 11010 | 148 | vm_sync | simp_all |
| `OpenPartialHomeomorph.mk.congr_simp` (Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear:72) | theorem | 10909 | 69 | vm_start |  |
| `PositiveLinearMap.toLinearMap_injective` (Mathlib.Algebra.Order.Module.PositiveLinearMap:139) | lemma | 10816 | 13 | vm_sync | congrm |
| `MonoidHom.map_frobeniusEquiv_symm._simp_1_1` (Mathlib.FieldTheory.Perfect:233) | theorem | 10462 | 21 | vm_sync |  |
| `iUnion_Iic_of_not_bddAbove_range` (Mathlib.Order.Interval.Set.Disjoint:264) | theorem | 10068 | 18 | vm_sync | gcongr |
| `FormalMultilinearSeries.applyComposition_ones._proof_1_1` (Mathlib.Analysis.Analytic.Composition:107) | theorem | 10041 | 84 | vm_start | lia, congrm |
| `Group.IsNilpotent.inf_center_ne_bot_of_normal._proof_1_1` (Mathlib.GroupTheory.Nilpotent:1041) | theorem | 10163 | 231 | vm_tactic | grind |
| `Subgroup.upperCentralSeriesStep._simp_1` (Mathlib.GroupTheory.Nilpotent:96) | def | 10047 | 181 | vm_start | convert |
| `InformationTheory.rnDeriv_compProd_mul_log_eq_mul_add` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:102) | lemma | 9757 | 45 | vm_start | filter_upwards |
| `Equiv.Perm.subtypeCongr.eq_def` (Mathlib.Logic.Equiv.Basic:96) | theorem | 9707 | 44 | vm_tactic | grind |
| `PointedCone.toSubmodule._simp_1` (Mathlib.Geometry.Convex.Cone.Pointed:394) | abbrev | 9821 | 203 | vm_tactic | aesop |
| `MeasureTheory.MeasurePreserving.comp_left_iff` (Mathlib.Dynamics.Ergodic.MeasurePreserving:121) | theorem | 9596 | 32 | vm_start | convert |
| `Matrix.submatrix_equiv_eq_diagonal_iff._simp_1_2` (Mathlib.Data.Matrix.Diagonal:430) | theorem | 9401 | 27 | vm_sync |  |
| `SymplecticGroup.symplectic_det` (Mathlib.LinearAlgebra.SymplecticGroup:149) | theorem | 9233 | 43 | vm_start |  |
| `setOfPred_liouville_eq_irrational_inter_iInter_iUnion` (Mathlib.NumberTheory.Transcendental.Liouville.Residual:47) | theorem | 8958 | 53 | vm_start | norm_cast |
| `OmegaCompletePartialOrder.ContinuousHom.congr_fun` (Mathlib.Order.OmegaCompletePartialOrder:534) | theorem | 8782 | 8.9 | vm_sync |  |
| `InformationTheory.concatFn_length_mem_Icc._proof_1_1` (Mathlib.InformationTheory.Coding.KraftMcMillan:77) | lemma | 8884 | 146 | vm_start | grind, bound |
| `Convexity.StdSimplex.topologicalSpaceInduced.continuous_map` (Mathlib.Geometry.Convex.ConvexSpace.Topology:70) | lemma | 8627 | 12 | vm_sync | fun_prop |
| `OmegaCompletePartialOrder.Chain.pair.match_1` (Mathlib.Order.OmegaCompletePartialOrder:147) | def | 8618 | 134 | vm_tactic | aesop |
| `Con.toSetoid_injective` (Mathlib.GroupTheory.Congruence.Defs:117) | lemma | 8069 | 25 | vm_sync | congr! |
| `Metric.measure_closedBall_pos_iff` (Mathlib.MeasureTheory.Measure.OpenPos:219) | lemma | 7852 | 16 | vm_start | contrapose! |
| `Relator.RightUnique.eq_1` (Mathlib.Logic.Relation:535) | theorem | 7971 | 137 | vm_tactic | grind |
| `ProbabilityTheory.sum_meas_smul_cond_fiber._simp_1_1` (Mathlib.Probability.ConditionalProbability:297) | lemma | 7953 | 163 | vm_tactic | aesop |
| `MeasureTheory.Measure.integrable_measure_prodMk_left._simp_1_1` (Mathlib.MeasureTheory.Integral.Prod:102) | theorem | 7804 | 87 | vm_start | filter_upwards, convert |
| `Matroid.IsFlat.iInter` (Mathlib.Combinatorics.Matroid.Closure:103) | lemma | 7774 | 87 | vm_start | convert |
| `Convexity.StdSimplex.topologicalSpaceInduced.continuous_map_weights_apply` (Mathlib.Geometry.Convex.ConvexSpace.Topology:51) | lemma | 7448 | 82 | vm_start | fun_prop |
| `Matroid.Indep.union_indep_iff_forall_notMem_closure_right` (Mathlib.Combinatorics.Matroid.Closure:698) | lemma | 7390 | 108 | vm_tactic |  |
| `Con.instCompleteLattice._proof_1` (Mathlib.GroupTheory.Congruence.Defs:357) | instance | 7265 | 64 | vm_sync | tauto |
| `Sum.instLawfulFunctor_mathlib` (Mathlib.Control.Basic:176) | instance | 6944 | 8.0 | vm_sync | casesm |
| `List.cons_sublist_cons'._proof_1_1` (Mathlib.Data.List.Basic:524) | lemma | 6997 | 130 | vm_tactic | grind |
| `Composition.length_sigmaCompositionAux` (Mathlib.Analysis.Analytic.Composition:1102) | theorem | 6845 | 59 | vm_sync |  |
| `Mathlib.Tactic.CategoryTheory.ToApp.toCatExpr._sparseCasesOn_1` (Mathlib.Tactic.CategoryTheory.ToApp:48) | def | 6993 | 295 | vm_start | bound |
| `IntermediateField.sup_toSubalgebra_of_isAlgebraic_right._simp_1_1` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:219) | theorem | 6785 | 281 | vm_tactic |  |
| `padicValRat.defn.match_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:206) | theorem | 6551 | 188 | vm_start |  |
| `Multiset.pow_smul_esymm` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:85) | lemma | 6410 | 58 | vm_start |  |
| `DFA.evalFrom_split._proof_1_1` (Mathlib.Computability.DFA:129) | theorem | 6378 | 114 | vm_start | omega, wlog |
| `OmegaCompletePartialOrder.Chain.pair.congr_simp` (Mathlib.Order.OmegaCompletePartialOrder:157) | lemma | 6197 | 52 | vm_sync | aesop |
| `Filter.Tendsto.atTop_mul_pos` (Mathlib.Topology.Algebra.Order.Field:36) | theorem | 6136 | 40 | vm_start | filter_upwards, order |
| `Equiv.subtypeEquiv_symm._proof_1` (Mathlib.Logic.Equiv.Basic:281) | theorem | 6009 | 12 | vm_sync | grind |
| `Matrix.diagonal.congr_simp` (Mathlib.Data.Matrix.Diagonal:68) | theorem | 5872 | 16 | vm_start |  |
| `OmegaCompletePartialOrder.Chain.instFunLikeNat._proof_1` (Mathlib.Order.OmegaCompletePartialOrder:79) | instance | 5876 | 44 | vm_start | congr! |
| `ApplicativeTransformation.ext._proof_1_1` (Mathlib.Control.Traversable.Basic:120) | theorem | 5833 | 17 | vm_start | grind |
| `instCompactIccSpaceOrderDual` (Mathlib.Topology.Order.Compact:70) | instance | 5852 | 42 | vm_start |  |
| `Filter.EventuallyConst.of_monotone_of_lt_cof` (Mathlib.SetTheory.Cardinal.EventuallyConst:37) | theorem | 5743 | 70 | vm_start | contrapose!, by_contra!, lift |
| `Equiv.finite_right` (Mathlib.Basic.Finite.Prod:62) | instance | 5679 | 6.5 | vm_start | convert |
| `FormalMultilinearSeries.id_apply_of_one_lt` (Mathlib.Analysis.Analytic.Composition:362) | theorem | 5594 | 20 | vm_sync |  |
| `FormalMultilinearSeries.comp_id._proof_1_1` (Mathlib.Analysis.Analytic.Composition:373) | theorem | 5778 | 366 | vm_tactic | congrm |
| `Matroid.restrict_closure_eq'._simp_1_1` (Mathlib.Combinatorics.Matroid.Closure:977) | lemma | 5514 | 127 | vm_tactic | tauto |
| `mul_padicValNat_le` (Mathlib.NumberTheory.Padics.PadicVal.Defs:82) | theorem | 5380 | 46 | vm_start | bound |
| `List.mem_getLast?_eq_getLast.match_1_1` (Mathlib.Data.List.Basic:338) | theorem | 5271 | 155 | vm_tactic | grind |
| `ComputablePred.decide` (Mathlib.Computability.RE:136) | lemma | 5130 | 34 | vm_start | convert |
| `Relation.iff_comp._proof_1_1` (Mathlib.Logic.Relation:166) | theorem | 5068 | 15 | vm_sync | grind |
| `List.length_eq_succ_iff._proof_1_1` (Mathlib.Data.List.Basic:97) | theorem | 5082 | 51 | vm_start | grind |
| `List.monotone_filter_right._proof_1_1` (Mathlib.Data.List.Basic:976) | theorem | 5111 | 100 | vm_tactic | grind |
| `Set.infinite_prod._simp_1_1` (Mathlib.Basic.Finite.Prod:167) | theorem | 5019 | 27 | vm_sync | by_contra! |
| `MeasureTheory.MeasurePreserving.measure_symmDiff_preimage_iterate_le` (Mathlib.Dynamics.Ergodic.MeasurePreserving:197) | lemma | 5017 | 86 | vm_tactic |  |
| `tangentConeAt_mono._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:31) | theorem | 4888 | 33 | vm_start | gcongr |
| `List.Forall₂.imp` (Mathlib.Data.List.Forall2:35) | theorem | 4719 | 9.7 | vm_start |  |
| `Con.sSup_eq_conGen` (Mathlib.GroupTheory.Congruence.Defs:491) | theorem | 4722 | 65 | vm_sync | congr! |
| `Plausible.TotalFunction.apply_eq_dlookup` (Mathlib.Testing.Plausible.Functions:67) | theorem | 4530 | 38 | vm_start |  |
| `Matroid.IsBase.isBase_insert_sdiff_of_mem_closure` (Mathlib.Combinatorics.Matroid.Closure:671) | lemma | 4419 | 58 | vm_tactic | aesop |
| `MeasureTheory.Integrable.op_fst_snd._simp_1_1` (Mathlib.MeasureTheory.Integral.Prod:261) | theorem | 4562 | 374 | vm_tactic | gcongr |
| `List.mem_dropLast_of_mem_of_ne_getLast._proof_1_1` (Mathlib.Data.List.Basic:381) | theorem | 4258 | 164 | vm_tactic | grind |
| `Function.isConst_iff_exists_forall_eq._proof_1_1` (Mathlib.Logic.Function.Const:65) | theorem | 4088 | 27 | vm_start | grind |
| `Matroid.Spanning.union_right._auto_1` (Mathlib.Combinatorics.Matroid.Closure:863) | lemma | 4066 | 44 | vm_sync |  |
| `GroupTopology.toTopologicalSpace_iInf` (Mathlib.Topology.Algebra.Group.GroupTopology:146) | theorem | 3885 | 18 | vm_sync |  |
| `Function.LeftInverse.cast_eq._proof_1_1` (Mathlib.Logic.Function.Basic:1233) | theorem | 3842 | 6.9 | vm_sync | grind |
| `eventually_residual_liouville._simp_1_1` (Mathlib.NumberTheory.Transcendental.Liouville.Residual:64) | theorem | 4000 | 179 | vm_tactic | lia, norm_cast, push_cast, convert |
| `List.mem_getLast?_append_of_mem_getLast?._proof_1_1` (Mathlib.Data.List.Basic:378) | theorem | 3870 | 154 | vm_tactic | grind |
| `Std.Refl.rel_of_ne_imp._proof_1_1` (Mathlib.Logic.Relation:67) | theorem | 3709 | 23 | vm_start | grind |
| `FormalMultilinearSeries.compAlongComposition_bound` (Mathlib.Analysis.Analytic.Composition:297) | theorem | 3815 | 220 | vm_tactic | gcongr |
| `Function.hfunext._proof_1_1` (Mathlib.Logic.Function.Basic:121) | lemma | 3525 | 18 | vm_start | grind |
| `Lean.Grind.leftInv.congr_simp` (Mathlib.Logic.Function.Basic:247) | lemma | 3550 | 48 | vm_tactic | grind |
| `InformationTheory.integrable_llr_compProd_iff.match_1_1` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:114) | lemma | 3651 | 152 | vm_tactic | fun_prop |
| `Polynomial.roots_expand_pow_map_iterateFrobenius_le._simp_1_1` (Mathlib.FieldTheory.Perfect:360) | theorem | 3541 | 63 | vm_sync | convert |
| `tendsto_nhdsGT_zero_of_comp_inv_tendsto_atTop._proof_1_1` (Mathlib.Topology.Algebra.Order.Field:69) | theorem | 3370 | 38 | vm_tactic | grind, convert |
| `ContMDiffFiberwiseLinear.locality_aux₂` (Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear:148) | theorem | 3537 | 294 | vm_tactic |  |
| `Lean.Omega.LinearCombo.instToString.match_1` (Init.Omega.LinearCombo:52) | instance | 3153 | 4.3 | vm_sync |  |
| `NumberField.Ideal.tendsto_norm_le_and_mk_eq_div_atTop_aux₂._simp_1` (Mathlib.NumberTheory.NumberField.Ideal.Asymptotics:58) | def | 4087 | 953 | native |  |
| `Std.DHashMap.Internal.exists_bucket_of_uset._proof_1` (Std.Data.DHashMap.Internal.Model:104) | theorem | 3197 | 80 | vm_sync | omega |
| `Convexity.StdSimplex.isClosedEmbedding_toFun_comp_weights` (Mathlib.Geometry.Convex.ConvexSpace.Topology:165) | lemma | 2944 | 18 | vm_sync | fun_prop |
| `List.IsSuffix.idxOf_add_length_le._proof_1_1` (Mathlib.Data.List.Basic:601) | theorem | 3020 | 132 | vm_tactic | grind |
| `IsTrans.map._proof_1_1` (Mathlib.Logic.Relation:255) | lemma | 2942 | 59 | vm_tactic | grind |
| `Set.finite_image2._proof_1_1` (Mathlib.Basic.Finite.Prod:233) | lemma | 2706 | 21 | vm_tactic | grind, contrapose! |
| `IsStrictOrderedRing.toContinuousInv₀` (Mathlib.Topology.Algebra.Order.Field:97) | instance | 2615 | 76 | vm_tactic | positivity, filter_upwards |
| `Matroid.Indep.mem_closure_iff'` (Mathlib.Combinatorics.Matroid.Closure:371) | lemma | 2506 | 61 | vm_tactic | aesop |
| `padicValNat_add_le_self._proof_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:513) | lemma | 2600 | 181 | vm_tactic | lia |
| `Matroid.IsBase.spanning_of_superset._auto_1` (Mathlib.Combinatorics.Matroid.Closure:873) | lemma | 2426 | 14 | vm_sync |  |
| `List.getLast_append_of_right_ne_nil._proof_1_1` (Mathlib.Data.List.Basic:310) | theorem | 2497 | 110 | vm_tactic | grind |
| `Function.rec_update._proof_1_1` (Mathlib.Logic.Function.Basic:739) | lemma | 2408 | 34 | vm_tactic |  |
| `tangentConeAt_closure` (Mathlib.Analysis.Calculus.TangentCone.Basic:91) | theorem | 2435 | 75 | vm_tactic |  |
| `List.length_eq_two'._proof_1_1` (Mathlib.Data.List.Basic:121) | theorem | 2449 | 90 | vm_tactic | grind |
| `Plausible.TotalFunction.zeroDefaultSupp.congr_simp` (Mathlib.Testing.Plausible.Functions:99) | def | 2401 | 57 | vm_sync |  |
| `MvPolynomial.rename_psum` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:370) | theorem | 2435 | 93 | vm_tactic |  |
| `Matroid.closure_biInter_eq_biInter_closure_of_biUnion_indep` (Mathlib.Combinatorics.Matroid.Closure:510) | lemma | 2375 | 114 | vm_tactic | convert |
| `Function.update_left_injective._proof_1_1` (Mathlib.Logic.Function.Basic:796) | lemma | 2233 | 38 | vm_tactic | grind |
| `InformationTheory.klDiv_compProd_eq_add._simp_1_1` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:199) | theorem | 2298 | 152 | vm_tactic | ring_nf, continuity |
| `tangentConeAt_mono_field._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:37) | theorem | 2220 | 78 | vm_tactic |  |
| `FormalMultilinearSeries.compChangeOfVariables.eq_1` (Mathlib.Analysis.Analytic.Composition:607) | theorem | 2194 | 73 | vm_tactic | grind |
| `Relation.ReflGen.instIsPreorderOfIsTrans._proof_1` (Mathlib.Logic.Relation:429) | instance | 2121 | 18 | vm_sync | grind |
| `bdd_le_mul_tendsto_zero'` (Mathlib.Topology.Algebra.Order.Field:237) | theorem | 2193 | 92 | vm_tactic | filter_upwards, convert |
| `Matroid.IsBasis.spanning_iff_spanning` (Mathlib.Combinatorics.Matroid.Closure:920) | lemma | 2148 | 50 | vm_tactic |  |
| `List.eq_of_tail_eq_of_dropLast_eq._proof_1_1` (Mathlib.Data.List.Basic:515) | theorem | 2129 | 54 | vm_tactic | grind |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastExtract.match_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Operations.Extract:33) | def | 2166 | 101 | vm_tactic | omega |
| `NumberField.Ideal.tendsto_norm_le_and_mk_eq_div_atTop_aux₁._simp_1_1` (Mathlib.NumberTheory.NumberField.Ideal.Asymptotics:44) | theorem | 2418 | 401 | native |  |
| `Matroid.mem_closure_insert` (Mathlib.Combinatorics.Matroid.Closure:752) | lemma | 2015 | 49 | vm_tactic |  |
| `Std.Internal.instLawfulMemForInIdRangeNat._proof_1` (Std.Internal.ForIn.Lemmas:95) | instance | 2007 | 72 | vm_tactic | omega |
| `Matroid.Spanning.union_left._auto_1` (Mathlib.Combinatorics.Matroid.Closure:860) | lemma | 1971 | 52 | vm_tactic |  |
| `Function.update_eq_update_iff._proof_1_1` (Mathlib.Logic.Function.Basic:792) | lemma | 1950 | 51 | vm_tactic | grind |
| `Relation.map_map._proof_1_1` (Mathlib.Logic.Relation:228) | lemma | 1937 | 48 | vm_tactic | grind |
| `Matroid.spanning_iff_exists_isBase_subset'.match_1_1` (Mathlib.Combinatorics.Matroid.Closure:877) | lemma | 1908 | 49 | vm_tactic |  |
| `List.filterMap.match_1.splitter` (Mathlib.Data.List.Basic:927) | theorem | 1928 | 73 | vm_tactic | grind |
| `Con.comap_comp._proof_1` (Mathlib.GroupTheory.Congruence.Defs:523) | theorem | 1832 | 27 | vm_tactic | grind |
| `List.lookup_graph._proof_1_1` (Mathlib.Data.List.Basic:1174) | lemma | 1806 | 22 | vm_tactic | grind |
| `FormalMultilinearSeries.compAlongComposition_norm` (Mathlib.Analysis.Analytic.Composition:315) | theorem | 1887 | 110 | vm_tactic | positivity |
| `Matroid.closure_spanning_iff._auto_1` (Mathlib.Combinatorics.Matroid.Closure:837) | lemma | 1808 | 31 | vm_sync |  |
| `sub_one_mul_padicValNat_choose_eq_sub_sum_digits._proof_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:688) | theorem | 1874 | 114 | vm_tactic | lia, choose, convert |
| `List.dropLast_eq_nil_iff._proof_1_1` (Mathlib.Data.List.Basic:506) | theorem | 1798 | 52 | vm_tactic | grind |
| `Function.bicompl.eq_1` (Mathlib.Logic.Relation:297) | theorem | 1805 | 60 | vm_tactic | grind |
| `Matroid.closure_iUnion_closure_eq_closure_iUnion._simp_1_1` (Mathlib.Combinatorics.Matroid.Closure:246) | lemma | 2405 | 715 | vm_tactic | convert |
| `Matroid.indep_iff_forall_notMem_closure_sdiff._auto_1` (Mathlib.Combinatorics.Matroid.Closure:605) | lemma | 1721 | 39 | vm_tactic | convert |
| `Std.Tactic.BVDecide.BVExpr.bitblast.mkOverflowBit.match_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Carry:35) | def | 1878 | 200 | vm_start |  |
| `List.getElem_mem_tail._proof_1_1` (Mathlib.Data.List.Basic:499) | theorem | 1666 | 41 | vm_tactic | grind |
| `List.tail_eq_nil_iff._proof_1_1` (Mathlib.Data.List.Basic:503) | theorem | 1651 | 47 | vm_tactic | grind |
| `Relation.map_le_iff_le_onFun._proof_1_1` (Mathlib.Logic.Relation:301) | theorem | 1640 | 47 | vm_tactic | grind |
| `Subgroup.lowerCentralSeries_pi_le` (Mathlib.GroupTheory.Nilpotent:1106) | theorem | 1604 | 28 | vm_sync |  |
| `Matroid.isBasis_union_iff_indep_closure.match_1_1` (Mathlib.Combinatorics.Matroid.Closure:575) | lemma | 1599 | 32 | vm_tactic |  |
| `Matroid.Indep.exists_isBase_subset_spanning` (Mathlib.Combinatorics.Matroid.Closure:936) | lemma | 1636 | 72 | vm_tactic |  |
| `Matroid.Indep.notMem_closure_iff_of_notMem._auto_1` (Mathlib.Combinatorics.Matroid.Closure:392) | lemma | 1581 | 17 | vm_sync |  |
| `Std.WP.WP.wp_econs_bot` (Std.WP.Basic:110) | theorem | 1549 | 7.1 | vm_start |  |
| `dite_ne_left_iff._proof_1_1` (Mathlib.Basic.Logic.Basic:906) | theorem | 1489 | 11 | vm_sync | grind |
| `List.sublist_singleton` (Mathlib.Data.List.Basic:529) | lemma | 1573 | 103 | vm_tactic | aesop |
| `OmegaCompletePartialOrder.ωScottContinuous.apply₂` (Mathlib.Order.OmegaCompletePartialOrder:408) | lemma | 1472 | 14 | vm_sync |  |
| `List.eq_cons_of_length_one._proof_1` (Mathlib.Data.List.Basic:689) | theorem | 1491 | 48 | vm_tactic | grind, lia, convert |
| `Matroid.indep_iff_forall_closure_sdiff_ne.match_1_1` (Mathlib.Combinatorics.Matroid.Closure:685) | lemma | 1461 | 43 | vm_tactic |  |
| `Matroid.Spanning.closure_eq_of_superset` (Mathlib.Combinatorics.Matroid.Closure:856) | lemma | 1461 | 45 | vm_sync |  |
| `List.IsSuffix.idxOf_le._proof_1_1` (Mathlib.Data.List.Basic:596) | theorem | 1475 | 64 | vm_tactic | grind |
| `FiberwiseLinear.target_trans_openPartialHomeomorph` (Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear:84) | theorem | 1485 | 78 | vm_tactic |  |
| `Convexity.StdSimplex.continuous_map` (Mathlib.Geometry.Convex.ConvexSpace.Topology:117) | lemma | 1416 | 62 | vm_tactic | fun_prop, convert, wlog |
| `List.succ_idxOf_lt_length_of_mem_dropLast._proof_1_1` (Mathlib.Data.List.Basic:615) | theorem | 1404 | 55 | vm_tactic | grind |
| `Convexity.StdSimplex.continuous_iff'._proof_1_1` (Mathlib.Geometry.Convex.ConvexSpace.Topology:139) | lemma | 1374 | 34 | vm_tactic | grind |
| `Nat.anyM.loop._f` (Init.Data.Nat.Control:96) | def | 1334 | 12 | vm_sync | omega, order, bound |
| `Relation.map_bicompl_map_eq_map._proof_1_2` (Mathlib.Logic.Relation:342) | theorem | 1344 | 40 | vm_tactic | grind |
| `ContMDiffFiberwiseLinear.locality_aux₁._simp_1_1` (Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear:101) | theorem | 1473 | 182 | vm_tactic | choose |
| `zero_mem_tangentConeAt` (Mathlib.Analysis.Calculus.TangentCone.Basic:147) | theorem | 1305 | 52 | vm_sync | fun_prop |
| `List.ext_getElem?'._proof_1_1` (Mathlib.Data.List.Basic:646) | theorem | 1288 | 42 | vm_tactic | grind |
| `Rep.indToCoind._proof_1` (Mathlib.RepresentationTheory.FiniteIndex:102) | abbrev | 1647 | 404 | native |  |
| `Matroid.IsFlat.closure` (Mathlib.Combinatorics.Matroid.Closure:180) | lemma | 1263 | 26 | vm_sync |  |
| `Function.Injective.ite._proof_1_1` (Mathlib.Basic.Logic.Basic:1026) | theorem | 1264 | 34 | vm_tactic | grind |
| `Relation.comp_assoc._proof_1_2` (Mathlib.Logic.Relation:174) | theorem | 1252 | 31 | vm_tactic | grind |
| `padicValRat.le_padicValRat_add_of_le` (Mathlib.NumberTheory.Padics.PadicVal.Basic:283) | theorem | 1412 | 203 | vm_tactic |  |
| `MeasureTheory.Integrable.integral_prod_left` (Mathlib.MeasureTheory.Integral.Prod:334) | theorem | 1329 | 122 | vm_sync | filter_upwards |
| `FormalMultilinearSeries.compAlongComposition_nnnorm` (Mathlib.Analysis.Analytic.Composition:322) | theorem | 1303 | 98 | vm_tactic | push_cast |
| `Equivalence.eqvGen_iff._proof_1_1` (Mathlib.Logic.Relation:992) | theorem | 1206 | 24 | vm_tactic | grind |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastReplicate.aux1._proof_1_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:33) | theorem | 1190 | 9.9 | vm_start | omega, simp_all |
| `List.eq_of_head?_eq_of_tail_eq._proof_1_1` (Mathlib.Data.List.Basic:509) | theorem | 1201 | 29 | vm_tactic | grind |
| `Matroid.spanning_iff_compl_coindep._auto_1` (Mathlib.Combinatorics.Matroid.Closure:897) | lemma | 1167 | 15 | vm_sync |  |
| `FormalMultilinearSeries.applyComposition_update._simp_1_1` (Mathlib.Analysis.Analytic.Composition:135) | theorem | 1228 | 88 | vm_tactic | convert |
| `Matroid.coindep_iff_closure_compl_eq_ground._auto_1` (Mathlib.Combinatorics.Matroid.Closure:904) | lemma | 1159 | 24 | vm_sync |  |
| `Matroid.spanning_iff_ground_subset_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:841) | lemma | 1121 | 18 | vm_sync |  |
| `Matroid.ext_spanning` (Mathlib.Combinatorics.Matroid.Closure:946) | lemma | 1135 | 42 | vm_tactic |  |
| `Function.Injective.extend_update._proof_1_1` (Mathlib.Logic.Function.Basic:923) | theorem | 1129 | 50 | vm_tactic | grind |
| `Relation.le_onFun_map._proof_1_1` (Mathlib.Logic.Relation:310) | lemma | 1095 | 32 | vm_tactic | grind |
| `List.length_eraseP_add_one._proof_1_1` (Mathlib.Data.List.Basic:1019) | theorem | 1101 | 39 | vm_tactic | grind |
| `Std.Sat.AIG.Ref.cast_eq._proof_1` (Std.Sat.AIG.Lemmas:31) | theorem | 1074 | 13 | vm_start | omega |
| `InformationTheory.integral_llr_compProd_eq_add.match_1_1` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:148) | lemma | 1194 | 155 | vm_tactic | fun_prop, continuity |
| `Matroid.Indep.notMem_closure_iff._auto_1` (Mathlib.Combinatorics.Matroid.Closure:387) | lemma | 1070 | 34 | vm_tactic | tauto |
| `List.length_eraseIdx_add_one._proof_1_1` (Mathlib.Data.List.Basic:1050) | theorem | 1039 | 32 | vm_tactic | grind |
| `tendsto_nhdsLT_zero_of_comp_inv_tendsto_atBot._proof_1_1` (Mathlib.Topology.Algebra.Order.Field:200) | theorem | 1023 | 27 | vm_tactic | grind, convert |
| `Matroid.mem_closure_sdiff_singleton_iff_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:806) | lemma | 1012 | 21 | vm_sync |  |
| `Matroid.isBase_iff_indep_closure_eq` (Mathlib.Combinatorics.Matroid.Closure:443) | lemma | 999 | 23 | vm_sync |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastReplicate.go_get_aux._proof_1_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:55) | theorem | 1053 | 82 | vm_tactic | omega |
| `Relation.bicompl_map_bicompl_eq_bicompl._proof_1_2` (Mathlib.Logic.Relation:351) | theorem | 1002 | 33 | vm_tactic | grind |
| `Relation.map_bicompl_le._proof_1_2` (Mathlib.Logic.Relation:323) | theorem | 1007 | 39 | vm_tactic | grind |
| `Function.update_comm._proof_1_1` (Mathlib.Logic.Function.Basic:783) | theorem | 983 | 24 | vm_tactic | grind |
| `List.idxOf_eq_zero_iff_eq_nil_or_head_eq._proof_1_1` (Mathlib.Data.List.Basic:565) | theorem | 997 | 44 | vm_tactic | grind |
| `List.mem_dropLast_of_mem_of_ne_getLastD._proof_1_1` (Mathlib.Data.List.Basic:385) | theorem | 1000 | 76 | vm_tactic | grind |
| `Matroid.Spanning.exists_isBase_subset` (Mathlib.Combinatorics.Matroid.Closure:890) | lemma | 951 | 29 | vm_tactic |  |
| `Relation.map_onFun_le._proof_1_1` (Mathlib.Logic.Relation:328) | lemma | 940 | 27 | vm_tactic | grind |
| `Matroid.mem_closure_iff_forall_mem_isFlat._auto_1` (Mathlib.Combinatorics.Matroid.Closure:168) | lemma | 929 | 20 | vm_sync |  |
| `OmegaCompletePartialOrder.ωScottContinuous.monotone` (Mathlib.Order.OmegaCompletePartialOrder:265) | lemma | 919 | 18 | vm_sync |  |
| `Matroid.map_closure_eq._simp_1_2` (Mathlib.Combinatorics.Matroid.Closure:1031) | lemma | 954 | 54 | vm_tactic |  |
| `Matroid.subset_closure_of_subset'._auto_1` (Mathlib.Combinatorics.Matroid.Closure:219) | lemma | 900 | 14 | vm_sync |  |
| `List.IsPrefix.mem_iff_idxOf_lt_length._proof_1_1` (Mathlib.Data.List.Basic:589) | theorem | 959 | 74 | vm_tactic | grind |
| `Matroid.closure_iInter_eq_iInter_closure_of_iUnion_indep._simp_1_1` (Mathlib.Combinatorics.Matroid.Closure:499) | lemma | 940 | 58 | vm_tactic |  |
| `Nat.mod_add_mod_lt._proof_1_1` (Init.Data.Nat.Div.Lemmas:26) | theorem | 897 | 17 | vm_start | omega |
| `Matroid.subset_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:176) | lemma | 888 | 17 | vm_sync |  |
| `Matroid.subset_closure_iff_forall_subset_isFlat._auto_1` (Mathlib.Combinatorics.Matroid.Closure:172) | lemma | 887 | 17 | vm_sync |  |
| `List.mem_dropLast_of_mem_of_ne_getLast?._proof_1_1` (Mathlib.Data.List.Basic:389) | theorem | 935 | 76 | vm_tactic | grind |
| `List.sublistForall₂_map_right_iff._simp_1_1` (Mathlib.Data.List.Forall2:336) | theorem | 877 | 18 | vm_sync |  |
| `Relation.bicompl_map_eq_of_injective._proof_1_2` (Mathlib.Logic.Relation:314) | theorem | 889 | 32 | vm_tactic | grind |
| `MeasureTheory.hasFiniteIntegral_prod_iff'` (Mathlib.MeasureTheory.Integral.Prod:213) | theorem | 915 | 66 | vm_tactic | filter_upwards |
| `Matroid.Indep.closure_sInter_eq_biInter_closure_of_forall_subset` (Mathlib.Combinatorics.Matroid.Closure:467) | lemma | 909 | 63 | vm_tactic |  |
| `List.IsPrefix.idxOf_le._proof_1_1` (Mathlib.Data.List.Basic:580) | theorem | 867 | 41 | vm_tactic | grind |
| `Polynomial.roots_expand_map_frobenius_le` (Mathlib.FieldTheory.Perfect:373) | theorem | 873 | 48 | vm_tactic | convert |
| `Relation.map_bicompl_eq_of_surjective._proof_1_2` (Mathlib.Logic.Relation:332) | theorem | 854 | 33 | vm_tactic | grind |
| `Matroid.subset_closure_of_subset._auto_1` (Mathlib.Combinatorics.Matroid.Closure:215) | lemma | 832 | 14 | vm_sync |  |
| `Nat.forRevM._proof_1` (Init.Data.Nat.Control:40) | def | 828 | 12 | vm_sync | order, bound |
| `Matroid.Indep.closure_ssubset_closure` (Mathlib.Combinatorics.Matroid.Closure:718) | lemma | 834 | 29 | vm_tactic |  |
| `OmegaCompletePartialOrder.ωScottContinuous_iff_monotone_map_ωSup.match_1_1` (Mathlib.Order.OmegaCompletePartialOrder:280) | lemma | 838 | 40 | vm_tactic | convert |
| `FormalMultilinearSeries.comp.eq_1` (Mathlib.Analysis.Analytic.Composition:261) | theorem | 875 | 90 | native | congr! |
| `List.mem_head?_append_of_mem_head?._proof_1_1` (Mathlib.Data.List.Basic:429) | theorem | 797 | 14 | vm_tactic | grind |
| `Matroid.not_spanning_iff_closure_ssubset._auto_1` (Mathlib.Combinatorics.Matroid.Closure:845) | lemma | 797 | 20 | vm_sync |  |
| `Matroid.IsBasis.subset_closure` (Mathlib.Combinatorics.Matroid.Closure:358) | lemma | 818 | 48 | vm_tactic |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.blastReplicate.go_get._proof_1_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:75) | theorem | 859 | 90 | vm_tactic | omega |
| `Polynomial.roots_expand_image_frobenius_subset` (Mathlib.FieldTheory.Perfect:384) | theorem | 803 | 36 | vm_tactic | convert |
| `Nat.mod_add_mod_eq._proof_1_1` (Init.Data.Nat.Div.Lemmas:31) | theorem | 824 | 61 | vm_tactic | omega |
| `Nat.forM.loop.match_1` (Init.Data.Nat.Control:19) | def | 771 | 18 | vm_start | order, bound |
| `Matroid.mem_closure_of_mem'._auto_1` (Mathlib.Combinatorics.Matroid.Closure:231) | lemma | 760 | 15 | vm_sync |  |
| `Matroid.Spanning.isBase_restrict_iff` (Mathlib.Combinatorics.Matroid.Closure:923) | lemma | 802 | 60 | vm_tactic |  |
| `Matroid.Indep.inter_isBasis_iInter._simp_1_1` (Mathlib.Combinatorics.Matroid.Closure:536) | lemma | 787 | 49 | vm_tactic | convert |
| `Matroid.Spanning.compl_coindep` (Mathlib.Combinatorics.Matroid.Closure:930) | lemma | 766 | 30 | vm_tactic |  |
| `Relation.ReflTransGen.cases_head._proof_1_1` (Mathlib.Logic.Relation:526) | theorem | 738 | 13 | vm_tactic | grind |
| `List.mem_take_iff_idxOf_lt._proof_1_1` (Mathlib.Data.List.Basic:606) | theorem | 760 | 38 | vm_tactic | grind |
| `Function.apply_update₂._proof_1_1` (Mathlib.Logic.Function.Basic:770) | theorem | 732 | 16 | vm_tactic | grind |
| `Nat.foldRevM.loop._f` (Init.Data.Nat.Control:72) | def | 725 | 9.1 | vm_sync | omega, order |
| `UniqueDiffWithinAt.mono_field._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:232) | theorem | 760 | 45 | vm_tactic | simp_all |
| `FormalMultilinearSeries.applyComposition_single` (Mathlib.Analysis.Analytic.Composition:117) | theorem | 798 | 84 | vm_tactic | convert |
| `Relation.bicompl_map_bicompl_iff_bicompl._proof_1_2` (Mathlib.Logic.Relation:360) | theorem | 740 | 27 | vm_tactic | grind |
| `OmegaCompletePartialOrder.ContinuousHom.forall_forall_merge` (Mathlib.Order.OmegaCompletePartialOrder:640) | theorem | 720 | 25 | vm_sync | bound |
| `Composition.sizeUpTo_sizeUpTo_add._simp_1_1` (Mathlib.Analysis.Analytic.Composition:1119) | theorem | 795 | 102 | vm_tactic |  |
| `Function.pred_update._proof_1_1` (Mathlib.Logic.Function.Basic:775) | theorem | 709 | 16 | vm_tactic | grind |
| `Nat.allM.loop.match_1` (Init.Data.Nat.Control:83) | def | 685 | 15 | vm_sync | omega, order, bound |
| `Function.update_idem._proof_1_1` (Mathlib.Logic.Function.Basic:787) | theorem | 678 | 19 | vm_tactic | grind |
| `padicValNat_factorial` (Mathlib.NumberTheory.Padics.PadicVal.Basic:607) | theorem | 709 | 52 | vm_tactic |  |
| `InformationTheory.klDiv_compProd_left` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:179) | lemma | 750 | 100 | vm_tactic | fun_prop, continuity, filter_upwards |
| `Matroid.coindep_iff_compl_spanning._auto_1` (Mathlib.Combinatorics.Matroid.Closure:893) | lemma | 664 | 23 | vm_tactic |  |
| `Nat.foldM.loop.match_1` (Init.Data.Nat.Control:61) | def | 642 | 14 | vm_sync | omega, order |
| `mem_aux._simp_1_1` (Mathlib.Geometry.Manifold.VectorBundle.FiberwiseLinear:227) | theorem | 812 | 207 | native |  |
| `Relation.map_apply_apply._proof_1_1` (Mathlib.Logic.Relation:232) | lemma | 621 | 19 | vm_tactic | grind |
| `IsFractionRing.algHom_fieldRange_eq_of_comp_eq.match_1_1` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:321) | theorem | 651 | 56 | vm_tactic | convert |
| `Relation.bicompl_le_of_le_map._proof_1_2` (Mathlib.Logic.Relation:269) | theorem | 612 | 18 | vm_tactic | grind |
| `Function.Embedding.min_injective.match_1_1` (Mathlib.SetTheory.Cardinal.SchroederBernstein:112) | theorem | 943 | 358 | native |  |
| `Matroid.Indep.closure_inter_eq_self_of_subset` (Mathlib.Combinatorics.Matroid.Closure:460) | lemma | 619 | 34 | vm_tactic |  |
| `Matroid.exists_of_closure_ssubset` (Mathlib.Combinatorics.Matroid.Closure:223) | lemma | 595 | 14 | vm_sync | by_contra! |
| `MeasureTheory.hasFiniteIntegral_prod_iff._simp_1_1` (Mathlib.MeasureTheory.Integral.Prod:195) | theorem | 677 | 97 | vm_tactic | filter_upwards |
| `IsNilpotent.to_isSolvable` (Mathlib.GroupTheory.Nilpotent:1179) | instance | 596 | 16 | vm_sync |  |
| `Matroid.isBasis'_iff_isBasis_closure` (Mathlib.Combinatorics.Matroid.Closure:558) | lemma | 598 | 26 | vm_tactic |  |
| `padicValNat_choose` (Mathlib.NumberTheory.Padics.PadicVal.Basic:651) | theorem | 645 | 73 | vm_tactic |  |
| `bdd_le_mul_tendsto_zero` (Mathlib.Topology.Algebra.Order.Field:251) | theorem | 619 | 54 | vm_tactic | filter_upwards |
| `OmegaCompletePartialOrder.ωSup_le_iff` (Mathlib.Order.OmegaCompletePartialOrder:215) | theorem | 566 | 12 | vm_sync |  |
| `List.exists_mem_cons_iff._proof_1_1` (Mathlib.Data.List.Basic:169) | theorem | 577 | 23 | vm_tactic | grind |
| `List.or_exists_of_exists_mem_cons._proof_1_1` (Mathlib.Data.List.Basic:166) | theorem | 565 | 16 | vm_sync | grind |
| `ProbabilityTheory.Kernel.integral_integral_indicator` (Mathlib.Probability.Kernel.SetIntegral:27) | lemma | 581 | 34 | kernel_import |  |
| `padicValNat_choose'` (Mathlib.NumberTheory.Padics.PadicVal.Basic:661) | theorem | 597 | 71 | vm_tactic |  |
| `irrefl_iff_le_ne._proof_1_1` (Mathlib.Logic.Relation:83) | theorem | 538 | 16 | vm_tactic | grind |
| `List.idxOf_eq_length_iff._proof_1_1` (Mathlib.Data.List.Basic:558) | theorem | 545 | 24 | vm_tactic | grind |
| `Function.apply_update._proof_1_1` (Mathlib.Logic.Function.Basic:765) | theorem | 534 | 14 | vm_tactic | grind |
| `padicValNat.mul` (Mathlib.NumberTheory.Padics.PadicVal.Basic:419) | theorem | 543 | 35 | vm_tactic |  |
| `DFA.eval.eq_1` (Mathlib.Computability.DFA:173) | theorem | 533 | 43 | vm_sync |  |
| `refl_iff_eq_le._proof_1_1` (Mathlib.Logic.Relation:77) | theorem | 505 | 21 | vm_tactic | grind |
| `atBot_le_cocompact` (Mathlib.Topology.Order.Compact:191) | theorem | 542 | 63 | vm_tactic | convert |
| `Matroid.Indep.closure_eq_setOfPred_isBasis_insert` (Mathlib.Combinatorics.Matroid.Closure:320) | lemma | 506 | 29 | vm_sync |  |
| `Nat.succ_div_of_not_dvd._proof_1_1` (Init.Data.Nat.Div.Lemmas:145) | theorem | 503 | 36 | vm_tactic | omega |
| `List.idxOf_append_of_notMem._proof_1_1` (Mathlib.Data.List.Basic:577) | theorem | 483 | 24 | vm_tactic | grind |
| `List.get_tail._proof_1` (Mathlib.Data.List.Basic:494) | theorem | 483 | 25 | vm_tactic | lia |
| `groupCohomology.map_cochainsFunctor_shortExact._simp_1_1` (Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence:48) | lemma | 613 | 158 | kernel_import |  |
| `Matroid.subset_closure_sdiff_iff_closure_eq._auto_1` (Mathlib.Combinatorics.Matroid.Closure:799) | lemma | 456 | 17 | vm_tactic |  |
| `dite_dite_comm._proof_1_1` (Mathlib.Basic.Logic.Basic:985) | theorem | 451 | 14 | vm_tactic | grind |
| `MeasureTheory.StronglyMeasurable.integral_prod_right` (Mathlib.MeasureTheory.Integral.Prod:62) | theorem | 550 | 121 | kernel_import |  |
| `padicValRat.padicValRat_le_padicValRat_iff` (Mathlib.NumberTheory.Padics.PadicVal.Basic:265) | theorem | 502 | 73 | vm_tactic | norm_cast |
| `MeasureTheory.MeasurePreserving.comp_right_iff` (Mathlib.Dynamics.Ergodic.MeasurePreserving:127) | theorem | 457 | 34 | vm_tactic | convert |
| `Nat.le_mul_iff_le_left._proof_1_1` (Init.Data.Nat.Div.Lemmas:63) | theorem | 449 | 31 | vm_tactic | omega |
| `Subgroup.is_ascending_rev_series_of_is_descending` (Mathlib.GroupTheory.Nilpotent:352) | theorem | 447 | 31 | vm_tactic | convert |
| `IntermediateField.adjoin_intermediateField_toSubalgebra_of_isAlgebraic` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:259) | theorem | 652 | 248 | vm_tactic |  |
| `Composition.sigma_composition_eq_iff` (Mathlib.Analysis.Analytic.Composition:1022) | theorem | 422 | 21 | copies |  |
| `Relation.comp_iff._proof_1_1` (Mathlib.Logic.Relation:170) | theorem | 409 | 12 | vm_tactic | grind |
| `padicValRat.mul._simp_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:222) | theorem | 596 | 205 | vm_tactic |  |
| `Matroid.IsBasis.isBasis_of_closure_eq_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:569) | lemma | 403 | 18 | vm_tactic |  |
| `Subgroup.is_descending_rev_series_of_is_ascending` (Mathlib.GroupTheory.Nilpotent:337) | theorem | 415 | 33 | vm_tactic | convert |
| `MeasureTheory.AEStronglyMeasurable.integral_prod_right'` (Mathlib.MeasureTheory.Integral.Prod:139) | theorem | 416 | 54 | vm_tactic | filter_upwards |
| `Std.Sat.AIG.mkGate_decl_eq._proof_1` (Std.Sat.AIG.Lemmas:102) | theorem | 385 | 23 | vm_sync | omega |
| `Nat.base_induction._proof_1_1` (Init.Data.Nat.Div.Lemmas:256) | theorem | 366 | 19 | vm_tactic | omega |
| `FormalMultilinearSeries.id.match_1` (Mathlib.Analysis.Analytic.Composition:339) | def | 407 | 60 | kernel_import |  |
| `tendsto_zpow_atTop_zero` (Mathlib.Topology.Algebra.Order.Field:90) | theorem | 366 | 25 | vm_tactic | lift |
| `Matroid.restrict_spanning_iff._auto_1` (Mathlib.Combinatorics.Matroid.Closure:1055) | lemma | 355 | 18 | vm_tactic |  |
| `Matroid.closure_closure` (Mathlib.Combinatorics.Matroid.Closure:203) | lemma | 354 | 19 | vm_tactic |  |
| `List.tail_append_singleton_of_ne_nil._proof_1_1` (Mathlib.Data.List.Basic:437) | theorem | 337 | 14 | vm_tactic | grind |
| `Nat.add_div._proof_1_1` (Init.Data.Nat.Div.Lemmas:168) | theorem | 380 | 63 | vm_tactic | omega |
| `List.concat_eq_reverse_cons._proof_1_1` (Mathlib.Data.List.Basic:286) | theorem | 327 | 11 | vm_tactic | grind |
| `xor_not_not._proof_1_1` (Mathlib.Basic.Logic.Basic:327) | theorem | 325 | 17 | vm_tactic | grind |
| `List.idxOf_append_of_mem._proof_1_1` (Mathlib.Data.List.Basic:575) | theorem | 323 | 15 | vm_tactic | grind |
| `UniqueDiffWithinAt.accPt._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:179) | theorem | 352 | 46 | vm_tactic | gcongr |
| `apply_ite_left._proof_1_1` (Mathlib.Basic.Logic.Basic:973) | theorem | 310 | 6.5 | vm_sync | grind |
| `Matrix.ker_diagonal_toLin'._simp_1_1` (Mathlib.LinearAlgebra.Matrix.Diagonal:56) | theorem | 525 | 223 | native |  |
| `Nat.div_mul_self_eq_mod_sub_self._proof_1_1` (Init.Data.Nat.Div.Lemmas:83) | theorem | 318 | 17 | vm_tactic | omega |
| `InformationTheory.concatFn.eq_1` (Mathlib.InformationTheory.Coding.KraftMcMillan:49) | lemma | 348 | 64 | macro_code |  |
| `xor_not_right._proof_1_1` (Mathlib.Basic.Logic.Basic:325) | theorem | 293 | 15 | vm_tactic | grind |
| `Matroid.mem_closure_of_mem._auto_1` (Mathlib.Combinatorics.Matroid.Closure:227) | lemma | 285 | 15 | vm_tactic |  |
| `xor_not_left._proof_1_1` (Mathlib.Basic.Logic.Basic:323) | theorem | 285 | 17 | vm_tactic | grind |
| `Matroid.mem_closure_self._auto_1` (Mathlib.Combinatorics.Matroid.Closure:313) | lemma | 276 | 13 | vm_tactic |  |
| `Matroid.closure_subset_closure_iff_subset_closure._auto_1` (Mathlib.Combinatorics.Matroid.Closure:211) | lemma | 277 | 14 | vm_tactic |  |
| `padicValNat_factorial_lt_of_ne_zero` (Mathlib.NumberTheory.Padics.PadicVal.Basic:637) | theorem | 379 | 124 | vm_tactic | gcongr |
| `Nat.div_le_iff_le_mul._proof_1_1` (Init.Data.Nat.Div.Lemmas:59) | theorem | 270 | 22 | vm_tactic | omega |
| `Sum.instLawfulMonad_mathlib` (Mathlib.Control.Basic:179) | instance | 260 | 18 | vm_tactic | casesm |
| `Matroid.exists_isBasis_inter_ground_isBasis_closure` (Mathlib.Combinatorics.Matroid.Closure:563) | lemma | 261 | 20 | vm_tactic |  |
| `MeasureTheory.AEStronglyMeasurable.prodMk_left` (Mathlib.MeasureTheory.Integral.Prod:147) | theorem | 280 | 43 | vm_tactic | filter_upwards |
| `Nat.mod_add_mod_lt_of_add_mod_eq_sub_one._proof_1_1` (Init.Data.Nat.Div.Lemmas:184) | theorem | 265 | 29 | vm_tactic | omega |
| `ExteriorAlgebra.lift._proof_1` (Mathlib.LinearAlgebra.ExteriorAlgebra.Basic:103) | def | 305 | 70 | kernel_import | lift |
| `InformationTheory.integrable_llr_of_integrable_llr_compProd.match_1_1` (Mathlib.InformationTheory.KullbackLeibler.ChainRule:91) | lemma | 299 | 65 | kernel_import |  |
| `Std.Sat.AIG.mkConst_decl_eq._proof_1` (Std.Sat.AIG.Lemmas:189) | theorem | 250 | 21 | vm_tactic | omega |
| `Equiv.subtypeEquiv_trans._proof_1` (Mathlib.Logic.Equiv.Basic:286) | theorem | 232 | 14 | vm_tactic |  |
| `Nat.lt_div_mul_self._proof_1_1` (Init.Data.Nat.Div.Lemmas:91) | theorem | 224 | 17 | vm_tactic | omega |
| `MvPolynomial.hsymm_one` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:321) | theorem | 228 | 24 | vm_sync |  |
| `MeasureTheory.MeasurePreserving` (Mathlib.Dynamics.Ergodic.MeasurePreserving:42) | structure | 214 | 12 | kernel_import |  |
| `Module.Basis.map_orientation_eq_det_inv_smul` (Mathlib.LinearAlgebra.Orientation:147) | theorem | 328 | 127 | kernel_import |  |
| `FormalMultilinearSeries.applyComposition_apply_prod` (Mathlib.Analysis.Analytic.Composition:169) | theorem | 251 | 52 | macro_code |  |
| `Matroid.closure_ground` (Mathlib.Combinatorics.Matroid.Closure:189) | lemma | 213 | 14 | vm_tactic |  |
| `groupCohomology.cocyclesMkOfCompEqD._proof_1` (Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence:110) | abbrev | 357 | 162 | native |  |
| `IntermediateField.algebraAdjoinAdjoin.algebraMap_eq_gen_self` (Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra:43) | theorem | 213 | 19 | macro_code |  |
| `Nat.add_div_of_dvd_add_add_one._proof_1_1` (Init.Data.Nat.Div.Lemmas:192) | theorem | 220 | 26 | vm_tactic | omega |
| `Std.DHashMap.Internal.toListModel_updateAllBuckets._proof_1_1` (Std.Data.DHashMap.Internal.Model:200) | theorem | 240 | 47 | vm_tactic | omega |
| `Nat.add_mod_eq_sub._proof_1_1` (Init.Data.Nat.Div.Lemmas:47) | theorem | 212 | 21 | vm_tactic | omega |
| `groupCohomology.mapShortComplex₁._proof_1` (Mathlib.RepresentationTheory.Homological.GroupCohomology.LongExactSequence:63) | abbrev | 214 | 26 | kernel_import |  |
| `Std.Sat.AIG.idx_trichotomy` (Std.Sat.AIG.Lemmas:258) | theorem | 197 | 8.9 | vm_tactic |  |
| `List.getElem_fin_surjective_iff._proof_1` (Mathlib.Data.List.Basic:482) | theorem | 221 | 37 | vm_tactic |  |
| `Std.Tactic.BVDecide.BVExpr.bitblast.denote_blastReplicate._proof_1_1` (Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Replicate:109) | theorem | 199 | 17 | vm_tactic | omega |
| `xor_false._proof_1_1` (Mathlib.Basic.Logic.Basic:309) | theorem | 196 | 18 | vm_tactic | grind |
| `ProbabilityTheory.cond._proof_1` (Mathlib.Probability.ConditionalProbability:70) | def | 195 | 19 | kernel_import |  |
| `Nat.div_lt_of_lt._proof_1_1` (Init.Data.Nat.Div.Lemmas:199) | theorem | 193 | 17 | vm_tactic | omega |
| `Subalgebra.IsAlgebraic.toIntermediateField._proof_1` (Mathlib.FieldTheory.IntermediateField.Algebraic:28) | def | 191 | 22 | macro_code |  |
| `Std.DHashMap.Internal.exists_bucket_of_update._proof_1_1` (Std.Data.DHashMap.Internal.Model:134) | theorem | 193 | 25 | vm_tactic |  |
| `tangentConeAt_mono_nhds._simp_1_1` (Mathlib.Analysis.Calculus.TangentCone.Basic:63) | theorem | 207 | 41 | vm_tactic | gcongr |
| `Mathlib.Tactic.CategoryTheory.ToApp.catAppSimp` (Mathlib.Tactic.CategoryTheory.ToApp:38) | def | 176 | 13 | macro_code |  |
| `Nat.lt_of_div_eq_zero._proof_1_1` (Init.Data.Nat.Div.Lemmas:76) | theorem | 175 | 12 | vm_tactic | omega |
| `xor_comm._proof_1_1` (Mathlib.Basic.Logic.Basic:311) | theorem | 182 | 20 | vm_tactic | grind |
| `iInter_Iio_of_not_bddBelow_range` (Mathlib.Order.Interval.Set.Disjoint:272) | theorem | 174 | 18 | vm_tactic | gcongr |
| `ProbabilityTheory.uniformOn` (Mathlib.Probability.UniformOn:52) | def | 188 | 38 | kernel_import |  |
| `OmegaCompletePartialOrder.ContinuousHom.flip._proof_1` (Mathlib.Order.OmegaCompletePartialOrder:714) | def | 162 | 13 | vm_sync |  |
| `Matrix.diagonal_mem_matrix_iff._simp_1_1` (Mathlib.Data.Matrix.Diagonal:121) | theorem | 178 | 30 | macro_code |  |
| `Continuous.exists_forall_le` (Mathlib.Topology.Order.Compact:284) | theorem | 166 | 18 | vm_sync |  |
| `MonoidHom.map_iterate_frobeniusEquiv_symm._simp_1_1` (Mathlib.FieldTheory.Perfect:247) | theorem | 188 | 41 | vm_tactic |  |
| `ULiftable.symm` (Mathlib.Control.ULiftable:58) | abbrev | 151 | 8.1 | macro_code |  |
| `FirstOrder.Field.eqZero.eq_1` (Mathlib.ModelTheory.Algebra.Field.CharP:40) | theorem | 176 | 35 | kernel_import |  |
| `UniqueDiffWithinAt.mono` (Mathlib.Analysis.Calculus.TangentCone.Basic:106) | theorem | 169 | 36 | vm_tactic |  |
| `Set.finite_prod` (Mathlib.Basic.Finite.Prod:177) | theorem | 146 | 15 | vm_tactic | contrapose! |
| `range_pow_padicValNat_subset_divisors._simp_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:555) | theorem | 217 | 89 | vm_tactic | lia |
| `Prod.finite_iff.match_1_1` (Mathlib.Basic.Finite.Prod:42) | lemma | 137 | 9.1 | macro_code |  |
| `FixedBy.subfield.eq_1` (Mathlib.FieldTheory.Fixed:100) | def | 179 | 51 | native |  |
| `GroupTopology` (Mathlib.Topology.Algebra.Group.GroupTopology:34) | structure | 154 | 26 | native |  |
| `Nat.lt_div_iff_mul_lt._proof_1_1` (Init.Data.Nat.Div.Lemmas:51) | theorem | 149 | 21 | vm_tactic | omega |
| `IntermediateField.coe_isIntegral_iff` (Mathlib.FieldTheory.IntermediateField.Algebraic:24) | theorem | 207 | 81 | kernel_import |  |
| `MvPolynomial.msymm_one._simp_1_1` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:393) | theorem | 183 | 58 | vm_sync |  |
| `FixedBy.subfield._proof_1` (Mathlib.FieldTheory.Fixed:46) | def | 189 | 64 | macro_code |  |
| `Subgroup.comap._proof_1` (Mathlib.Algebra.Group.Subgroup.Map:68) | def | 192 | 70 | macro_code |  |
| `MeasureTheory.Measure.IsOpenPosMeasure.comap` (Mathlib.MeasureTheory.Measure.OpenPos:153) | theorem | 133 | 14 | macro_code |  |
| `RingHom.map_frobeniusEquiv_symm._simp_1_1` (Mathlib.FieldTheory.Perfect:242) | theorem | 138 | 19 | vm_tactic |  |
| `MeasureTheory.Measure.IsOpenPosMeasure` (Mathlib.MeasureTheory.Measure.OpenPos:38) | class | 136 | 19 | kernel_import |  |
| `List.flatMap_congr` (Mathlib.Data.List.Basic:709) | theorem | 130 | 15 | vm_sync |  |
| `OmegaCompletePartialOrder.ContinuousHom.congr_arg` (Mathlib.Order.OmegaCompletePartialOrder:537) | theorem | 123 | 8.3 | vm_tactic |  |
| `CategoryTheory.ObjectProperty.instContainsZeroTopOfHasZeroObject` (Mathlib.CategoryTheory.ObjectProperty.ContainsZero:59) | instance | 134 | 21 | macro_code |  |
| `Std.DHashMap.Internal.exists_bucket'` (Std.Data.DHashMap.Internal.Model:144) | theorem | 125 | 12 | vm_tactic | omega |
| `Prop.instDistribLattice._proof_1` (Mathlib.Order.PropInstances:20) | instance | 126 | 14 | macro_code |  |
| `MeasureTheory.MeasurePreserving.add_measure` (Mathlib.Dynamics.Ergodic.MeasurePreserving:180) | theorem | 123 | 11 | macro_code |  |
| `xor_self._proof_1_1` (Mathlib.Basic.Logic.Basic:321) | theorem | 125 | 14 | vm_tactic | grind |
| `Con.instFunLikeForallProp._proof_1` (Mathlib.GroupTheory.Congruence.Defs:123) | instance | 127 | 18 | macro_code |  |
| `GroupTopology.instTop._proof_1` (Mathlib.Topology.Algebra.Group.GroupTopology:93) | instance | 126 | 18 | macro_code |  |
| `Plausible.Rat.shrinkable` (Mathlib.Testing.Plausible.Sampleable:31) | instance | 130 | 22 | macro_code |  |
| `FormalMultilinearSeries.comp_removeZero` (Mathlib.Analysis.Analytic.Composition:283) | theorem | 213 | 105 | native |  |
| `Matrix.J.congr_simp` (Mathlib.LinearAlgebra.SymplecticGroup:100) | def | 143 | 35 | macro_code |  |
| `UniqueFactorizationMonoid.span_notMem_kaplanskySet` (Mathlib.RingTheory.UniqueFactorizationDomain.Kaplansky:66) | theorem | 165 | 58 | macro_code |  |
| `IsEmpty.oriented._proof_1` (Mathlib.LinearAlgebra.Orientation:105) | instance | 137 | 31 | macro_code |  |
| `FormalMultilinearSeries.comp` (Mathlib.Analysis.Analytic.Composition:227) | def | 149 | 43 | native | order |
| `MeasureTheory.term_≪ᵥ_` (Mathlib.MeasureTheory.VectorMeasure.Relations:48) | infixl:50 | 132 | 27 | macro_code |  |
| `Lean.Elab.Tactic.getMainTarget''` (Mathlib.Lean.Elab.Tactic.Basic:19) | def | 112 | 6.9 | kernel_import |  |
| `Lean.MVarId.let` (Mathlib.Lean.Meta:23) | def | 112 | 7.6 | kernel_import |  |
| `Lean.Meta.isCanonicalInstance._sparseCasesOn_1` (Mathlib.Util.DelabNonCanonical:23) | def | 108 | 10 | kernel_import |  |
| `Plausible.InjectiveFunction` (Mathlib.Testing.Plausible.Functions:146) | inductive | 108 | 14 | native |  |
| `Mathlib.Tactic.Polynomial.initFn._@.Mathlib.Tactic.Polynomial.Core.131907669._hygCtx._hyg.2` (Mathlib.Tactic.Polynomial.Core:28) | initialize | 108 | 15 | kernel_import |  |
| `ProbabilityTheory.delabCondApplied` (Mathlib.Probability.ConditionalProbability:103) | def | 122 | 29 | kernel_import |  |
| `Xor.or._proof_1_1` (Mathlib.Basic.Logic.Basic:329) | theorem | 104 | 13 | vm_tactic | grind |
| `CompactIccSpace.mk'` (Mathlib.Topology.Order.Compact:61) | lemma | 118 | 28 | macro_code |  |
| `nat_log_eq_padicValNat_iff._proof_1_1` (Mathlib.NumberTheory.Padics.PadicVal.Basic:527) | lemma | 113 | 23 | vm_tactic | lia |
| `Multiset.esymm_pair_one` (Mathlib.RingTheory.MvPolynomial.Symmetric.Defs:95) | lemma | 120 | 31 | macro_code |  |
| `Relation.ReflTransGen.cases_head_iff` (Mathlib.Logic.Relation:529) | theorem | 104 | 14 | vm_tactic |  |
| `OmegaCompletePartialOrder.Chain` (Mathlib.Order.OmegaCompletePartialOrder:68) | structure | 112 | 24 | native |  |
| `Subfield.rangeOfWType._proof_1` (Mathlib.SetTheory.Cardinal.Subfield:53) | def | 152 | 63 | macro_code |  |
| `LinearMap.rank_diagonal` (Mathlib.LinearAlgebra.Matrix.Diagonal:81) | theorem | 137 | 52 | kernel_import |  |
| `Matrix.proj_diagonal` (Mathlib.LinearAlgebra.Matrix.Diagonal:37) | theorem | 129 | 43 | kernel_import |  |
| `Matrix.J_inv` (Mathlib.LinearAlgebra.SymplecticGroup:82) | theorem | 102 | 18 | kernel_import |  |
| `PointedCone.toConvexCone._proof_1` (Mathlib.Geometry.Convex.Cone.Pointed:104) | def | 106 | 23 | macro_code |  |
| `Lean.MessageData.visitTraceNodesM._auto_1` (Mathlib.Tactic.DefEqAbuse:75) | def | 106 | 23 | kernel_import |  |
| `PositiveLinearMap` (Mathlib.Algebra.Order.Module.PositiveLinearMap:31) | structure | 111 | 31 | native | order |
| `List.uniqueOfIsEmpty.match_1` (Mathlib.Data.List.Basic:38) | instance | 105 | 32 | macro_code |  |
| `eqComm` (Mathlib.Basic.Logic.Basic:37) | simproc_decl | 110 | 38 | kernel_import |  |
| `IntermediateField.rank_eq_rank_subalgebra` (Mathlib.FieldTheory.IntermediateField.Algebraic:54) | theorem | 103 | 42 | kernel_import |  |
| `Rep.indToCoindAux._proof_1` (Mathlib.RepresentationTheory.FiniteIndex:41) | def | 110 | 52 | kernel_import |  |
| `FormalMultilinearSeries.applyComposition._proof_1` (Mathlib.Analysis.Analytic.Composition:100) | def | 100 | 43 | kernel_import |  |
