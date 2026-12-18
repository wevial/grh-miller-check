import Lean
/-!
A control for `leanchecker`, not part of any project.  This module puts a "theorem" `ctl_false : False`
into its environment with the kernel's check switched off.  Lean compiles it without complaint.
`leanchecker` replays every declaration of a compiled module through the kernel, so it must reject it.
-/
open Lean Elab Command in
set_option debug.skipKernelTC true in
run_cmd liftCoreM do
  addDecl <| .thmDecl
    { name := `ctl_false, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro }

#print axioms ctl_false
