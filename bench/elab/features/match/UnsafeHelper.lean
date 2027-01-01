-- lean: accept
/-! Local recursion in an unsafe definition is added as it is written, without a termination proof. -/
namespace UnsafeHelper

unsafe def count (n : Nat) : Nat :=
  let rec loop (i : Nat) : Nat := if i = 0 then n else loop (i - 1)
  loop n

unsafe def forever (n : Nat) : Nat := go n 0
where go (i acc : Nat) : Nat := go (i + 1) (acc + n)

unsafe def plain (as : Array Nat) : Nat :=
  let rec first (i : Nat) : Nat := as[i]'lcProof
  first 3

unsafe def each {m : Type → Type} [Monad m] (as : Array Nat) : m Nat :=
  let rec @[specialize] loop (i : Nat) : m Nat := do
    if i < 4 then
      let a := as[i]'lcProof
      match (← pure (some a)) with
      | none => pure 0
      | some b => loop (i + b)
    else pure i
  loop 3

unsafe def outer (n : Nat) : Nat :=
  let rec inner (i : Nat) : Nat := if i = 0 then outer i else inner (i - 1)
  inner (n + 1)

mutual
unsafe def ping (n : Nat) : Nat := step n
where step (i : Nat) : Nat := step (i + 1)
unsafe def pong (n : Nat) : Nat := ping (pong n)
end

def user (n : Nat) : Nat := n + 1
end UnsafeHelper
