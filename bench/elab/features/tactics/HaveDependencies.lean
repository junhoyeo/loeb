-- lean: accept
/-! The value of a `have` is no dependency: `revert`, `cases`, `rcases`, `split` and `match` see a hypothesis. -/

axiom P : Nat → Prop
axiom hp (n : Nat) : P n
axiom hq (n : Nat) : P n → n = n + 0
theorem r1 (n : Nat) (h : P n) : n = n := by
  have k := hp n
  have m := hq n k
  revert k
  intro k
  rfl
theorem r2 (n : Nat) (h : P n) : n = n := by
  have k := hp n
  revert n
  intro n h k
  rfl
theorem r3 (n : Nat) (h : P n) : P n := by
  have k := hp n
  match n with
  | 0 => exact k
  | n+1 => exact k
theorem r4 (n : Nat) (h : P n) : P n := by
  have k := hp n
  cases n with
  | zero => exact k
  | succ n => exact k
theorem r5 (n : Nat) (h : P n) : P n := by
  have k := hp n
  induction n with
  | zero => exact k
  | succ n ih => exact k
theorem r6 (n : Nat) (h : P n) : P n := by
  have k := hp n
  have m := hq n k
  rcases n with _ | n
  · exact k
  · exact k
theorem r7 (n : Nat) (h : P n) : P n :=
  have k := hp n
  match n with
  | 0 => k
  | n+1 => k
theorem r8 (n : Nat) (h : P n) : P n :=
  have k : P n := hp n
  match n, k with
  | 0, k => k
  | n+1, k => k
theorem r9 (n : Nat) (h : ∃ m, m = n) : P n := by
  have k := hp n
  obtain ⟨m, rfl⟩ := h
  exact k
theorem r10 (n m : Nat) (h : n = m) : P m := by
  have k := hp n
  subst h
  exact k
theorem r11 (n m : Nat) (h : n = m) : P m := by
  have k := hp n
  rw [h] at k
  exact k
theorem r12 (n m : Nat) (h : n = m) : P m := by
  have k := hp n
  simp only [h] at k
  exact k
theorem r13 (n : Nat) [Decidable (P n)] : (if P n then 1 else 1) = 1 := by
  have k := hp n
  split <;> rfl
theorem r14 (n : Nat) (o : Option Nat) (h : o = some n) : (match o with | none => 0 | some k => k) = n := by
  have k := h
  split
  · cases k
  · cases k; rfl
theorem t1 {α : Type} (x y : α) (p : α → Prop) (H : p x) (f : p x → x = y) (h : p x) : p y ∧ p y := by
  have := f H
  cases this
  exact ⟨H, h⟩
theorem t2 {α : Type} (x y : α) (p : α → Prop) (H : p x) (f : p x → x = y) (h : p x) : p y ∧ p y := by
  have e : x = y := f H
  cases e
  exact ⟨H, h⟩
theorem t3 {α : Type} (g : α → α) (x y : α) (p : α → Prop) (H : p x) (f : p x → g x = y) (h : p (g x)) : p y ∧ p y := by
  have := f H
  cases this
  exact ⟨h, h⟩
theorem t4 {α : Type} (g : α → α) (x y : α) (p : α → Prop) (H : p x) (f : p x → y = g x) (h : p (g x)) : p y ∧ p y := by
  have := f H
  cases this
  exact ⟨h, h⟩
theorem t5 {α : Type} (g : α → α) (x y : α) (p : α → Prop) (H : p x) (f : p x → y = g x) (h : p (g x)) : p y ∧ p y := by
  have := f H
  subst this
  exact ⟨h, h⟩
theorem t6 {α : Type} (g : α → α) (x y : α) (p : α → Prop) (H : p x) (f : p x → y = g x) (h : p (g x)) : p y ∧ p y := by
  have := f H
  rcases this with rfl
  exact ⟨h, h⟩
theorem t7 {α : Type} (g : α → α) (x y : α) (p : α → Prop) (H : p x) (f : p x → g x = y) (h : p y) : p (g x) ∧ p y := by
  have := f H
  obtain rfl := this
  exact ⟨h, h⟩
theorem t8 {α : Type} (x y : α × α) (p : α → Prop) (H : p x.1) (f : p x.1 → (x.1, x.2) = (y.1, y.2)) : p y.1 := by
  have := f H
  injection this with a b
  rw [← a]; exact H
theorem t9 {α : Type} (x y : α) (p : α → Prop) (H : p x) (f : p x → p y ∧ p x) : p y := by
  have := f H
  cases this with
  | intro l r => exact l
theorem t10 {α : Type} (x y : α) (p : α → Prop) (H : p x) (f : p x → ∃ z, p z ∧ z = y) : p y := by
  have := f H
  obtain ⟨z, hz, e⟩ := this
  cases e
  exact hz
