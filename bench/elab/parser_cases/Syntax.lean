import Lean
open Lean
namespace A
syntax "k1 " ("aq" num)* : term
#check_failure `(k1 aq 1 aq 2)
syntax "k2 " ("aq" num)? : term
#check_failure `(k2 aq 1)
syntax "k3 " (&"aa" <|> "bbb" <|> num) : term
#check_failure `(k3 aa)
#check_failure `(k3 bbb)
#check_failure `(k3 3)
syntax "k4 " atomic("xx" "yy") ppSpace term:max : term
#check_failure `(k4 xx yy 3)
syntax k5t := "[" sepBy1(ident, "|", " | ", allowTrailingSep) "]"
syntax "k5 " k5t+ : term
#check_failure `(k5 [a|b|] [c])
syntax:60 term:61 " ⊕⊕ " term:60 : term
#check_failure `(1 ⊕⊕ 2 ⊕⊕ 3)
syntax term noWs "‼" : term
#check_failure `(x‼)
syntax (name := foo) (priority := high) "k6" group("(" ident ")") : term
#check_failure `(k6 (x))
declare_syntax_cat jj
syntax num : jj
syntax "<" jj,+,? ">" : jj
syntax "`[jj|" jj "]" : term
syntax "k7 " jj,* : term
#check_failure `(k7 1, <1,<2>,>)
#check_failure `[jj|<1>]
macro "k8 " x:ident noWs ":" y:term ppSpace : term => `(fun $x => $y)
#check_failure `(k8 a:b)
macro "k9 " xs:term,+ : term => `([$xs,*])
#check k9 1, 2
macro "k10 " x:(ppSpace num) : term => `($x)
#check k10 1
syntax "ka " unicode("⟶⟶", "=>>>") term : term
#check_failure `(ka ⟶⟶ 1)
#check_failure `(ka =>>> 1)
syntax "kb " !"xx" ident : term
#check_failure `(kb y)
syntax "kc " interpolatedStr(term) : term
#check_failure `(kc "a{1}b")
syntax "kd " many1Indent("zz" num) : term
#check_failure `(kd
    zz 1
    zz 2)
macro "ke " t:tacticSeq : tactic => `(tactic| ($t))
example : True := by ke trivial
syntax "kf " withPosition((colGe num)+) : tactic
macro_rules | `(tactic| kf $_*) => `(tactic| trivial)
example : True := by kf 1 2
syntax "kg " Parser.Term.letDecl : term
#check_failure `(kg x := 2)
scoped syntax "kh " str : term
#check_failure `(kh "s")
notation:50 a " ≐≐ " b:51 => Eq a b
#check 1 ≐≐ 2
#check A.foo
syntax "ki" num ppSpace "," : command
#check_failure `(ki 1 ,)
elab "kj" n:num : command => logInfo n
kj 3
local macro "kl " x:term : term => `($x)
#check kl 1
end A
#check 1
section
macro (priority := low - 1) "zz " t:term : term => `($t)
macro (priority := low) "zz " t:term " ;;" : term => `($t)
syntax:(max+1) "yy " term:(max - 1) : term
syntax (priority := (default + 1)) "zz " num : term
#check zz 1
#check zz 1 ;;
#check_failure `(yy x y)
end
section
open Lean Parser
-- An alias goes before its declaration: `ppSpace` adds no node, so there is no group.
syntax kmArgs := num (ppSpace ident)*
syntax "km " kmArgs : term
#check_failure `(km 1 a b)
end
