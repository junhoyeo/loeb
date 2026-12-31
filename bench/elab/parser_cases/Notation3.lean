import Mathlib.Util.Notation3
import Mathlib.Tactic.ScopedNS
open Mathlib
def big (f : Nat → Nat) : Nat := f 0
def two (f g : Nat → Nat) : Nat := f 0 + g 1
notation3 "⨁⨁ " (...)", " r:60:(scoped f => big f) => r
#check ⨁⨁ x, x + 1
#check ⨁⨁ x : Nat, x + 1
#check ⨁⨁ (x) (y : Nat), x + y
notation3 "TT " (...) " | " n ", " r:(scoped p => two p) " ; " q:(scoped p => p n) => r q
notation3 (name := pp) (prettyPrint := false) "PP[" L "]" (...)", "r:67:(scoped f => two f L) => r
#check PP[Nat.succ] x, x
#check PP[Nat.succ] (x < 5), x
namespace Foo
scoped notation3 "SS " (...)", " r:(scoped f => big f) => r
local notation3 "LL" n => n + 1
#check SS x, LL x
end Foo
open Foo in
#check SS x, x
section
scoped[Bar] notation3 "BB " (...)", " r:(scoped f => big f) => r
scoped[Bar] notation3 (name := bz) "BZ " x:100 => big x
end
open Bar
#check BB x, x
#check BZ Nat.succ
