-- lean: accept

-- Dot notation names the receiver. A receiver behind a definition that unfolds to a function type
-- still makes the parameters that its type mentions implicit.
def Below (r s : Nat → Nat → Prop) : Prop := ∀ a b, r a b → s a b
theorem lift {r s : Nat → Nat → Prop} (h : Below r s) : Below r s := h
inductive Closure (r : Nat → Nat → Prop) : Nat → Nat → Prop where
  | base {a b : Nat} : r a b → Closure r a b
theorem Closure.lift {r s : Nat → Nat → Prop} (h : Below r s) : Below (Closure r) (Closure s)
  | _, _, .base h' => .base (h _ _ h')
theorem receiver {r s : Nat → Nat → Prop} (h : Below r s) (a b : Nat) (hab : Closure r a b) : Closure s a b :=
  hab.lift h
-- `@(...)` turns implicit lambdas off, also for the term in the parentheses.
class Swaps (r : Nat → Nat → Prop) : Prop where
  swap (a b : Nat) : r a b → r b a
theorem noLambda (r : Nat → Nat → Prop) (h : Swaps r) : ∀ {a b}, r a b → r b a := @(h.swap)
theorem noLambdaPipe (r : Nat → Nat → Prop) (h : Swaps r) : ∀ {a b}, r a b → r b a := @(h |>.swap)
