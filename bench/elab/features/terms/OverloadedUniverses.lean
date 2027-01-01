-- lean: accept

-- Explicit universes of an overloaded name go to every candidate.
namespace A
def f.{u} (_ : Type u) : Nat := 0
end A
namespace B
def f.{u} (_ : Type u) (_ : Nat) : Nat := 1
end B
open A B
def e1 : Nat := f.{0} Nat
def e2 : Nat := f.{0} Nat 3
def e3 : Nat := f.{1} Type 3
def e4 : Nat := f Nat 3
def e5 : Nat → Nat := f.{0} Nat
def e6 : Nat := @f.{0} Nat
