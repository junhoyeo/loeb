import Lean
open Lean
def b1 (s : Syntax) : Nat := match s with
  | `($_ + $_) => 1
def b2 (s : Syntax) : Nat := match s with
  | `($_ + $_) => 1
  | _ => 0
  | `($_ * $_) => 2
def b3 : MacroM Term := ``(unknownName 1)
def b4 (x : Nat) : MacroM Term := `(f $x)
def b5 (xs : Array Term) : MacroM Term := `(f $xs)
def b6 (s : Syntax) : Nat := match s with
  | `($(f 1)) => 1
  | _ => 0
