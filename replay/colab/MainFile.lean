import Export
open Lean

/-!
A second entry point for lean4export, mine and not part of it.  The stock entry point takes the names
to export on the command line and reads each with `Syntax.decodeNameLit`, which cannot spell a private
name or any name with a numeric component.  This one reads the names from a file, one per line, each
component as `s:<text>` or `n:<number>`, components separated by tabs.  Everything after that is the
stock code: the same `initState`, `dumpMetadata` and `dumpConstant`, in the same order.

    lean4export-file NAMES MODULE...
-/

def decodeName (line : String) : Name :=
  (line.splitOn "\t").foldl (init := Name.anonymous) fun n c =>
    let rest : String := (c.drop 2).copy
    if c.startsWith "n:" then Name.mkNum n rest.toNat! else Name.mkStr n rest

def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  match args with
  | namesFile :: mods =>
    let imports := mods.toArray.map fun mod => { module := Syntax.decodeNameLit ("`" ++ mod) |>.get! }
    let env ← importModules imports {}
    let constants := ((← IO.FS.lines namesFile).filter (· != "")).map decodeName
    for c in constants do
      unless env.contains c do throw <| IO.userError s!"not in the environment: {c}"
    M.run env do
      let _ ← initState env []
      dumpMetadata
      for c in constants do
        modify (fun st => { st with noMDataExprs := {} })
        dumpConstant c
  | _ => throw <| IO.userError "usage: lean4export-file NAMES MODULE..."
