-- lean: accept
def a1 (xs : Array Nat) : Nat := match xs with
  | #[a] => a
  | _ => 0
def a2 (xs : Array Nat) : Nat := match xs with
  | #[] => 1
  | #[a, b] => a + b
  | #[_] => 2
  | _ => 0
def a3 : Array Nat → Bool → Nat
  | #[0, n], true => n
  | #[n, 1], false => n
  | #[], _ => 5
  | _, _ => 0
def a4 (xs : Array (Option Nat)) : Nat := match xs with
  | #[some a, none] => a
  | #[none, some b] => b
  | _ => 0
def a5 {α : Type u} (xs ys : Array α) (d : α) : α := match xs, ys with
  | #[x], #[_, y] => if true then x else y
  | #[], #[y] => y
  | _, _ => d
def a6 (xs : Array (Array Nat)) : Nat := match xs with
  | #[#[a], #[]] => a
  | #[ys] => ys.size
  | zs => zs.size
def a7 (xs : Array Nat) (h : xs.size = 2) : Nat := match xs, h with
  | #[a, _], _ => a
  | _, _ => 0
