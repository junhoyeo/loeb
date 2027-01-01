-- lean: reject

namespace A
def f.{u} (_ : Type u) : Nat := 0
end A
namespace B
def f.{u} (_ : Type u) (_ : Nat) : Nat := 1
end B
namespace C
def f.{u,v} (_ : Type u) (_ : Type v) (_ : Nat) : Nat := 1
end C
open A C
def x : Nat := f.{0,0} Nat Nat 3
