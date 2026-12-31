# Library tactic replay

Lean 4.35.0 recorded 16,068 eligible handler invocations across 80 of the 80 frozen [library modules](library.md). The 600-call sample covers all 154 observed syntax kinds. 349 matched, 168 returned Unsupported, 78 differed, and 5 could not be compared.

Each syntax kind receives one sample place. Remaining places are allocated in proportion to call frequency by the highest-averages method. Within each kind, SHA-256 ranks `270031:module:event-id`. Generated calls and macro expansions are eligible, including children of other sampled calls. Structural sequence containers are excluded. This is a coverage benchmark, not a uniform estimate of all Mathlib proofs.

The native runner receives only entry states; expected outputs are compared afterward. Equal includes matching rejections independently reproduced in Lean without recovery. Different includes both unexpected errors and returned goals that differ. Unavailable is reserved for capture, restore, or comparison failures. Nothing is resampled. The census uses Lean’s default options except where Mathlib’s declared build options were needed to elaborate Orientation.

| Tactic syntax | All calls | Sample | Equal | Unsupported | Different | Unavailable |
|---|---:|---:|---:|---:|---:|---:|
| `paren` | 2438 | 82 | 55 | 13 | 13 | 1 |
| `withAnnotateState` | 883 | 29 | 24 | 2 | 3 | 0 |
| `tacticRfl` | 858 | 29 | 4 | 0 | 25 | 0 |
| `first` | 831 | 28 | 24 | 3 | 1 | 0 |
| `simp` | 815 | 27 | 14 | 10 | 3 | 0 |
| `withReducible` | 756 | 25 | 19 | 4 | 1 | 1 |
| `tacticTry_` | 738 | 25 | 22 | 2 | 0 | 1 |
| `rewriteSeq` | 727 | 24 | 16 | 3 | 4 | 1 |
| `rwSeq` | 678 | 22 | 17 | 2 | 3 | 0 |
| `skip` | 624 | 21 | 21 | 0 | 0 | 0 |
| `refine` | 597 | 20 | 14 | 4 | 2 | 0 |
| `exact` | 539 | 18 | 15 | 2 | 1 | 0 |
| `applyRfl` | 535 | 18 | 15 | 1 | 2 | 0 |
| `focus` | 449 | 15 | 8 | 6 | 1 | 0 |
| `Lean.cdot` | 421 | 14 | 6 | 7 | 1 | 0 |
| `eqRefl` | 272 | 9 | 8 | 0 | 1 | 0 |
| `apply` | 261 | 8 | 6 | 0 | 2 | 0 |
| `tacticHave__` | 261 | 8 | 5 | 1 | 2 | 0 |
| `rotateRight` | 243 | 8 | 8 | 0 | 0 | 0 |
| `tacticRefine_lift_` | 243 | 8 | 4 | 3 | 1 | 0 |
| `allGoals` | 193 | 6 | 5 | 1 | 0 | 0 |
| `assumption` | 142 | 4 | 4 | 0 | 0 | 0 |
| `intro` | 142 | 4 | 3 | 1 | 0 | 0 |
| `simpa` | 137 | 4 | 1 | 2 | 1 | 0 |
| `«tactic_<;>_»` | 128 | 4 | 1 | 3 | 0 | 0 |
| `obtain` | 102 | 3 | 0 | 2 | 1 | 0 |
| `cases` | 101 | 3 | 3 | 0 | 0 | 0 |
| `rcases` | 100 | 3 | 1 | 2 | 0 | 0 |
| `case` | 94 | 3 | 1 | 2 | 0 | 0 |
| `contradiction` | 83 | 2 | 0 | 2 | 0 | 0 |
| `rintro` | 76 | 2 | 2 | 0 | 0 | 0 |
| `Aesop.Frontend.Parser.aesopTactic` | 67 | 2 | 0 | 2 | 0 | 0 |
| `omega` | 59 | 1 | 0 | 1 | 0 | 0 |
| `Matroid.aesop_mat` | 57 | 1 | 0 | 1 | 0 | 0 |
| `dsimp` | 55 | 1 | 0 | 1 | 0 | 0 |
| `intros` | 53 | 1 | 1 | 0 | 0 | 0 |
| `«tacticBy_cases_:_»` | 47 | 1 | 0 | 0 | 1 | 0 |
| `Lean.Elab.Tactic.Ext.ext` | 45 | 1 | 1 | 0 | 0 | 0 |
| `simpAll` | 45 | 1 | 1 | 0 | 0 | 0 |
| `grind` | 44 | 1 | 0 | 1 | 0 | 0 |
| `open` | 44 | 1 | 1 | 0 | 0 | 0 |
| `rwa` | 39 | 1 | 1 | 0 | 0 | 0 |
| `induction` | 38 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.tacticSimp_rw___` | 38 | 1 | 0 | 1 | 0 | 0 |
| `done` | 35 | 1 | 0 | 0 | 1 | 0 |
| `nativeDecide` | 34 | 1 | 0 | 1 | 0 | 0 |
| `congr` | 32 | 1 | 1 | 0 | 0 | 0 |
| `split` | 30 | 1 | 0 | 0 | 1 | 0 |
| `Conv.convSeq` | 29 | 1 | 0 | 1 | 0 | 0 |
| `Conv.convSeq1Indented` | 29 | 1 | 0 | 1 | 0 | 0 |
| `constructor` | 29 | 1 | 1 | 0 | 0 | 0 |
| `tacticLet__` | 28 | 1 | 1 | 0 | 0 | 0 |
| `Mathlib.Tactic.convert` | 27 | 1 | 0 | 1 | 0 | 0 |
| `tacticGet_elem_tactic` | 24 | 1 | 0 | 1 | 0 | 0 |
| `replace` | 22 | 1 | 0 | 1 | 0 | 0 |
| `tacticSuffices_` | 22 | 1 | 0 | 0 | 1 | 0 |
| `tacticRepeat_` | 21 | 1 | 0 | 1 | 0 | 0 |
| `Conv.convRw__` | 17 | 1 | 0 | 1 | 0 | 0 |
| `Conv.rewrite` | 17 | 1 | 0 | 1 | 0 | 0 |
| `subst` | 17 | 1 | 1 | 0 | 0 | 0 |
| `tacticInfer_instance` | 17 | 1 | 1 | 0 | 0 | 0 |
| `rwaAt` | 16 | 1 | 0 | 1 | 0 | 0 |
| `Conv.conv` | 15 | 1 | 0 | 1 | 0 | 0 |
| `change` | 15 | 1 | 0 | 0 | 1 | 0 |
| `Conv.paren` | 14 | 1 | 0 | 1 | 0 | 0 |
| `unfold` | 14 | 1 | 0 | 1 | 0 | 0 |
| `tacticGet_elem_tactic_extensible` | 14 | 1 | 0 | 1 | 0 | 0 |
| `Lean.calcTactic` | 13 | 1 | 0 | 1 | 0 | 0 |
| `lia` | 12 | 1 | 0 | 1 | 0 | 0 |
| `tacticTrivial` | 12 | 1 | 0 | 0 | 1 | 0 |
| `Lean.Elab.Tactic.Ext.applyExtTheorem` | 11 | 1 | 0 | 1 | 0 | 0 |
| `Lean.Elab.Tactic.Ext.tacticExt1___` | 11 | 1 | 0 | 1 | 0 | 0 |
| `repeat'` | 11 | 1 | 0 | 1 | 0 | 0 |
| `tacticAnd_intros` | 11 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Meta.FunProp.funPropTacStx` | 11 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.GCongr.gcongr` | 11 | 1 | 0 | 1 | 0 | 0 |
| `classical` | 10 | 1 | 0 | 1 | 0 | 0 |
| `decide` | 10 | 1 | 0 | 1 | 0 | 0 |
| `revert` | 10 | 1 | 1 | 0 | 0 | 0 |
| `Mathlib.Tactic.Contrapose.contrapose!` | 10 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.casesM` | 10 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.setTactic` | 10 | 1 | 0 | 1 | 0 | 0 |
| `tacticFunext___` | 10 | 1 | 1 | 0 | 0 | 0 |
| `Conv.lhs` | 9 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.splitIfs` | 9 | 1 | 0 | 1 | 0 | 0 |
| `tacticClean_wf` | 9 | 1 | 0 | 1 | 0 | 0 |
| `Conv.rhs` | 8 | 1 | 0 | 1 | 0 | 0 |
| `renameI` | 8 | 1 | 1 | 0 | 0 | 0 |
| `Mathlib.Tactic.Contrapose.contrapose` | 8 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.filterUpwards` | 8 | 1 | 0 | 1 | 0 | 0 |
| `Congr!.congr!` | 7 | 1 | 0 | 1 | 0 | 0 |
| `simpaUsingBang` | 7 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.GRewrite.grewriteSeq` | 7 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.GRewrite.grwSeq` | 7 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.Positivity.positivity` | 7 | 1 | 0 | 1 | 0 | 0 |
| `Batteries.Tactic.byContra` | 6 | 1 | 0 | 1 | 0 | 0 |
| `Batteries.Tactic.tacticBy_contra_core` | 6 | 1 | 0 | 1 | 0 | 0 |
| `guardTarget` | 6 | 1 | 0 | 1 | 0 | 0 |
| `tacticLetI__` | 6 | 1 | 0 | 0 | 1 | 0 |
| `Mathlib.Tactic.introv` | 6 | 1 | 0 | 1 | 0 | 0 |
| `_private.Mathlib.Tactic.Contrapose.0.Mathlib.Tactic.Contrapose.tacticTry_push_neg_` | 6 | 1 | 0 | 1 | 0 | 0 |
| `Batteries.Tactic.exacts` | 5 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.Conv.convLHS` | 5 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.Conv.convRHS` | 5 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.GCongr.tacticGcongr_discharger` | 5 | 1 | 0 | 0 | 1 | 0 |
| `Mathlib.Tactic.congrM` | 5 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.tacticUse_discharger` | 5 | 1 | 0 | 0 | 1 | 0 |
| `Mathlib.Tactic.useSyntax` | 5 | 1 | 0 | 1 | 0 | 0 |
| `Batteries.Tactic.tacticTrans___` | 4 | 1 | 0 | 1 | 0 | 0 |
| `Conv.nestedConv` | 4 | 1 | 0 | 1 | 0 | 0 |
| `Conv.«conv·_»` | 4 | 1 | 0 | 1 | 0 | 0 |
| `match` | 4 | 1 | 0 | 1 | 0 | 0 |
| `right` | 4 | 1 | 1 | 0 | 0 | 0 |
| `specialize` | 4 | 1 | 1 | 0 | 0 | 0 |
| `symm` | 4 | 1 | 0 | 1 | 0 | 0 |
| `tacticHaveI__` | 4 | 1 | 0 | 1 | 0 | 0 |
| `«tacticNext_=>_»` | 4 | 1 | 1 | 0 | 0 | 0 |
| `Mathlib.Tactic.Ring.ring1` | 4 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.tacticNth_rw_____` | 4 | 1 | 1 | 0 | 0 | 0 |
| `tacticDecreasing_tactic` | 4 | 1 | 0 | 1 | 0 | 0 |
| `tacticDecreasing_trivial` | 4 | 1 | 0 | 1 | 0 | 0 |
| `tacticDecreasing_with_` | 4 | 1 | 0 | 1 | 0 | 0 |
| `Conv.congr` | 3 | 1 | 0 | 0 | 1 | 0 |
| `left` | 3 | 1 | 1 | 0 | 0 | 0 |
| `tacticExact_mod_cast_` | 3 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.RingNF.ring` | 3 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.Tauto.tauto` | 3 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.lift` | 3 | 1 | 0 | 1 | 0 | 0 |
| `Lean.Elab.Tactic.finCases` | 2 | 1 | 0 | 1 | 0 | 0 |
| `Conv.ext` | 2 | 1 | 0 | 1 | 0 | 0 |
| `Conv.skip` | 2 | 1 | 1 | 0 | 0 | 0 |
| `as_aux_lemma` | 2 | 1 | 0 | 1 | 0 | 0 |
| `clear` | 2 | 1 | 1 | 0 | 0 | 0 |
| `generalize` | 2 | 1 | 1 | 0 | 0 | 0 |
| `show` | 2 | 1 | 1 | 0 | 0 | 0 |
| `solveByElim` | 2 | 1 | 0 | 1 | 0 | 0 |
| `tacticExfalso` | 2 | 1 | 1 | 0 | 0 | 0 |
| `Mathlib.Linter.Style.show` | 2 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.ByContra.byContra!` | 2 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.convert!` | 2 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.wlog` | 2 | 1 | 0 | 1 | 0 | 0 |
| `_private.Mathlib.Tactic.ByContra.0.Mathlib.Tactic.ByContra.tacticTry_push_neg_at__` | 2 | 1 | 0 | 1 | 0 | 0 |
| `Batteries.Tactic.congrConfigWith` | 1 | 1 | 0 | 1 | 0 | 0 |
| `Conv.normCast` | 1 | 1 | 0 | 1 | 0 | 0 |
| `normCast0` | 1 | 1 | 0 | 1 | 0 | 0 |
| `pushCast` | 1 | 1 | 0 | 1 | 0 | 0 |
| `tacDepIfThenElse` | 1 | 1 | 0 | 1 | 0 | 0 |
| `tacticNorm_cast__` | 1 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.Abel.abelNF` | 1 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.DepRewrite.depRwSeq` | 1 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.clear!` | 1 | 1 | 0 | 0 | 0 | 1 |
| `Mathlib.Tactic.nlinarith` | 1 | 1 | 0 | 1 | 0 | 0 |
| `Mathlib.Tactic.normNum` | 1 | 1 | 0 | 1 | 0 | 0 |
| `tacticSimp_wf` | 1 | 1 | 0 | 1 | 0 | 0 |

**Total: 600 calls**. 349 equal, 168 unsupported, 78 different, 5 unavailable.

The [machine-readable results](tactic_library_results.json) contain every selected event and its verdict, full-census handler counts for the runtime, and the exact failure reason for each discrepancy.

Run `python3 bench/elab/tactic_library.py MATHLIB_ROOT OUTPUT_DIR` with the built Mathlib dependencies on `LEAN_PATH`. Use `--manifest bench/elab/tactic_library_results.json` to replay this frozen draw directly.

The initial run on this draw had 304 equal, 171 unsupported, 118 different, and 7 unavailable. The final run used the same 600 event IDs, with recaptured universe-hole inputs for two events and a targeted replay after implementing named `replace`. The latter now reaches overloaded term synthesis. Four other inputs retain an open expression; one contains a delayed metavariable the reader cannot restore. No proof or goal from the after-state is used as input.

Most frequent disagreements (calls):

- 15: remaining goals differ
- 14: Lean rejected: reflexivity; Blood: error: 0: type mismatch
- 14: error: 0: rewrite pattern not found
- 12: error: 0: type mismatch
- 7: error: 0: application conclusion does not unify with target

Unavailable events (no tactic verdict):

- Init.Data.Nat.Div.Lemmas #601: error: 8864: malformed compacted Lean object.
- Init.Data.Nat.Div.Lemmas #606: error: 8200: malformed compacted Lean object.
- Mathlib.Combinatorics.Matroid.Closure #789: error: 4208: malformed compacted Lean object.
- Mathlib.MeasureTheory.Measure.Continuity #17: error: 19024: malformed compacted Lean object.
- Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas #174: unsupported: delayed metavariable in replay input.
