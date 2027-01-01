-- lean: accept

-- In a module the matcher of a hidden body is private. Lean makes its splitter on demand when the next
-- function with the same match needs it.
module

public inductive Row where
  | nil
  | cons (n : Nat) (r : Row)

public def Row.shares : Row → Row → Bool
  | .nil, _ => false
  | _, .nil => false
  | .cons a r, .cons b s =>
    match compare a b with
    | .eq => true
    | .lt => shares r (.cons b s)
    | .gt => shares (.cons a r) s

public def Row.both : Row → Row → Row
  | .nil, s => s
  | r, .nil => r
  | .cons a r, .cons b s =>
    match compare a b with
    | .eq => .cons a (both r s)
    | .lt => .cons a (both r (.cons b s))
    | .gt => .cons b (both (.cons a r) s)

public def Row.coprime : Row → Row → Bool
  | .nil, _ => true
  | _, .nil => true
  | .cons a r, .cons b s =>
    match compare a b with
    | .eq => false
    | .lt => coprime r (.cons b s)
    | .gt => coprime (.cons a r) s
