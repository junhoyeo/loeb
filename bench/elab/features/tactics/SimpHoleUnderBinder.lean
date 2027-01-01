-- lean: accept
theorem allOf {α : Type} {p q : α → Prop} (l : List α) (h : ∀ a, a ∈ l → p a → q a) (hp : ∀ a, a ∈ l → p a) : (∀ a, a ∈ l → q a) = True :=
  propext ⟨fun _ => trivial, fun _ a ha => h a ha (hp a ha)⟩

def abs' (n : Int) : Int := if 0 ≤ n then n else -n
theorem abs'_of_nonneg {n : Int} (h : 0 ≤ n) : abs' n = n := by simp [abs', h]
def total (f : Nat → Int) : Nat → Int
  | 0 => 0
  | n + 1 => total f n + f n
theorem total_nonneg {f : Nat → Int} {n : Nat} (h : ∀ i, i < n → 0 ≤ f i) : 0 ≤ total f n := by
  induction n with
  | zero => simp [total]
  | succ n ih => exact Int.add_nonneg (ih fun i hi => h i (Nat.lt_succ_of_lt hi)) (h n (Nat.lt_succ_self n))
theorem mul_self_nonneg' (a : Int) : 0 ≤ a * a := by
  cases Int.le_total 0 a with
  | inl h => exact Int.mul_nonneg h h
  | inr h => exact Int.mul_nonneg_of_nonpos_of_nonpos h h

theorem p1 (g : Nat → Int) (n : Nat) : abs' (total (fun i => g i * g i) n) = total (fun i => g i * g i) n := by
  simp [abs'_of_nonneg (total_nonneg fun _ _ => mul_self_nonneg' _)]
theorem p2 (g : Nat → Int) (c : Int) (h : ∀ n, total (fun i => g i * g i) n ≤ c) : ∀ n, abs' (total (fun i => g i * g i) n) ≤ c := fun M => by
  simpa [abs'_of_nonneg (total_nonneg fun _ _ => mul_self_nonneg' _)] using h M
theorem p3 (g : Nat → Int) (c : Int) (h : ∀ n, total (fun i => g i * g i) n ≤ c) : ∀ n, abs' (total (fun i => g i * g i) n) ≤ c := by
  refine fun M => ?_
  have hM := h M
  simp only [abs'_of_nonneg (total_nonneg fun _ _ => mul_self_nonneg' _)]
  exact hM
