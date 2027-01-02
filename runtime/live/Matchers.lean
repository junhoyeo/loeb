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
-- Each proof makes the equations of the matcher of `List.filterMap` again, and that takes numbers.
theorem firstFilterMap (f : Nat → Option Nat) (a : Nat) (l : List Nat) (ha : f a = none) (h : (a :: l).filterMap f = [] ∧ l ≠ []) : ∀ x ∈ l, f x = none := by
  have : l.filterMap f = [] := by grind
  grind
theorem secondFilterMap (f : Nat → Option Nat) (g : Nat → Nat) (a : Nat) (l : List Nat) (ha : f a = none) (h : (a :: l).filterMap f = (a :: l).map g) :
    ∀ x ∈ a :: l, f x = some (g x) := by
  have : (l.filterMap f).length = l.length + 1 := by grind
  grind
