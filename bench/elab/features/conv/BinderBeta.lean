-- lean: accept

-- Every binder gets a type without a beta redex at its head, but the equation keeps it.
theorem rhs (a b : Nat) (h : b = a) : @Eq ((fun X : Type => X) Nat) a b := by
  conv => rhs; rw [h]
theorem lhs (a b : Nat) (h : b = a) : @Eq ((fun X : Type => X) Nat) b a := by
  conv => lhs; rw [h]
theorem argument (f : (X : Type) → X → X → Prop) (a b : Nat) (h : b = a) (g : f _ a a) : f ((fun X : Type => X) Nat) a b := by
  conv => rhs; rw [h]
  exact g
theorem have_ (p : Nat → Prop) (h : ∀ x, p x) : ∀ x, p x := by
  have g : ∀ (y : (fun X : Type => X) Nat), p y := fun y => h y
  intro x
  exact g x
theorem forall_ : ∀ x : (fun X : Type => X) Nat, x = x := by
  intro x
  rfl
def function := fun x : (fun X : Type => X) Nat => x
-- The type of such a binder is still a metavariable when the function is built.
theorem holeType (α : Type) (p : α → Prop) (a : α) (h : p a) : ∃ x, (fun y => p y) x ∧ ∀ z, (fun y => p y) z → p z :=
  ⟨a, h, fun _ hz => hz⟩
