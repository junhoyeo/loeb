inductive P : Nat → Nat → Type
  | nil (a : Nat) : P a a
  | cons {a b : Nat} (c : Nat) (p : P a b) : P a c

def P.w1 (w : Nat → Nat) : ∀ (i j : Nat), P i j → Nat
  | _, _, .nil _ => 1
  | _, _, .cons c p => P.w1 w _ _ p * w c

def P.w2 (w : Nat → Nat) : ∀ {i : Nat} {j : Nat}, P i j → Nat
  | _, _, .nil _ => 1
  | _, _, .cons c p => P.w2 w p * w c

def w3 {i : Nat} (j : Nat) : Nat := if h : i = 0 then j else w3 (i := i - 1) (j + 1)
termination_by i
decreasing_by exact Nat.sub_lt (Nat.pos_of_ne_zero h) Nat.one_pos
