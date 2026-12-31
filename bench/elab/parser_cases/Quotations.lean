import Mathlib.Algebra.BigOperators.Group.Finset.Defs
import Mathlib.Tactic.ScopedNS
open Lean Meta Parser
open BigOperators
#check_failure `(bigOpBinder| $x:ident)
#check_failure `(bigOpBinder| $x)
#check_failure `(bigOpBinder| x)
#check_failure `(BigOperators.bigOpBinder| $x:ident)
#check_failure `(BigOperators.bigOpBinder| $(⟨.missing⟩):ident)
#check_failure `(BigOperators.bigOpBinder| $(.mk .missing):ident : $t)
#check_failure `(∃ $xs:binderIdent*, $t)
#check_failure `(∃ $xs*, $t)
#check_failure `(Tactic.optConfig| $x:configItem*)
#check_failure `(Tactic.optConfig| $x*)
#check_failure `(attr| simp $x)
#check_failure `(Term.letDecl| $i:ident := $x)
#check_failure `(.$(mkIdent `pos) $x)
#check_failure `($x.$(mkIdent `pos))
#check_failure `($x |>.$(mkIdent `pos):ident)

section
open Lean.Elab.Command
#check_failure `(
          /-- Pretty -/
          @[$attrKind delab $(mkIdent key.key)]
          $vis:visibility aux_def delab_app $(mkIdent fullName) : Delab := 1)
#check_failure `(@[$attrKind delab $(mkIdent key.key)] def f := 1)
#check_failure `(@[$attrKind:attrKind delab $x] def f := 1)
#check_failure `($vis:visibility aux_def delab_app $(mkIdent fullName) : Delab := 1)
#check_failure `(/-- a -/ $vis:visibility aux_def delab_app $x : Delab := 1)
#check_failure `(@[simp] $vis:visibility aux_def delab_app $x : Delab := 1)
#check_failure `(visibility| private)
#check_failure `(visibility| public)
#check_failure `(attrKind| local)
#check_failure `($[$doc]? $(attr)? scoped[$ns] notation $(prec)? $(n)? $(prio)? $items* => $t)
#check_failure `($[$doc]? $(attr)? scoped[$ns] infix $prec $(n)? $(prio)? $x => $t)
#check_failure `($vis:visibility def f := 1)
#check_failure `($vis:visibility theorem f : 1 := 1)
#check_failure `(· $x)
#check_failure `(($h:hygieneInfo $x))
end
#check_failure `(tactic| intro $xs*)
#check_failure `(tactic| intro $x $y)
#check_failure `(tactic| intro $x)
#check_failure `(tactic| intro $x:ident)
#check_failure `(tactic| match $x:term with | _ => rfl)
#check_failure `(tactic| simp%$x only [$xs ,*] $g ?)
#check_failure `(f $x * $y)
#check_failure `(f $x *)
#check_failure `(attr| unknown_name)
#check_failure `(attr| instance 5)
#check_failure `(attr| simp)
#check_failure `(Lean.Parser.Term.matchAltExpr| | $x => $y)
#check_failure `(Lean.Parser.Term.bracketedBinderF| ($x : $y))
#check_failure `(Lean.Parser.Command.declModifiersF| private)
#check_failure `(Lean.Parser.Command.visibility| private)
