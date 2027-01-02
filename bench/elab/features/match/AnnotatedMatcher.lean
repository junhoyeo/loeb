/-! Lean shares a matcher only with one of the same value, annotations of the patterns included. They stay
where a pattern had to find the type of its discriminant. -/

namespace Binders
def a1 (α : Type) (p : Nat × List (α × Nat)) : Nat × List (α × Nat) := match p with | (n, acc) => (n, acc)
theorem d1 (α : Type) : True := by
  let f := fun (a : α) (n, acc) => (n-1, (a, n-1) :: acc)
  trivial
theorem d2 (α : Type) : True := by
  let f := fun (a : α) (n, acc) => ((n : Nat), (a, n) :: acc)
  trivial
theorem d3 (α : Type) : True := by
  let f := fun (_ : α) (n, acc) => (n : Nat) + acc
  trivial
theorem d4 (α : Type) : True := by
  let f := fun (a : α) p => match p with | (n, acc) => (n-1, (a, n-1) :: acc)
  trivial
theorem d5 : True := by
  let f := fun (n, acc) => (n-1, (n, n-1) :: acc)
  trivial
theorem d6 (α : Type) (a : α) : True := by
  let f := fun (n, acc) => (n-1, a :: acc)
  trivial
theorem d7 (α : Type u) : True := by
  let f := fun (a : α) (n, acc) => (n-1, (a, n-1) :: acc)
  trivial
def b0 (α : Type u) (p : Nat × List (α × Nat)) : Nat × List (α × Nat) := match p with | (n, acc) => (n, acc)
theorem d8 (α : Type u) : True := by
  let f := fun (a : α) (n, acc) => (n-1, (a, n-1) :: acc)
  trivial
end Binders

namespace Shapes
def o1 (o : Option Nat) : Nat := match o with | some x => x | none => 0
def o4 : Nat := let f := fun o => match o with | some x => x + (0 : Nat) | none => 0; 1
def o5 : Nat := let f := fun o => match o with | some (x : Nat) => x | none => 0; 1
def l1 (l : List Nat) : Nat := match l with | [] => 0 | a :: _ => a
def l3 : Nat := let f := fun l => match l with | [] => (0 : Nat) | a :: _ => a; 1
def n1 (n : Nat) : Nat := match n with | 0 => 0 | k + 1 => k
def n3 : Nat := let f := fun n => match n with | 0 => 0 | k + 1 => (k : Nat); 1
def b1 (b : Bool) : Nat := match b with | true => 1 | false => 0
def b2 : Nat := let f := fun b => match b with | true => 1 | false => 0; 1
def t1 (q : Nat × Nat × Nat) : Nat := match q with | (a, b, c) => a + b + c
def t2 : Nat := let f := fun (a, b, c) => (a : Nat) + b + c; 1
def t3 : Nat := let f := fun q => match q with | (a, b, c) => (a : Nat) + b + c; 1
def s1 (a b : Nat × Nat) : Nat := match a, b with | (x, _), (y, _) => x + y
def s3 (a : Nat × Nat) : Nat := let f := fun b => match a, b with | (x, _), (y, (_ : Nat)) => x + y; 1
def u1 (q : Option (Nat × Nat)) : Nat := match q with | some (a, b) => a + b | none => 0
def u2 : Nat := let f := fun q => match q with | some (a, b) => (a : Nat) + b | none => 0; 1
def e1 (q : Except String Nat) : Nat := match q with | .ok a => a | .error _ => 0
def e2 : Nat := let f := fun q => match q with | Except.ok a => (a : Nat) | Except.error (_ : String) => 0; 1
end Shapes
