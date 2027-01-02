-- lean: accept
inductive Ev : Nat → Prop
  | zero : Ev 0
  | step {n : Nat} : Ev n → Ev (n + 2)

theorem h2 (P : Nat → Prop) (n : Nat) (h : ∀ n, P n) (f : ∀ n, Ev n) : P n := by
  have hm : Ev n := f n
  induction hm with
  | zero => exact h 0
  | step _ _ => exact h _

theorem h3 (P : Nat → Prop) (n k : Nat) (h : ∀ n, P n) (f : ∀ n, Ev n) : P (n + k) := by
  have hk : 0 ≤ k := Nat.zero_le k
  induction n generalizing k with
  | zero => exact h _
  | succ n ih => exact h _

theorem Ev.ind {p : (n : Nat) → Ev n → Prop} (zero : p 0 .zero) (step : ∀ n (h : Ev n), p n h → p (n + 2) h.step)
    {n : Nat} (h : Ev n) : p n h := by
  induction h with
  | zero => exact zero
  | step h ih => exact step _ h ih

theorem h4 (P : Nat → Prop) (n : Nat) (h : ∀ n, P n) (f : ∀ n, Ev n) : P n := by
  have hm : Ev n := f n
  induction hm using Ev.ind with
  | zero => exact h 0
  | step n _ _ => exact h _

theorem h5 (P : Nat → Prop) (n k : Nat) (h : ∀ n, P n) (f : ∀ n, Ev n) : P (n + k) := by
  have hm : Ev n := f n
  have hk : 0 ≤ k := Nat.zero_le k
  induction hm using Ev.ind generalizing k with
  | zero => exact h _
  | step n _ _ => exact h _

theorem h6 (P : Nat → Prop) (n k : Nat) (h : ∀ n, P n) (f : ∀ n, Ev n) : P (n + k) := by
  let j := k + 1
  have hj : j = k + 1 := rfl
  have hm : Ev n := f n
  induction hm using Ev.ind generalizing k with
  | zero => exact h _
  | step n _ _ => exact h _

theorem h7 (P : Nat → Prop) (n k : Nat) (h : ∀ n, P n) (f : ∀ n, Ev n) : P (n + k) := by
  let j := k + 1
  have hj : j = k + 1 := rfl
  have hm : Ev n := f n
  induction hm generalizing k with
  | zero => exact h _
  | step _ _ => exact h _
