# Generated declarations in the 80-module strict survey

In the frozen sample of 6,979 local constants, Lean 4.35.0 generated **236 direct translated constants** with `to_additive` and **62 direct projection lemmas** with `simps` (including `simps!`). These 298 names are disjoint. A further 10 local `_simp_1` helpers were introduced in the same command underneath additive targets. The counts measure output, not the number of commands or the number that a native implementation would immediately unblock.

| Module | to_additive | simps / simps! |
|---|---:|---:|
| Mathlib.Algebra.Group.WithOne.Map | 12 | 0 |
| Mathlib.Algebra.Order.Module.PositiveLinearMap | 0 | 4 |
| Mathlib.Basic.Finite.Prod | 2 | 0 |
| Mathlib.Geometry.Convex.Cone.Pointed | 0 | 3 |
| Mathlib.GroupTheory.Congruence.Defs | 171 | 0 |
| Mathlib.Logic.Equiv.Basic | 0 | 32 |
| Mathlib.Order.OmegaCompletePartialOrder | 0 | 21 |
| Mathlib.RingTheory.MvPolynomial.Symmetric.Defs | 0 | 2 |
| Mathlib.Topology.Algebra.Group.GroupTopology | 51 | 0 |
| Other 71 sampled modules | 0 | 0 |

Method: enumerate private module constants, query `simpsAttr.getParam?` for generated projection names and `Mathlib.Tactic.ToAdditive.translations.find?` for targets. Keep only distinct, module-local targets. For translations, require a nonidentity mapping and use `CommandOrigins.lean` to verify that source and target first appeared in the same command. This excluded 14 same-module mappings to independently declared constants (10 in Congruence.Defs, 4 in GroupTopology). The additional 10 helpers are not included in either direct column.
