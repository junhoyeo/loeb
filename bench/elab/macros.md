# Registered macro expansions in the six-file corpus

Lean 4.35.0, all command contexts, including synthetic syntax. Columns are Prelude, Core, Basic.Logic.Basic, Logic.Function.Basic, Data.List.Basic and Logic.Relation. No InfoTree holes were left. Counts describe the retained successful elaborations, not speculative calls discarded during backtracking. Term and command counts use MacroExpansionInfo and the surrounding registered handler; tactic macros use TacticInfo because evalTactic recurses directly into the transformed syntax. Elaborator-only rewrites are excluded.

| Kind | Transformer | Defined at | Source form | P | C | B | F | L | R | Total |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Lean.Parser.Term.paren` | `Lean.Elab.Term.expandParen` | `Lean.Elab.BuiltinNotation:410` | Lean handler | 750 | 591 | 397 | 432 | 270 | 191 | 2631 |
| `«term_=_»` | `«_aux_Init_Notation___macroRules_term_=__2»` | `Init.Notation:393` | macro_rules (quotation) | 0 | 154 | 144 | 173 | 186 | 61 | 718 |
| `Lean.Parser.Command.declaration` | `Lean.Elab.Command.expandNamespacedDeclaration` | `Lean.Elab.Declaration:145` | Lean handler | 247 | 100 | 47 | 80 | 12 | 27 | 513 |
| `«term_↔_»` | `«_aux_Init_Core___macroRules_term_↔__1»` | `Init.Core:197` | notation | 0 | 98 | 154 | 56 | 58 | 26 | 392 |
| `«term¬_»` | `«_aux_Init_Notation___macroRules_term¬__1»` | `Init.Notation:406` | notation | 0 | 76 | 150 | 12 | 9 | 1 | 248 |
| `«term∃_,_»` | `«_aux_Init_NotationExtra___macroRules_term∃_,__1»` | `Init.NotationExtra:89` | macro (Lean RHS) | 0 | 0 | 76 | 33 | 26 | 15 | 150 |
| `Lean.Parser.Term.fun` | `Lean.Elab.Term.expandFun` | `Lean.Elab.Binders:648` | Lean handler | 4 | 47 | 42 | 27 | 13 | 9 | 142 |
| `«term_∧_»` | `«_aux_Init_Notation___macroRules_term_∧__1»` | `Init.Notation:404` | notation | 0 | 14 | 63 | 17 | 25 | 17 | 136 |
| `«term_∈_»` | `«_aux_Init_Notation___macroRules_term_∈__1»` | `Init.Notation:420` | notation | 0 | 1 | 16 | 8 | 98 | 0 | 123 |
| `«term_≠_»` | `«_aux_Init_Core___macroRules_term_≠__2»` | `Init.Core:882` | macro_rules (quotation) | 0 | 14 | 43 | 22 | 34 | 2 | 115 |
| `lemma` | `expandLemma` | `Mathlib.Tactic.Lemma:23` | Lean handler | 0 | 0 | 26 | 33 | 18 | 37 | 114 |
| `Lean.Parser.Term.tuple` | `Lean.Elab.Term.expandTuple` | `Lean.Elab.BuiltinNotation:414` | Lean handler | 15 | 54 | 19 | 5 | 1 | 3 | 97 |
| `«term_∨_»` | `«_aux_Init_Notation___macroRules_term_∨__1»` | `Init.Notation:405` | notation | 0 | 12 | 63 | 3 | 10 | 7 | 95 |
| `«term_<&#124;_»` | `«_aux_Init_Notation___macroRules_term_<&#124;__1»` | `Init.Notation:530` | macro_rules (Lean RHS) | 0 | 5 | 30 | 28 | 19 | 9 | 91 |
| `Lean.Parser.Term.structInst` | `Lean.Elab.Term.StructInst.expandStructInstFields` | `Lean.Elab.StructInst:117` | Lean handler | 45 | 6 | 4 | 17 | 4 | 13 | 89 |
| `«term_∘_»` | `«_aux_Init_Notation___macroRules_term_∘__1»` | `Init.Notation:272` | notation | 0 | 13 | 1 | 65 | 5 | 4 | 88 |
| `«term_≤_»` | `«_aux_Init_Notation___macroRules_term_≤__2»` | `Init.Notation:389` | macro_rules (quotation) | 0 | 5 | 0 | 2 | 6 | 74 | 87 |
| `Lean.Parser.Tactic.tacticTry_` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticTry__1` | `Init.Tactics:445` | macro (quotation) | 0 | 3 | 16 | 20 | 39 | 5 | 83 |
| `«term[_]»` | `Lean.«_aux_Init_Data_List_Notation___macroRules_term[_]_1»` | `Init.Data.List.Notation:50` | macro_rules (Lean RHS) | 0 | 0 | 8 | 0 | 73 | 0 | 81 |
| `Lean.Parser.Tactic.rwSeq` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_rwSeq_1` | `Init.Tactics:632` | macro (Lean RHS) | 0 | 2 | 16 | 20 | 36 | 4 | 78 |
| `termDepIfThenElse` | `_aux_Init_Notation___macroRules_termDepIfThenElse_1` | `Init.Notation:474` | macro_rules (Lean RHS) | 0 | 4 | 42 | 12 | 2 | 0 | 60 |
| `Lean.Parser.Tactic.tacticRfl` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticRfl_2` | `Init.Tactics:480` | macro_rules (quotation) | 0 | 5 | 8 | 12 | 29 | 3 | 57 |
| `«term_≍_»` | `«_aux_Init_Notation___macroRules_term_≍__1»` | `Init.Notation:381` | notation | 0 | 31 | 18 | 4 | 0 | 0 | 53 |
| `Lean.Parser.Tactic.«tactic_<;>_»` | `Lean.Parser.Tactic.«_aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tactic_<;>__1»` | `Init.Tactics:451` | macro (quotation) | 0 | 5 | 19 | 4 | 19 | 3 | 50 |
| `Lean.Parser.Command.in` | `Lean.Elab.Command.expandInCmd` | `Lean.Elab.BuiltinCommand:532` | Lean handler | 28 | 6 | 2 | 5 | 0 | 7 | 48 |
| `Lean.Parser.Tactic.tacticRfl` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticRfl_1` | `Init.Tactics:477` | macro_rules (quotation) | 0 | 3 | 3 | 11 | 16 | 9 | 42 |
| `«term_::_»` | `«_aux_Init_Notation___macroRules_term_::__1»` | `Init.Notation:427` | notation | 0 | 0 | 0 | 0 | 41 | 0 | 41 |
| `Function.term_On_` | `Function._aux_Mathlib_Logic_Function_Defs___macroRules_Function_term_On__1` | `Mathlib.Logic.Function.Defs:147` | notation | 0 | 0 | 0 | 15 | 0 | 25 | 40 |
| `«term_<_»` | `«_aux_Init_Notation___macroRules_term_<__2»` | `Init.Notation:390` | macro_rules (quotation) | 0 | 11 | 0 | 2 | 18 | 0 | 31 |
| `«term_==_»` | `«_aux_Init_Notation___macroRules_term_==__2»` | `Init.Notation:394` | macro_rules (quotation) | 0 | 18 | 9 | 0 | 2 | 0 | 29 |
| `«term_++_»` | `«_aux_Init_Notation___macroRules_term_++__2»` | `Init.Notation:312` | macro_rules (quotation) | 0 | 0 | 2 | 0 | 26 | 0 | 28 |
| `Lean.Parser.Tactic.tacticRefine_lift_` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticRefine_lift__1` | `Init.Tactics:882` | macro (quotation) | 0 | 1 | 3 | 16 | 7 | 0 | 27 |
| `Lean.Parser.Term.forall` | `Lean.Elab.Term.expandForall` | `Lean.Elab.Binders:272` | Lean handler | 0 | 0 | 7 | 6 | 12 | 2 | 27 |
| `termIfThenElse` | `_aux_Init_Notation___macroRules_termIfThenElse_1` | `Init.Notation:489` | macro_rules (Lean RHS) | 0 | 3 | 18 | 4 | 1 | 0 | 26 |
| `Lean.Parser.Tactic.tacticHave__` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticHave___1` | `Init.Tactics:913` | macro_rules (Lean RHS) | 0 | 1 | 2 | 14 | 7 | 1 | 25 |
| `Lean.«termSatisfies_binder_pred%__»` | `Lean.«_aux_Init_BinderPredicates___macroRules_Lean_termSatisfies_binder_pred%___6»` | `Init.BinderPredicates:67` | binder_predicate | 0 | 0 | 0 | 1 | 24 | 0 | 25 |
| `termℕ` | `_aux_Mathlib_Data_Nat_Notation___macroRules_termℕ_1` | `Mathlib.Data.Nat.Notation:16` | notation | 0 | 0 | 0 | 0 | 25 | 0 | 25 |
| `«tacticBy_cases_:_»` | `«_aux_Init_ByCases___macroRules_tacticBy_cases_:__2»` | `Init.ByCases:24` | macro_rules (quotation) | 0 | 0 | 17 | 3 | 2 | 0 | 22 |
| `«term_×_»` | `«_aux_Init_Notation___macroRules_term_×__1»` | `Init.Notation:273` | notation | 0 | 14 | 0 | 7 | 0 | 0 | 21 |
| `«term_≈_»` | `«_aux_Init_Core___macroRules_term_≈__1»` | `Init.Core:496` | notation | 0 | 21 | 0 | 0 | 0 | 0 | 21 |
| `Lean.«term∀__,_»` | `Lean.«_aux_Init_BinderPredicates___macroRules_Lean_term∀__,__1»` | `Init.BinderPredicates:48` | macro_rules (quotation) | 0 | 0 | 0 | 2 | 17 | 0 | 19 |
| `«term_+_»` | `«_aux_Init_Notation___macroRules_term_+__2»` | `Init.Notation:305` | macro_rules (quotation) | 0 | 2 | 0 | 0 | 16 | 0 | 18 |
| `Lean.Parser.Command.mixfix` | `Lean.Elab.Command.expandMixfix` | `Lean.Elab.Mixfix:16` | Lean handler | 0 | 14 | 0 | 1 | 0 | 1 | 16 |
| `Lean.Parser.Tactic.tacticRfl` | `_aux_Init_Core___macroRules_Lean_Parser_Tactic_tacticRfl_1` | `Init.Core:1042` | macro_rules (quotation) | 0 | 0 | 10 | 0 | 5 | 0 | 15 |
| `«term{_:_//_}»` | `«_aux_Init_Notation___macroRules_term{_:_//_}_1»` | `Init.Notation:585` | macro_rules (quotation) | 0 | 10 | 0 | 2 | 2 | 0 | 14 |
| `«term‹_›»` | `«_aux_Init_Tactics___macroRules_term‹_›_1»` | `Init.Tactics:2716` | macro_rules (quotation) | 0 | 0 | 1 | 11 | 0 | 1 | 13 |
| `_private.Mathlib.Logic.Relation.0.Relation.«term_∘r_»` | `_private.Mathlib.Logic.Relation.0.Relation.«_aux_Mathlib_Logic_Relation___macroRules__private_Mathlib_Logic_Relation_0_Relation_term_∘r__1»` | `Mathlib.Logic.Relation:147` | notation | 0 | 0 | 0 | 0 | 0 | 12 | 12 |
| `Lean.«term∃__,_»` | `Lean.«_aux_Init_BinderPredicates___macroRules_Lean_term∃__,__1»` | `Init.BinderPredicates:42` | macro_rules (quotation) | 0 | 0 | 0 | 2 | 9 | 0 | 11 |
| `List.«term_<+_»` | `List.«_aux_Init_Data_List_Basic___macroRules_List_term_<+__1»` | `Init.Data.List.Basic:1102` | notation | 0 | 0 | 0 | 0 | 11 | 0 | 11 |
| `«term_∉_»` | `«_aux_Init_Notation___macroRules_term_∉__1»` | `Init.Notation:421` | notation | 0 | 0 | 0 | 1 | 9 | 0 | 10 |
| `Lean.Parser.Term.typeAscription` | `Lean.Elab.Term.expandTypeAscription` | `Lean.Elab.BuiltinNotation:421` | Lean handler | 0 | 0 | 0 | 9 | 0 | 0 | 9 |
| `Mathlib.Notation.«term∃!_,_»` | `Mathlib.Notation.«_aux_Mathlib_Basic_ExistsUnique___macroRules_Mathlib_Notation_term∃!_,__1»` | `Mathlib.Basic.ExistsUnique:43` | macro (Lean RHS) | 0 | 0 | 0 | 9 | 0 | 0 | 9 |
| `«term_-_»` | `«_aux_Init_Notation___macroRules_term_-__2»` | `Init.Notation:306` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 8 | 0 | 8 |
| `«term__[_]_?»` | `«_aux_Init_GetElem___macroRules_term__[_]_?_1»` | `Init.GetElem:116` | macro (quotation) | 0 | 0 | 0 | 0 | 8 | 0 | 8 |
| `tacticGet_elem_tactic` | `_aux_Init_Tactics___macroRules_tacticGet_elem_tactic_1` | `Init.Tactics:2744` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 6 | 0 | 6 |
| `«term#[_,]»` | `«_aux_Init_Data_Array_Basic___macroRules_term#[_,]_1»` | `Init.Data.Array.Basic:31` | macro_rules (quotation) | 0 | 0 | 6 | 0 | 0 | 0 | 6 |
| `«term__[_]»` | `«_aux_Init_GetElem___macroRules_term__[_]_1»` | `Init.GetElem:82` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 6 | 0 | 6 |
| `Lean.Parser.Tactic.tacticInfer_instance` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticInfer_instance_1` | `Init.Tactics:518` | macro (quotation) | 0 | 1 | 4 | 0 | 0 | 0 | 5 |
| `Lean.Parser.Tactic.tacticLet__` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticLet___1` | `Init.Tactics:980` | macro (quotation) | 0 | 0 | 1 | 3 | 1 | 0 | 5 |
| `Lean.Parser.Term.matchExpr` | `Lean.Elab.Term.expandMatchExpr` | `Lean.Elab.MatchExpr:207` | Lean handler | 0 | 0 | 5 | 0 | 0 | 0 | 5 |
| `tacticFunext___` | `_aux_Init_NotationExtra___macroRules_tacticFunext____1` | `Init.NotationExtra:281` | macro_rules (quotation) | 0 | 0 | 2 | 1 | 0 | 2 | 5 |
| `«term_&&_»` | `«_aux_Init_Notation___macroRules_term_&&__1»` | `Init.Notation:412` | notation | 0 | 3 | 2 | 0 | 0 | 0 | 5 |
| `«term_>>=_»` | `«_aux_Init_Notation___macroRules_term_>>=__1»` | `Init.Notation:429` | notation | 0 | 0 | 0 | 0 | 5 | 0 | 5 |
| `Lean.Parser.Tactic.tacticSuffices_` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticSuffices__1` | `Init.Tactics:951` | macro (quotation) | 0 | 0 | 0 | 1 | 3 | 0 | 4 |
| `Lean.Parser.Term.suffices` | `Lean.Elab.Term.expandSuffices` | `Lean.Elab.BuiltinNotation:149` | Lean handler | 0 | 0 | 0 | 1 | 3 | 0 | 4 |
| `List.«term_~_»` | `List.«_aux_Init_Data_List_Basic___macroRules_List_term_~__1»` | `Init.Data.List.Basic:1868` | notation | 0 | 0 | 0 | 0 | 4 | 0 | 4 |
| `«term__[_]'_»` | `«_aux_Init_GetElem___macroRules_term__[_]'__1»` | `Init.GetElem:86` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 4 | 0 | 4 |
| `Batteries.Tactic.seq_focus` | `Batteries.Tactic._aux_Batteries_Tactic_SeqFocus___macroRules_Batteries_Tactic_seq_focus_1` | `Batteries.Tactic.SeqFocus:50` | macro (quotation) | 0 | 0 | 0 | 0 | 3 | 0 | 3 |
| `Lean.Parser.Tactic.tacticRfl` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticRfl_3` | `Init.Tactics:482` | macro_rules (quotation) | 0 | 0 | 2 | 1 | 0 | 0 | 3 |
| `Lean.Parser.Term.termReturn` | `Lean.Elab.Term.expandTermReturn` | `Lean.Elab.Do.Switch:35` | Lean handler | 1 | 0 | 2 | 0 | 0 | 0 | 3 |
| `Lean.«termSatisfies_binder_pred%__»` | `Lean.«_aux_Init_BinderPredicates___macroRules_Lean_termSatisfies_binder_pred%___5»` | `Init.BinderPredicates:63` | binder_predicate | 0 | 0 | 0 | 3 | 0 | 0 | 3 |
| `List.«term_<+:_»` | `List.«_aux_Init_Data_List_Basic___macroRules_List_term_<+:__1»` | `Init.Data.List.Basic:1134` | notation | 0 | 0 | 0 | 0 | 3 | 0 | 3 |
| `boolIfThenElse` | `_aux_Init_Notation___macroRules_boolIfThenElse_1` | `Init.Notation:519` | macro_rules (quotation) | 0 | 1 | 0 | 0 | 2 | 0 | 3 |
| `«term_>_»` | `«_aux_Init_Notation___macroRules_term_>__2»` | `Init.Notation:391` | macro_rules (quotation) | 0 | 1 | 0 | 2 | 0 | 0 | 3 |
| `«term_&#124;&#124;_»` | `«_aux_Init_Notation___macroRules_term_&#124;&#124;__1»` | `Init.Notation:413` | notation | 0 | 1 | 2 | 0 | 0 | 0 | 3 |
| `«term_≥_»` | `«_aux_Init_Notation___macroRules_term_≥__2»` | `Init.Notation:392` | macro_rules (quotation) | 0 | 1 | 0 | 2 | 0 | 0 | 3 |
| `«term{_}»` | `«_aux_Init_NotationExtra___macroRules_term{_}_1»` | `Init.NotationExtra:349` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 3 | 0 | 3 |
| `Lean.Parser.Term.doIf` | `Lean.Elab.Do.expandDoIf` | `Lean.Elab.BuiltinDo.If:21` | Lean handler | 0 | 0 | 2 | 0 | 0 | 0 | 2 |
| `Lean.Parser.Term.doLetExpr` | `_private.Lean.Elab.BuiltinDo.MatchExpr.0.Lean.Elab.Do.expandDoLetExpr` | `Lean.Elab.BuiltinDo.MatchExpr:20` | Lean handler | 0 | 0 | 2 | 0 | 0 | 0 | 2 |
| `Lean.Parser.«command_Simproc_decl_(_):=_»` | `Lean.Parser.«_aux_Init_Simproc___macroRules_Lean_Parser_command_Simproc_decl_(_):=__1»` | `Init.Simproc:111` | macro_rules (Lean RHS) | 0 | 0 | 2 | 0 | 0 | 0 | 2 |
| `Lean.termM!_` | `Lean._aux_Lean_Message___macroRules_Lean_termM!__1` | `Lean.Message:856` | macro_rules (Lean RHS) | 0 | 0 | 2 | 0 | 0 | 0 | 2 |
| `Lean.«termSatisfies_binder_pred%__»` | `Lean.«_aux_Init_BinderPredicates___macroRules_Lean_termSatisfies_binder_pred%___3»` | `Init.BinderPredicates:59` | binder_predicate | 0 | 0 | 0 | 0 | 2 | 0 | 2 |
| `List.«term_<:+_»` | `List.«_aux_Init_Data_List_Basic___macroRules_List_term_<:+__1»` | `Init.Data.List.Basic:1226` | notation | 0 | 0 | 0 | 0 | 2 | 0 | 2 |
| `term!_` | `_aux_Init_Notation___macroRules_term!__1` | `Init.Notation:414` | notation | 0 | 1 | 0 | 0 | 1 | 0 | 2 |
| `«term__[_]_!»` | `«_aux_Init_GetElem___macroRules_term__[_]_!_1»` | `Init.GetElem:122` | macro (quotation) | 0 | 0 | 0 | 0 | 2 | 0 | 2 |
| `Function.«term↿_»` | `Function.«_aux_Mathlib_Logic_Function_Basic___macroRules_Function_term↿__1»` | `Mathlib.Logic.Function.Basic:1021` | notation | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| `Lean.Parser.Command.mutual` | `Lean.Elab.Command.expandMutualNamespace` | `Lean.Elab.Declaration:239` | Lean handler | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| `Lean.Parser.Command.mutual` | `Lean.Elab.Command.expandMutualPreamble` | `Lean.Elab.Declaration:278` | Lean handler | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| `Lean.Parser.Tactic.tacticAnd_intros` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticAnd_intros_1` | `Init.Tactics:1407` | macro_rules (quotation) | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| `Lean.Parser.Tactic.tacticTrivial` | `Lean.Parser.Tactic._aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticTrivial_5` | `Init.Tactics:1538` | macro_rules (quotation) | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| `Lean.Parser.Tactic.«tacticNext_=>_»` | `Lean.Parser.Tactic.«_aux_Init_Tactics___macroRules_Lean_Parser_Tactic_tacticNext_=>__1»` | `Init.Tactics:348` | macro (Lean RHS) | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `Lean.Parser.Term.show` | `Lean.Elab.Term.expandShow` | `Lean.Elab.BuiltinNotation:109` | Lean handler | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| `List.«term_<:+:_»` | `List.«_aux_Init_Data_List_Basic___macroRules_List_term_<:+:__1»` | `Init.Data.List.Basic:1242` | notation | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `Mathlib.Tactic.ByCases.byCases!` | `Mathlib.Tactic.ByCases._aux_Mathlib_Tactic_ByCases___macroRules_Mathlib_Tactic_ByCases_byCases!_1` | `Mathlib.Tactic.ByCases:37` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `Mathlib.Tactic.Contrapose.contrapose` | `Mathlib.Tactic.Contrapose._aux_Mathlib_Tactic_Contrapose___macroRules_Mathlib_Tactic_Contrapose_contrapose_1` | `Mathlib.Tactic.Contrapose:88` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `Mathlib.Tactic.tacticUse_discharger` | `Mathlib.Tactic._aux_Mathlib_Tactic_Use___macroRules_Mathlib_Tactic_tacticUse_discharger_1` | `Mathlib.Tactic.Use:152` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| `tacticGet_elem_tactic_extensible` | `_aux_Init_Data_Range_Polymorphic_GetElemTactic___macroRules_tacticGet_elem_tactic_extensible_1` | `Init.Data.Range.Polymorphic.GetElemTactic:25` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `«tacticBy_cases_:_»` | `«_aux_Init_ByCases___macroRules_tacticBy_cases_:__1»` | `Init.ByCases:22` | macro_rules (quotation) | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| `«term_*_»` | `«_aux_Init_Notation___macroRules_term_*__2»` | `Init.Notation:307` | macro_rules (quotation) | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `«term_<$>_»` | `«_aux_Init_Notation___macroRules_term_<$>__1»` | `Init.Notation:428` | notation | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| `«term∅»` | `«_aux_Init_Core___macroRules_term∅_1»` | `Init.Core:581` | notation | 0 | 1 | 0 | 0 | 0 | 0 | 1 |

**Total: 7068** across 101 kind/handler pairs. Source locations are declaration ranges from the six modules plus Lean imported with server/private data. A macro_rules declaration can have several clauses; the source form is distinct from executable support in Löb.

**One-step replay.** For each invocation, run the registered handler again on its real input in Lean and in Löb. Both start with the same quotation context (the main module) and next scope (2). Selecting the recorded handler matters: for example, the tactic evaluator can backtrack among three different `rfl` rules. No expected expansion is supplied to Löb. The comparison covers syntax kinds, arity, atoms, raw identifier spelling, and full printed identifier names including macro scopes; it does not compare SourceInfo, pre-resolution metadata, or subsequent tactic success.

| Module | Matching one-step outputs |
|---|---:|
| Init.Prelude | 1,090 / 1,090 |
| Init.Core | 1,357 / 1,357 |
| Mathlib.Basic.Logic.Basic | 1,512 / 1,512 |
| Mathlib.Logic.Function.Basic | 1,222 / 1,222 |
| Mathlib.Data.List.Basic | 1,315 / 1,315 |
| Mathlib.Logic.Relation | 572 / 572 |

No scope renaming was necessary in this controlled replay. This does not establish that an independently running elaborator has already consumed the same number of scopes. The command driver can bracket work with `parser_enter_quot_context` and `parser_leave_quot_context`; `parser_command_hint` takes the trimmed command text and `parser_declaration_hint` takes the declaration name.

To reproduce, with the built Mathlib on LEAN_PATH:

```sh
blood build --dev loeb.elab.macro_replay.main -o /tmp/loeb-macro-replay
elan run leanprover/lean4:v4.35.0 lean --run bench/elab/parser_macro_inventory.lean "$SOURCE" "$MODULE" /tmp/macro-cases.jsonl
python3 bench/elab/parser_macro_compare.py "$MODULE" /tmp/macro-cases.jsonl \
  --runner /tmp/loeb-macro-replay --search "$LEAN_PATH:$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)/lib/lean"
```

**Scope of the inventory.** Lean's own `liftMacroM` notes that recursive calls to `expandMacro?` inside a macro are not recorded in InfoTrees. These are counts of observable expansion events, not a global invocation counter. Neither term-mode nor tactic-mode `calc` appeared as a registered macro here: Lean 4.35 implements them as a term elaborator and tactic elaborator, respectively.
