-- lean: accept

def one (n : Nat) : Nat := dite (LT.lt Nat.zero n) (fun h => one Nat.zero) (fun _ => n)
termination_by n
decreasing_by exact h
def two (k n m : Nat) : Nat := dite (LT.lt Nat.zero n) (fun h => two k Nat.zero (Nat.succ m)) (fun _ => k)
termination_by n
decreasing_by exact h
def three (k : Nat) : Nat := go k k
where
  go (n m : Nat) : Nat := dite (LT.lt Nat.zero n) (fun h => go Nat.zero (Nat.succ m)) (fun _ => k)
  termination_by n
  decreasing_by exact h
def ack : Nat → Nat → Nat
  | 0, m => m + 1
  | n+1, 0 => ack n 1
  | n+1, m+1 => ack n (ack (n+1) m)
termination_by n m => (n, m)
def lt1 (n : Nat) : Nat := go n 0
where
  go (n : Nat) (acc : Nat) : Nat :=
    if h : n = 0 then acc else go (n / 2) (acc + 1)
  termination_by n
def lt2 (w : Nat) (n : Nat) : Nat := go 0 (Nat.zero_le _)
where
  go (i : Nat) (h : i ≤ w) : Nat :=
    if h : i < w then n + go (i + 1) (by omega) else 0
  termination_by w - i
