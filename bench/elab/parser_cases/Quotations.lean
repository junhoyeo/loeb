import Mathlib.Algebra.BigOperators.Group.Finset.Defs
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
