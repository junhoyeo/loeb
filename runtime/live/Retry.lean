-- The first attempt of each command makes a matcher or a lemma for `simp` before it reaches the
-- compiled tactic. The attempts after it make the same names again.
theorem matcherFirst (xs : List Nat) (a b : Nat) (h : a < b) :
    (match xs with | [] => a | _ :: _ => a) + 1 ≤ b := by
  cases xs <;> simp only <;> omega
theorem lemmaFirst (p q : Nat → Prop) (hp : ∀ n, p n ↔ q n) (hq : ∀ n, 0 < n → q n) (a b : Nat) (h : a < b) :
    p b ∧ a + 1 ≤ b := by
  refine ⟨by simp [hp]; exact hq b (by omega), ?_⟩
  omega
@[simp] theorem split (a b : Nat) (h : a < b) : a + 1 ≤ b ∧ a ≠ b := ⟨by omega, by omega⟩
theorem usesSplit (a b : Nat) (h : a < b) : a ≠ b ∧ a + 2 ≤ b + 1 := by
  refine ⟨by simp [h], ?_⟩
  omega
