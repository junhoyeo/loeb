-- lean: accept

-- A local family of instances `m : Nat → Top α` gives the answer `m ?n`, which does not count. The search goes on to `t`.
class Top (α : Type) where
  n : Nat
class Good (α : Type) [Top α] : Prop where
  ok : True
theorem all {α : Type} [Top α] [Good α] (_ : Nat → Top α) : True := trivial
def f {α : Type} [Top α] (_ : α) : Nat := Top.n α

theorem a1 {α : Type} [t : Top α] (m : Nat → Top α) (x : α) : f x = f x := rfl
theorem a2 {α : Type} [t : Top α] [Good α] (m : Nat → Top α) : True := all m
theorem a3 {α : Type} [t : Top α] [Good α] (m : Nat → Top α) (h : ∀ n, @Good α (m n)) : True := all m
theorem a4 {α : Type} [t : Top α] (m : Nat → Top α) (h : ∀ n, @Good α (m n)) (x : α) : f x = f x := rfl
