# What the 52 largest checks store

The 52 declarations of Lean 4.35.0 and Mathlib that need more than 6,000,000 steps, from the run in
[all.md](all.md). Measured with a scratch build of `4e2f80d` that counts what one check stores.

"Stored" is computed, not measured: 96 bytes for a term, 64 for an entry of a cache or of the
largest walk, 128 for a level and 8 for each level in a list. The peak of the whole process agrees
with it for the largest ones. It is the peak with all steps, less the peak of the same module when
no declaration may use more than 200,000 steps:

| Module | Peak, MiB | Without the large checks | Difference | Stored by the largest check, MiB |
| --- | ---: | ---: | ---: | ---: |
| CategoryTheory.Abelian.Indization | 3,511 | 830 | 2,681 | 3,220 |
| AlgebraicGeometry.ProjectiveSpectrum.Functor | 4,068 | 1,483 | 2,585 | 2,487 |
| Algebra.Category.ModuleCat.Presheaf.Free | 1,805 | 502 | 1,303 | 1,202 |
| Algebra.Polynomial.Derivative | 1,241 | 624 | 617 | 620 |

| Steps | New terms | Cache entries | Largest walk | Stored, MB | Declaration |
| ---: | ---: | ---: | ---: | ---: | --- |
| 51,933,606 | 31,393,793 | 5,652,793 | 2,340 | 3,376 | `CategoryTheory.instIsIsoIndCoimageImageComparison` |
| 45,589,145 | 10,916,421 | 3,320,927 | 547 | 1,261 | `PresheafOfModules.freeObj._proof_2` |
| 41,186,533 | 23,873,993 | 4,924,057 | 3,121 | 2,608 | `AlgebraicGeometry.Proj.awayι_comp_map` |
| 32,104,419 | 5,671,921 | 1,643,003 | 1,306 | 650 | `Polynomial.iterate_derivative_derivative_mul_X` |
| 27,809,640 | 16,565,643 | 3,218,801 | 568 | 1,797 | `CategoryTheory.Sheaf.H.longSequence_exact` |
| 25,805,728 | 15,358,414 | 2,992,899 | 1,447 | 1,667 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.biprodAddEquiv_symm_biprodIsoProd_hom_toBiprod_apply` |
| 21,104,568 | 12,571,719 | 2,443,021 | 804 | 1,364 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.sequenceIso._proof_5` |
| 21,098,370 | 12,567,178 | 2,442,666 | 804 | 1,364 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.sequenceIso._proof_2` |
| 16,371,459 | 9,762,095 | 1,891,757 | 678 | 1,059 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.sequenceIso._proof_4` |
| 16,355,232 | 9,749,937 | 1,892,219 | 3,169 | 1,058 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.mk₀_f_comp_biprodAddEquiv_symm_biprodIsoProd_hom` |
| 16,354,255 | 9,750,253 | 1,890,590 | 678 | 1,058 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.sequenceIso._proof_1` |
| 16,340,256 | 9,738,816 | 1,888,877 | 568 | 1,057 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.sequenceIso` |
| 12,603,061 | 7,290,849 | 1,494,717 | 1,026 | 796 | `AlgebraicGeometry.Proj.sheafedSpaceMap._proof_1` |
| 10,425,700 | 7,008,527 | 1,344,924 | 1,096 | 759 | `WeierstrassCurve.Affine.Point.sym2x_add_sub_eq_addSubMap_sym2x._proof_1_8` |
| 10,360,949 | 5,464,515 | 1,799,623 | 15,324 | 642 | `Algebra.exists_etale_isIdempotentElem_forall_liesOver_eq_aux₂` |
| 10,192,096 | 2,532,012 | 367,967 | 4,023 | 267 | `AlgebraicGeometry.spread_out_unique_of_isGermInjective` |
| 8,767,117 | 5,238,993 | 1,010,590 | 720 | 568 | `CategoryTheory.Sheaf.H.equiv₀_naturality` |
| 7,912,505 | 4,621,755 | 952,525 | 803 | 505 | `AlgebraicGeometry.Proj.basicOpenToSpec_app_top` |
| 7,793,315 | 4,658,542 | 897,214 | 568 | 505 | `CategoryTheory.Sheaf.H.equiv₀.eq_1` |
| 7,792,131 | 4,657,415 | 897,164 | 568 | 505 | `CategoryTheory.Sheaf.H.equiv₀` |
| 7,202,531 | 4,150,014 | 860,102 | 521 | 454 | `AlgebraicGeometry.germ_comp_stalkToFiberRingHom` |
| 6,866,970 | 4,109,152 | 785,564 | 568 | 445 | `CategoryTheory.GrothendieckTopology.MayerVietorisSquare.sequenceIso._proof_3` |
| 6,856,383 | 3,962,602 | 817,056 | 2,181 | 433 | `AlgebraicGeometry.ProjectiveSpectrum.Proj.awayToΓ_ΓToStalk` |
| 6,813,840 | 4,078,363 | 782,801 | 1,025 | 442 | `CategoryTheory.Sheaf.H.δ_naturality` |
| 6,804,390 | 4,073,551 | 781,940 | 614 | 442 | `CategoryTheory.Sheaf.H.map_add_apply` |
| 6,800,501 | 4,068,030 | 781,190 | 568 | 441 | `CategoryTheory.Sheaf.H.longSequence_exact₃` |
| 6,800,482 | 4,068,008 | 781,197 | 568 | 441 | `CategoryTheory.Sheaf.H.longSequence_exact₁` |
| 6,800,090 | 4,067,633 | 781,178 | 568 | 441 | `CategoryTheory.Sheaf.H.longSequence_exact₂` |
| 6,799,675 | 4,069,208 | 781,705 | 984 | 441 | `CategoryTheory.Sheaf.H.longSequenceHom._proof_11` |
| 6,797,942 | 4,067,843 | 781,607 | 984 | 441 | `CategoryTheory.Sheaf.H.longSequenceHom._proof_9` |
| 6,795,920 | 4,063,835 | 780,839 | 568 | 441 | `CategoryTheory.Sheaf.H.δ` |
| 6,795,831 | 4,066,433 | 781,350 | 1,108 | 441 | `CategoryTheory.Sheaf.H.longSequenceHom._proof_7` |
| 6,793,745 | 4,065,024 | 781,516 | 568 | 441 | `CategoryTheory.Sheaf.H.addEquiv₀_map` |
| 6,793,109 | 4,064,234 | 781,297 | 984 | 441 | `CategoryTheory.Sheaf.H.longSequenceHom._proof_5` |
| 6,790,650 | 4,062,391 | 781,142 | 984 | 441 | `CategoryTheory.Sheaf.H.longSequenceHom._proof_3` |
| 6,778,401 | 4,055,359 | 779,801 | 892 | 440 | `CategoryTheory.Sheaf.H.longSequence_equiv₀_exact₃` |
| 6,776,577 | 4,053,183 | 779,627 | 666 | 439 | `CategoryTheory.Sheaf.functorH._proof_4` |
| 6,775,138 | 4,052,464 | 779,534 | 568 | 439 | `CategoryTheory.Sheaf.H.equiv₀_symm_naturality` |
| 6,774,437 | 4,052,197 | 779,236 | 568 | 439 | `CategoryTheory.Sheaf.H.map_comp_apply` |
| 6,772,531 | 4,050,379 | 779,229 | 568 | 439 | `CategoryTheory.Sheaf.H.equiv₀_symm_naturality._simp_1_1` |
| 6,771,667 | 4,049,847 | 779,172 | 644 | 439 | `CategoryTheory.Sheaf.H.addEquiv₀_map_assoc` |
| 6,771,492 | 4,049,466 | 779,011 | 568 | 439 | `CategoryTheory.Sheaf.functorH._proof_2` |
| 6,770,546 | 4,048,772 | 778,781 | 568 | 439 | `CategoryTheory.Sheaf.H.map.eq_1` |
| 6,770,401 | 4,048,796 | 778,820 | 568 | 439 | `CategoryTheory.Sheaf.H.map_apply` |
| 6,769,920 | 4,048,438 | 778,826 | 568 | 439 | `CategoryTheory.Sheaf.H.longSequenceHom._simp_1` |
| 6,769,826 | 4,048,441 | 778,713 | 568 | 439 | `CategoryTheory.Sheaf.H.map_id_apply` |
| 6,768,706 | 4,047,313 | 778,665 | 568 | 439 | `CategoryTheory.Sheaf.functorH_map` |
| 6,768,611 | 4,046,995 | 778,670 | 568 | 439 | `CategoryTheory.Sheaf.H.map` |
| 6,768,378 | 4,047,048 | 778,735 | 568 | 439 | `CategoryTheory.Sheaf.H.δ.congr_simp` |
| 6,764,979 | 4,043,566 | 778,760 | 568 | 438 | `AlgebraicGeometry.Scheme.instSubsingletonEllAdicCohomologyOfIsEmptyCarrierCarrierCommRingCat` |
| 6,072,276 | 3,706,655 | 647,121 | 671 | 398 | `CategoryTheory.instAbelianInd` |
| 6,045,596 | 3,772,881 | 860,569 | 23,794 | 419 | `AlgebraicGeometry.Scheme.exists_π_app_comp_eq_of_locallyOfFinitePresentation_of_isAffine` |
