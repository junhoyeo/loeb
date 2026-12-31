-- lean: accept
def f1 : Fin 3 → Nat
  | 0 => 5
  | 1 => 6
  | 2 => 7
def f2 : Fin 6 ⊕ Nat → Nat
  | .inl 0 => 1
  | .inl 1 => 2
  | .inl 2 => 3
  | .inl 3 => 4
  | .inl 4 => 5
  | .inl 5 => 6
  | .inr _ => 7
def f3 : Fin 3 → Bool → Nat
  | 0, true => 1
  | 1, _ => 2
  | 2, _ => 3
  | 0, false => 4
def f4 : BitVec 2 → Nat
  | 0 => 1
  | 1 => 2
  | _ => 3
def f5 : Option (Fin 2) → Nat
  | some 0 => 1
  | some 1 => 2
  | none => 3
def f6 : Int → Nat
  | 0 => 1
  | -1 => 2
  | 5 => 3
  | _ => 4
def f7 : Int → Nat
  | 0 => 1
  | .ofNat n => n
  | -1 => 2
  | .negSucc n => n
def f8 : Fin 4 → Nat
  | 2 => 1
  | _ => 0
def f9 : (n : Nat) → Fin n → Nat
  | 2, 0 => 1
  | 2, 1 => 2
  | _, _ => 0
def f10 : BitVec 1 → Nat
  | 0#1 => 1
  | 1#1 => 2
def f11 : BitVec 4 → Nat
  | 3#4 => 1
  | _ => 0
def f12 : UInt8 → Nat
  | 0 => 1
  | _ => 0
theorem f1_one : f1 1 = 6 := rfl
def h1 : Fin 3 → Fin 2 → Nat
  | 0, 0 => 1
  | 1, 1 => 2
  | 2, _ => 3
  | _, _ => 4
def h2 (x : Int) : Bool := match x with
  | -3 => true
  | 7 => false
  | _ => true
def h3 : Nat → Fin 2 → Nat
  | 0, 0 => 1
  | n + 1, 0 => n
  | _, 1 => 2
theorem h4 : ∀ x : Fin 2, x = 0 ∨ x = 1
  | 0 => .inl rfl
  | 1 => .inr rfl
def h5 : BitVec 8 → BitVec 8 → Nat
  | 0xff#8, 1 => 1
  | 2, _ => 2
  | _, _ => 3
