theorem swapped (p q : Prop) : p ∧ q → q ∧ p := fun h => match h with | ⟨a, b⟩ => ⟨b, a⟩
theorem grindSwapped (p q : Prop) (h : p ∧ q) : q ∧ p := by grind
@[simp] theorem addZero : ∀ n : Nat, n + 0 = n
  | 0 => rfl
  | n + 1 => congrArg Nat.succ (addZero n)
theorem grindAfterRecursion (a b : Nat) (h : a = b) : b = a := by grind
theorem statement (n : Nat) (h : (match n with | 0 => True | _ + 1 => False)) : n = 0 := by
  cases n with
  | zero => rfl
  | succ n => exact h.elim
theorem grindAfterStatement (p : Prop) (h : p) : p := by grind
