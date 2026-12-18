import Lean
open Lean

/-!
Print one constant as two compiled copies of a module hold it, when `CompareOleans.lean` says they differ.

    lean --run ShowConst.lean REF_ROOT NEW_ROOT MODULE_PATH NAME...

Types are printed as Lean's raw terms (no pretty-printer: there is no environment to print against).
Values are not printed, only whether they are the same up to the names of bound variables.
-/

def partsOf (base : String) : IO (Array System.FilePath) := do
  let mut out := #[]
  for suffix in [".olean", ".olean.server", ".olean.private"] do
    let f : System.FilePath := base ++ suffix
    if ← f.pathExists then out := out.push f
  return out

def find (root rel : String) (n : Name) : IO (Option ConstantInfo) := do
  let d ← readModuleDataParts (← partsOf s!"{root}/{rel}")
  let some (m, _) := d.back? | return none
  return m.constants.find? (·.name == n)

def main (args : List String) : IO UInt32 := do
  let refRoot :: newRoot :: rel :: names := args
    | throw <| IO.userError "usage: lean --run ShowConst.lean REF_ROOT NEW_ROOT MODULE_PATH NAME..."
  for s in names do
    let n := s.toName
    match ← find refRoot rel n, ← find newRoot rel n with
    | some x, some y =>
      IO.println s!"== {n}"
      IO.println s!"universe parameters: {x.levelParams} and {y.levelParams}"
      IO.println s!"type, first copy:  {x.type}"
      IO.println s!"type, second copy: {y.type}"
      IO.println s!"types the same up to bound-variable names: {x.type == y.type}"
      IO.println s!"values the same up to bound-variable names: {x.value? (allowOpaque := true) == y.value? (allowOpaque := true)}"
    | _, _ => IO.println s!"== {n}: not in both copies"
  return 0
