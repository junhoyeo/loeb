import Lean

/-!
The `unsafe` and `partial` declarations of compiled modules, one JSON array per line:
module, name, kind, safety, `rec` when a definition mentions itself or its block, `mutual` when
its block has more than one member, `uses` when it mentions another unsafe or partial declaration.

    lean --run bench/replay/all_unsafe.lean FILES

Each line of FILES is a module name and the paths of its parts, separated by spaces;
`python3 bench/replay/all_run.py PLAN --files` prints it. Nothing is imported, so all of Mathlib takes
less than a minute.
-/

open Lean
def kindOf : ConstantInfo → String
  | .defnInfo _ => "def" | .thmInfo _ => "thm" | .axiomInfo _ => "axiom" | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot" | .inductInfo _ => "induct" | .ctorInfo _ => "ctor" | .recInfo _ => "rec"
def bad (c : ConstantInfo) : Bool := c.isUnsafe || c.isPartial
def main (args : List String) : IO Unit := do
  let files ← IO.FS.lines args.head!
  let mut all : Array (String × Array ConstantInfo) := #[]
  let mut safety : Std.HashMap Name Bool := {}
  for f in files do
    let parts := (f.splitOn " ").toArray
    let datas ← readModuleDataParts (parts[1:].toArray.map System.FilePath.mk)
    let some last := datas[datas.size-1]? | throw <| IO.userError f
    let cs := last.1.constants.filter bad
    for c in cs do safety := safety.insert c.name c.isPartial
    all := all.push (parts[0]!, cs)
  for (m, cs) in all do
    for c in cs do
      let group := match c with | .defnInfo v => v.all | .opaqueInfo v => v.all | _ => [c.name]
      let used := c.getUsedConstantsAsSet
      let own := group.any used.contains
      let isDef := c matches .defnInfo _
      let mutualDef := isDef && group.length > 1
      let other := used.toList.any fun n => !group.contains n && safety.contains n
      IO.println (Json.compress <| toJson [m, toString c.name, kindOf c, if c.isPartial then "partial" else "unsafe",
        if isDef && own then "rec" else "", if mutualDef then "mutual" else "", if other then "uses" else ""])
