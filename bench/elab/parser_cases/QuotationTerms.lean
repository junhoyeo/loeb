import Lean
open Lean
namespace Quot1
def a1 : MacroM Term := `(1)
def a2 (x : Term) : MacroM Term := `(f $x)
def a3 (x : Ident) (y : Term) : MacroM Term := `(fun $x => $y + x)
def a4 (x : Term) : MacroM (TSyntax `tactic) := `(tactic| exact $x)
def a5 (x : Term) : MacroM (TSyntax `tactic.seq) := `(tactic| intro h; exact $x)
def a6 : MacroM Command := `(def foo := Nat.succ 1)
def a7 (xs : Array Term) : MacroM Term := `(f $xs*)
def a8 (xs : Array Term) : MacroM Term := `([$xs,*])
def a9 (x : Option Ident) (t : Term) : MacroM Term := `(match $[$x:ident :]? $t with | _ => 1)
def a10 (xs : Array Ident) (ts : Array Term) : MacroM Term := `(fun $[($xs : $ts)]* => 1)
def a11 (xs ts : Array Term) : MacroM Term := `([$[($xs, $ts)],*])
def a12 (x : Term) : MacroM Term := `(g $(quote 3) $x "s" 'c' `n)
def a13 (n : Name) : MacroM Term := `($(mkIdent n) + 1)
def a14 : MacroM Term := ``(Nat.succ 1)
def a15 (x : TSyntax `tactic) : MacroM (TSyntax `tactic) := `(tactic| · $x:tactic)
def a17 (xs : Array Name) : MacroM Term := `([$[$(xs.map mkIdent)],*])
def a18 : MacroM Term := `(`($$x))
end Quot1
namespace Quot2
def m1 : Syntax → Nat
  | `($_ + $_) => 1
  | _ => 0
def m2 (s : Syntax) : Option Syntax := match s with
  | `($x + $_) => some x
  | `(($x)) => some x
  | _ => none
def m3 (s : Syntax) : Nat := match s with
  | `($_:ident) => 1
  | `(1) => 2
  | `($x) => x.raw.getNumArgs
def m4 (s : Syntax) : Array Term := match s with
  | `([$xs,*]) => xs.getElems
  | `(f $xs*) => xs
  | _ => #[]
def m5 (s : Syntax) : Option Term := match s with
  | `(tactic| exact $x) => some x
  | _ => none
def m6 (s : Syntax) : Nat := match s with
  | `(tactic| simp $[at $_]?) => 1
  | _ => 0
def m7 (s : Syntax) : Array Ident := match s with
  | `(fun $[$xs:ident]* => $_) => xs
  | _ => #[]
def m8 (s t : Syntax) : Nat := match s, t with
  | `($_ + $_), `($_ * $_) => 1
  | _, _ => 4
def m9 (s : Syntax) : MacroM Term := do
  match s with
  | `($x + $y) => `($y + $x)
  | `($x:ident) => return x
  | _ => Macro.throwUnsupported
def m10 (s : Syntax) : MacroM Nat := do
  let `($x:num) := s | return 0
  return x.getNat
def m11 (s : Syntax) : Array (Term × Term) := match s with
  | `([$[($xs, $ys)],*]) => xs.zip ys
  | _ => #[]
def m12 (s : Syntax) : Option Ident := match s with
  | `(tactic| cases $[$h :]? $_:term) => h.bind fun x => match x with | `(_root_.Lean.binderIdent| $i:ident) => some i | _ => none
  | _ => none
def m13 (s : Syntax) : Syntax := match s with
  | s@`($_ + $_) => s
  | t => t[0]
end Quot2
