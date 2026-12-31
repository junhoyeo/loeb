/- Append to Bundle.lean. Ask Lean for the exact polymorphic type of every
   supported primitive. Each definition has the original constant as body,
   so the importer has to compare the Lean type with Löb's generated one. -/
namespace LoebAudit
open Lean Elab Command

private def names : List Name := [
  ``Eq, ``Eq.refl, ``Eq.rec,
  ``And, ``And.intro, ``And.left, ``And.right, ``And.rec, ``Exists, ``Exists.intro, ``Exists.rec,
  ``True, ``True.intro, ``True.rec, ``False, ``False.rec, ``Or, ``Or.inl, ``Or.inr, ``Or.rec, ``Iff, ``Iff.intro, ``Iff.mp, ``Iff.mpr, ``Iff.rec,
  ``List, ``List.nil, ``List.cons, ``List.rec, ``Nat, ``Nat.zero, ``Nat.succ, ``Nat.rec, ``Bool, ``Bool.true, ``Bool.false, ``Bool.rec
]

run_cmd do
  IO.println "loeb 2"
  for n in names do
    let info ← getConstInfo n
    let alias := `LoebAudit ++ n
    liftCoreM <| addDecl <| .defnDecl {
      name := alias
      levelParams := info.levelParams
      type := info.type
      value := mkConst n (info.levelParams.map Level.param)
      hints := .abbrev
      safety := .safe
    }
    match Loeb.Bundle.exportDecl (← getEnv) alias with
    | .error msg => throwError "{n}: {msg}"
    | .ok lines =>
      for line in lines[1:] do IO.println line
end LoebAudit
