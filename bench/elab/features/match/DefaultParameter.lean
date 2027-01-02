-- lean: accept

-- The matcher and the functional see the type of a parameter without its default value.
def o1 : (start len : Nat) → (step : Nat := 1) → List Nat
  | _, 0, _ => []
  | s, n+1, step => s :: o1 (s+step) n step
def o2 (l : List Nat) (k : Nat := 3) : Nat := match l, k with | [], k => k | _ :: as, k => o2 as (k+1)
def o3 : (k : Nat := 3) → Nat := fun k => k + 1
def o5 (lt : Nat → Nat → Bool := by exact (· < ·)) (a : Nat) : Bool := match a with | 0 => lt a 1 | _ => true
def o6 (n : Nat) (f : Nat → Nat := fun x => x) : Nat := if n = 0 then f n else (fun g : Nat → Nat => g n) f
def o8 (n : Nat) (h : n = n := rfl) : { m : Nat // m = n } := let k := h; ⟨n, k⟩
def a1 : (k : Nat := 1) → Nat
  | 0 => 1
  | _ => 2
def a2 (l : List Nat) (f : Nat → Nat := by exact id) : Nat :=
  match l with
  | [] => f 0
  | _ :: as => a2 as f
def a3 (f : Nat → Nat := id) (l : List Nat) : Nat :=
  match l with
  | [] => f 0
  | _ :: as => a3 f as
def a4 (l : List Nat) (k : Nat := 3) : Nat :=
  match l with
  | [] => k
  | _ :: as => a4 as (k + 1)
