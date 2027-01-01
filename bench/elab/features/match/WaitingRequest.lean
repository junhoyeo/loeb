-- lean: accept

-- The recursion is tried on each argument first. A request to Lean from such an attempt is sent after
-- the constants of the attempt are gone.
prelude
import Init.Data.Ord.Basic
import Init.Data.Nat.Lemmas
import Init.WFTactics

inductive Row where
  | nil
  | cons (n : Nat) (r : Row)

def Row.shares : Row → Row → Bool
  | .nil, _ => false
  | _, .nil => false
  | .cons a r, .cons b s =>
    match compare a b with
    | .eq => true
    | .lt => shares r (.cons b s)
    | .gt => shares (.cons a r) s
