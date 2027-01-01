-- lean: accept

theorem n1 (u : Nat → Option Nat) (n : Nat) (g : (k : Nat) → u n = some k → Nat) (p : Prop) (hp : p) :
    (match h : u n with | none => 1 | some z => g z h) = (match h : u n with | none => 1 | some z => g z h) ∧ p := by
  simp only [hp, and_true]
theorem n2 (u : Nat → Option Nat) (n : Nat) (p : Prop) (hp : p) (q : Nat → Prop)
    (hq : q (match h : u n with | none => 1 | some z => z)) :
    q (match h : u n with | none => 1 | some z => z) ∧ p := by
  simp only [hp, and_true]
  exact hq
