import Lean
open Lean

private def varName (kind : Name) (i : Nat) := Name.num (Name.str `_loeb kind.getString!) i

@[noinline] def convertFixture (i : Nat) : Expr := Id.run do
  let n := Name.num (Name.str `Fixture "a.b") i
  let a := Level.param n
  let b := Level.mvar ⟨varName `uvar (i%11)⟩
  let u := Level.imax (.max (.succ a) b) (.succ .zero)
  let ty := Expr.sort u
  let c := Expr.const n [u, b, a, u]
  let x := Expr.bvar (i%5)
  let f := Expr.fvar ⟨varName `fvar i⟩
  let m := Expr.mvar ⟨varName `mvar (i+1)⟩
  let big := Expr.lit (.natVal (2^128+i))
  let str := Expr.lit (.strVal "x.🙂\x00λ")
  let z := Expr.app (Expr.app c big) str
  let shared := Expr.app z z
  let dom := Expr.proj n (i%4) shared
  let info := #[BinderInfo.default,.implicit,.strictImplicit,.instImplicit][i%4]!
  let pi := Expr.forallE n ty (Expr.app f x) info
  let lam := Expr.lam n pi (Expr.app m dom) info
  return Expr.letE n pi lam (Expr.app shared lam) (i%2==0)
