-- lean: reject
def f (xs : Array Nat) : Nat := match xs with
  | #[a] => a
