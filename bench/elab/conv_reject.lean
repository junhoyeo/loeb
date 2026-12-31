import Mathlib.Tactic.Ring
/-! Uses of `conv` that Lean 4.35.0 rejects. `conv_corpus.py reject` checks that Lean still does,
and that Löb rejects each one too. -/

variable (a b c : Nat) (f : Nat → Nat) (g : Nat → Nat → Nat) (p q : Prop)

theorem unsolved : a + 0 = b := by conv => lhs; rw [Nat.add_zero]
theorem lhs_of_variable : a = b := by conv => lhs; lhs
theorem no_rewrite : a + b = b + a := by conv => lhs; rw [Nat.mul_comm]
theorem rewrite_outside_the_focus (h : a = c) : b = a := by conv => lhs; rw [h]
theorem wrong_side : a + 0 = a := by conv => rhs; rw [Nat.add_zero]
theorem arg_too_large : g a b = g a b := by conv => lhs; arg 3
theorem arg_negative_too_large : g a b = g a b := by conv => lhs; arg -3
theorem arg_of_variable : a = a := by conv => lhs; arg 1
theorem arg_dependent (P : (n : Nat) → Fin n → Prop) (i : Fin a) (h : P a i) : P a i := by
  conv => arg 1; rw [← Nat.add_zero a]
theorem enter_too_deep : f a = f a := by conv => enter [1, 1, 1]
theorem ext_without_binder : f a = f a := by conv => lhs; ext x
theorem ext_too_many : (fun x : Nat => x) = id := by conv => lhs; ext x y
theorem congr_of_variable : a = a := by conv => lhs; congr
theorem fun_of_variable : a = a := by conv => lhs; fun
theorem pattern_absent (k : Nat → Nat) : f a = f b := by conv in k _ => skip
theorem pattern_occurrence_absent : f a = f b := by conv in (occs := 3) f _ => skip
theorem pattern_occurrence_zero : f a = f a := by conv => pattern (occs := 0) f _
theorem change_not_defeq : a + b = b + a := by conv => lhs; change b + a
theorem change_ill_typed : a = a := by conv => lhs; change True
theorem unfold_unknown : a = a := by conv => lhs; unfold noSuchDefinition
theorem delta_variable : a = a := by conv => lhs; delta a
theorem at_unknown (h : p) : p := by conv at k => skip
theorem at_changes_goal (h : a + 0 = b) : a + 0 = b := by
  conv at h => lhs; rw [Nat.add_zero]
  conv at h => lhs; rw [Nat.add_zero]
theorem not_an_equation : p ∧ q := by conv => rhs
theorem other_goal_left : g a b = g b a := by conv => lhs; congr; rw [Nat.add_zero]
theorem focus_unclosed : f (a + 0) = f b := by conv => { lhs; arg 1; { rw [Nat.mul_zero] } }
theorem erw_wrong : a * b = b := by conv => lhs; erw [Nat.zero_add]
theorem conv_rhs_wrong : a = a * 0 := by conv_rhs => rw [Nat.zero_mul]
theorem tactic_leaves_goal : a = b := by conv => tactic => skip
theorem first_all_fail : a = b := by conv => first | lhs; rw [Nat.add_zero] | rhs; rw [Nat.mul_zero]
