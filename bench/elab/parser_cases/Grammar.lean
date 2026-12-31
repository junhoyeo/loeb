import Lean
open Lean Elab Meta Term Command
#eval 1 + 1
#eval! 2
#synth Inhabited Nat
#print Nat
#print axioms Nat.add_comm
#print sig Nat.add
#print equations Nat.add
#print "a"
#where
#version
def f1 (x : Nat) : MetaM Unit := do
  repeat
    if x == 1 then break
    else if x == 2 then
      continue
    else break
  repeat
    pure ()
  until x = 0
  while x == 3 do break
  assert! x == 1
  let_expr f a := (toExpr 1) | return
  match_expr (toExpr 2) with
  | OfNat.ofNat _ n _ => pure ()
  | _ => pure ()
  let_expr f a ← pure (toExpr 1) | do return
  let .some y := some 1 | return ()
  unless x == 1 do return
  try pure () catch e => throw e finally pure ()
  for h : i in [1,2], j in [3] do pure ()
  if let some z := some 2 then pure () else pure ()
  let rec g (n : Nat) := n
  let x := set_option pp.all true in 1
  let x := open Nat in 2
def f2 (x : Nat) : Nat := assert! x == 1; x
def f3 (x : Nat) : Nat :=
  assert! x == 1
  dbg_trace "a{x}"
  x
def f4 (e : Expr) : Option Expr := match_expr e with
  | Nat.succ n => some n
  | _ => none
def f5 (e : Expr) : Option Expr := let_expr Nat.succ n := e | none; some n
theorem t1 : True := by
  open Nat in
  set_option pp.all true in
    trivial
