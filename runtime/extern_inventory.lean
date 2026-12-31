import Lean.Compiler.IR.CompilerM

/-! Emit per-module call edges, separately from the mapping to foreign symbol names.
    Input: full paths to trusted Lean 4.35.0 .ir files on stdin, one per line.
    No environment import, dynamic linking, or evaluation of the input declarations. -/
open Lean Lean.IR

abbrev Edges := Std.HashMap Name (Nat × Nat)

partial def calls (body : FnBody) (edges : Edges) : Edges := Id.run do
  match body with
  | .vdecl _ _ e b =>
    let edges := match e with
      | .fap n _ => let (f,p) := edges.getD n (0,0); edges.insert n (f+1,p)
      | .pap n _ => let (f,p) := edges.getD n (0,0); edges.insert n (f,p+1)
      | _ => edges
    return calls b edges
  | .jdecl _ _ v b => return calls b (calls v edges)
  | .case _ _ _ alts =>
    return alts.foldl (fun es a => match a with
      | .ctor _ b | .default b => calls b es) edges
  | .ret .. | .jmp .. | .unreachable => return edges
  | b => return calls b.body edges

def field (s : String) := (s.replace "\\" "\\\\").replace "\t" "\\t" |>.replace "\n" "\\n"
def nm (n : Name) := field n.toString

unsafe def emitPart (out : IO.FS.Stream) (data : ModuleData) : IO Unit := do
  for (ext, entries) in data.entries do
    if ext != declMapExt.name then continue
    let decls : Array Decl := unsafeCast entries
    for d in decls do
      match d with
      | .extern n _ _ attr =>
        for e in attr.entries do
          let (kind, backend, symbol) := match e with
            | .standard b s => ("standard",b,s)
            | .inline b s => ("inline",b,s)
            | .adhoc b => ("adhoc",b,"")
            | .opaque => ("opaque",`all,"")
          out.putStrLn s!"E\t{nm n}\t{kind}\t{nm backend}\t{field symbol}"
      | .fdecl n _ _ body _ =>
        let edges := calls body {}
        out.putStrLn s!"D\t{nm n}"
        for (target, f, p) in edges.toList do
          out.putStrLn s!"C\t{nm target}\t{f}\t{p}"

unsafe def scanFile (out : IO.FS.Stream) (path : System.FilePath) : IO Unit := do
  let sig : System.FilePath := path.toString ++ ".sig"
  let parts ← readModuleDataParts (if ← sig.pathExists then #[sig,path] else #[path])
  -- The preceding part supplies shared storage. Only the final part has the implementation.
  let some (data, _) := parts.back? | throw <| IO.userError "empty IR image"
  emitPart out data
  -- The batch process retains compacted mappings until exit: no region-backed name can escape its map.

unsafe def main : IO Unit := do
  let input ← IO.getStdin
  let out ← IO.getStdout
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let path := line.trimAsciiEnd.toString
    out.putStrLn s!"M\t{path}"
    scanFile out path
