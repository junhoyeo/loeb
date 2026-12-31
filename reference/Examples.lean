/- Appended to Export.lean (see identity.proof for the exact stdout). -/
theorem LoebExport.polyId {α : Sort u} (P : α → Prop) (x : α) (h : P x) : P x := h

/- `param N` is the rank of a name, not its position. The order of these four is
   a.b, b, x.9, x.10; `Name.cmp` would put `b` first. Prints nothing unless it fails. -/
open Lean Elab Command in
run_cmd do
  let levelParams := [`b, .num `x 10, `a.b, .num `x 9]
  let sorts := levelParams.map fun p => Expr.sort (.param p)
  let type := sorts.foldr (fun s e => .forallE `x s e .default) (.sort (.succ .zero))
  let value := sorts.foldr (fun s e => .lam `x s e .default) (.sort .zero)
  liftCoreM <| addDecl <| .defnDecl {
    name := `LoebExport.ranks, levelParams, type, value, hints := .abbrev, safety := .safe }
  let params := ["param 1", "sort", "param 3", "sort", "param 0", "sort", "param 2", "sort"]
  match Loeb.Export.exportDecl (← getEnv) `LoebExport.ranks with
  | .error msg => throwError msg
  | .ok lines =>
    unless lines.toList == ["loeb 1", "name LoebExport.ranks"] ++ params ++ ["zero", "succ", "sort", "pi", "pi", "pi", "pi"]
        ++ params ++ ["zero", "sort", "lam", "lam", "lam", "lam", "end"] do
      throwError "{lines}"

#loeb_export LoebExport.polyId