theorem t2 (p : Prop) [Decidable p] : p ∨ ¬ p := by open scoped Classical in exact Decidable.em p
theorem t3 : True := by set_option pp.all true in trivial; done
def q (x : TSyntax `term) (i : Ident) (n : TSyntax `num) (xs : Array (TSyntax `term)) (is : Array Ident) (b : TSyntax ``Parser.Term.byTactic) (o : Option (TSyntax `term)) (d : TSyntax ``Parser.Command.docComment)
   (alts : TSyntax ``Parser.Term.matchAlts) (seq : TSyntax ``Parser.Tactic.tacticSeq) (tac : TSyntax `tactic) (ds : TSyntax ``Parser.Term.doSeq) (ld : TSyntax ``Parser.Term.letDecl) (bb : TSyntax ``Parser.Term.bracketedBinder) (c : TSyntax `command)
   (fs : Array (TSyntax ``Parser.Term.structInstField)) (de : TSyntax `doElem) : TermElabM Unit := do
  let _ ← `(fun $i:ident => $x)
  let _ ← `(fun ($i : $x) {$is*} => $(x))
  let _ ← `($x + $n:num)
  let _ ← `([$xs,*])
  let _ ← `(⟨$xs,*, 1⟩)
  let _ ← `(foo $xs* 1 $b:byTactic)
  let _ ← `(match $x:term with $alts:matchAlts)
  let _ ← `(match $x:term, $x with | $x, $i => 1 | $[$xs,*]|* => 3)
  let _ ← `(by $seq)
  let _ ← `(by $tac:tactic; $tac)
  let _ ← `(tactic| $tac; $tac)
  let _ ← `(tactic| ($tac; done))
  let _ ← `(tactic| exact $x)
  let _ ← `(tactic| intro $i:ident $is*)
  let _ ← `(tacticSeq| $[$(#[tac])]*)
  let _ ← `(do $ds)
  let _ ← `(do $de:doElem; return $x)
  let _ ← `(doElem| let $i:ident ← $x:term)
  let _ ← `(doElem| $i:ident := $x)
  let _ ← `(doElem| if $x then $ds else $ds)
  let _ ← `(let $ld:letDecl; $x)
  let _ ← `(let $i := $x; $x)
  let _ ← `(have $i : $x := $x; $x)
  let _ ← `(∀ $bb:bracketedBinder, $x)
  let _ ← `($bb:bracketedBinder → $x)
  let _ ← `({ $fs:structInstField,* })
  let _ ← `({ $fs,* })
  let _ ← `({ $x with $i:ident := $x })
  let _ ← `($i:ident)
  let _ ← `($(mkIdent `a):ident $x)
  let _ ← `(@$i $x)
  let _ ← `($i.{$(⟨n⟩):level, u})
  let _ ← `(($x : $x))
  let _ ← `(($x, $xs,*))
  let _ ← `(bracketedBinder| ($i : $x))
  let _ ← `(bracketedBinder| [$x])
  let _ ← `(attr| simp $n)
  let _ ← `(Parser.Term.letDecl| $i:ident := $x)
  let _ ← `(Parser.Term.structInstField| $i:ident := $x)
  let _ ← `(Parser.Command.declSig| ($i : $x) : $x)
  let _ ← `(level| max $(⟨n⟩) u)
  let _ ← `(s!"a{$x}")
  let _ ← `($x |>.foo $xs*)
  let _ ← `(if $i:ident : $x then $x else $x)
  let _ ← `([$[($xs, $xs)],*])
  let _ ← `(a $(xs.back!):term)
  let _ ← `(name| `a)
  let _ ← `(num| 1)
def qc (i : Ident) (x : TSyntax `term) (d : Option (TSyntax ``Parser.Command.docComment)) (a : TSyntaxArray ``Parser.Term.attrInstance) (cs : Array (TSyntax `command)) (bs : TSyntaxArray ``Parser.Term.bracketedBinder) (dv : TSyntax ``Parser.Command.declVal) : CommandElabM Unit := do
  let _ ← `($[$d:docComment]? @[$a,*] def $i $bs* : $x := $x)
  let _ ← `($[$d:docComment]? theorem $i:ident : $x := by simp)
  let _ ← `(def $i := $x
    def $i := $x)
  let _ ← `(command| namespace $i)
  let _ ← `(mutual $cs* end)
  let _ ← `(instance : $x := $x)
  let _ ← `(instance $[(priority := $(some (Syntax.mkNumLit "1")))]? $i:ident $bs:bracketedBinder* : $x := $x)
  let _ ← `(def $i $dv:declVal)
  let _ ← `(open $i in $(cs[0]!):command)
  let _ ← `(set_option autoImplicit true in def $i := $x)
  let _ ← `(variable $bs*)
  let _ ← `(structure $i where $i:ident : $x)
  let _ ← `(attribute [$a:attrInstance,*] $i)
  let _ ← `(syntax "a" term : term)
def m : Lean.MetaM Nat := return 1
def arr (x : Array Nat) := { (1, 2) with fst := 3 }
def upd (s : Nat × Nat) (i : Nat) : Nat × Nat := { s with
  fst := i
  snd := 2 }
def ty := inferInstanceAs <| Inhabited Nat
def dd : Nat → Nat
  | .(0) => 1
  | n@(k+1) => n + k
noncomputable def lf : Nat := let_fun x := 1; x
def ll := let_λ x := 1; x
def hh := haveI := 1; letI x := 2; x
def tt := type_of% 1
def nn := no_implicit_lambda% fun x : Nat => x
example : Nat := by exact show Nat from 1
def dfw : Nat := go 1 where
  go (n : Nat) : Nat := n
  /-- d -/
  @[inline] go2 (n : Nat) := n
  finally all_goals simp
def g3 (n : Nat) : Nat := if h : n = 0 then 0 else g3 (n - 1)
termination_by n
decreasing_by
  omega
def pf (n : Nat) : Option Nat := pf (n + 1)
partial_fixpoint
def pf2 (n : Nat) : Option Nat := pf2 (n + 1)
partial_fixpoint monotonicity fun _ _ _ => sorry
def usesInv (invariant : Nat) := invariant
register_tactic_tag foo "Foo"
with_weak_namespace Bar def baz := 1
unlock_limits
