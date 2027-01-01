-- lean: accept
/-! The tactic `match`: named holes, several patterns for one side, nested matches and recursion. -/

theorem a1 {P : Nat → Prop} (n : Nat) (h : ∀ n, P n) : P n := by
  match n with
  | 0 => exact h 0
  | n+1 => exact h (n+1)
theorem a2 {P : Nat → Prop} (n : Nat) (h : ∀ n, P n) : P n := by
  match n with
  | 0 => _
  | n+1 => ?foo
  · exact h 0
  case foo => exact h _
theorem a3 (a b : Nat) (h : a = 0 ∨ a = 1 ∨ a = 2) (k : a = b) : b = 0 ∨ b = 1 ∨ b = 2 := by
  match a, h with
  | _, .inl rfl => exact .inl k.symm
  | _, .inr (.inl rfl) | _, .inr (.inr rfl) =>
    subst k
    simp
theorem a4 (o : Option Nat) (h : o ≠ none) : ∃ n, o = some n := by
  match h' : o with
  | none => exact absurd rfl h
  | some n =>
    constructor
    · rfl
theorem a5 (p q : Prop) (h : p ∧ q) : q ∧ p := by
  match h with
  | ⟨a, b⟩ =>
    constructor
    · exact b
    · exact a
theorem a6 (l : List Nat) : l.length = l.length ∧ True := by
  constructor
  · match l with
    | [] => rfl
    | [x] => rfl
    | x :: y :: t =>
      match t with
      | [] => rfl
      | _ :: _ => rfl
  · trivial
def a7 (n : Nat) : Nat := by
  match n with
  | 0 => exact 1
  | m+1 => exact a7 m
theorem a8 : ∀ n : Nat, a7 n = 1 := by
  intro n
  match n with
  | 0 => rfl
  | m+1 => exact a8 m
theorem a9 (n : Nat) : ∀ x, x = n → x = n := by
  match n with
  | 0 => intro x h; exact h
  | _ => intro x h; exact h
theorem b1 (n m : Nat) (h : n = m) : m = n := by
  match (motive := ∀ k, n = k → k = n) m, h with
  | _, rfl => rfl
