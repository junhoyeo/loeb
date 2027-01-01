-- lean: accept
module
public import Init.Data.Bool
public import Init.Omega
public section
@[inline] def al (n : Nat) (f : Nat → Bool) : Bool :=
  let rec loop : Nat → Bool
    | 0 => true
    | i + 1 => f (n - (i + 1)) && loop i
  loop n
private theorem al_loop {n : Nat} {f : Nat → Bool} (h : ∀ i, f i = true) : ∀ j, al.loop n f j = true := by
  intro j
  induction j with
  | zero => rfl
  | succ m ih => simp only [al.loop, Bool.and_eq_true]; exact ⟨h _, ih⟩
theorem al2 (a b : Nat) (h : a = b) : b = a := by omega
