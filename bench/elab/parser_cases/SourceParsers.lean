import Lean
open Lean Parser Term
namespace A
def arrow : Parser := leading_parser unicodeSymbol " ⟶ " " ~~> "
def pair := leading_parser num >> arrow >> num
def optName : Parser := leading_parser (ppSpace >> Term.binderIdent) <|> withResetCache hygieneInfo
def label := leading_parser Term.binderIdent >> " : "
def optName2 : Parser := leading_parser (label <|> hygieneInfo) >> num
def lhs : Parser := optName >> many (ppSpace >> checkColGt "indented" >> letIdBinder) >> optType
def alts : Parser := leading_parser withPosition <| ppRealGroup <| many1Indent (ppSpace >> ppGroup matchAlt)
syntax "ka " pair : term
syntax "kb" lhs : tactic
syntax "kc " optName2 : term
syntax (name := kdd) "kd" alts : term
syntax part := (num <|> str)+
syntax (name := parts) "ke" part,* : term
end A
open A
#check_failure ka 1 ⟶ 2
#check_failure ka 1 ~~> 2
#check_failure `(tactic| kb x y : Nat)
#check_failure `(tactic| kb)
#check_failure (kc x : 1)
#check_failure (kc 1)
#check_failure (ke 1 "a", 2)
#check_failure kd | 1 => 2 | 3 => 4
#check_failure `(kd $xs:matchAlt*)
#check_failure `(kd $xs:matchAlt* | $x => $y)
#check_failure `(pair| $x ~~> 3)
#check_failure `(part| 2 "a" 1)
#check_failure `(kdd| kd | 1 => 2)
#check_failure `(Parser.Module.import| $[public]? $[meta]? import $[all]? $n:ident)
#check_failure `(Parser.Module.header| $[module]? $[prelude]? $_*)
namespace N1
scoped notation a " ::: " b => Nat.add a b
end N1
namespace N2
open N1
#check 1 ::: 2
scoped notation a " ::: " b => Nat.mul a b
#check 1 ::: 2
end N2
namespace N1
#check 1 ::: 2
open N2
#check 1 ::: 2
end N1
structure Foo where
  x : Nat
set_option quotPrecheck false in
local notation "f₀" => foo
#check_failure f₀
