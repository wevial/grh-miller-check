import Lean
/-!
The twin of `CtlBad.lean`: the same way in, the kernel's check switched off in the same way, and the
statement `True` in place of `False`.  The proof term now fits the statement, so `leanchecker` must
accept this module.  The two files differ in the name and the stated type and in nothing else.
-/
open Lean Elab Command in
set_option debug.skipKernelTC true in
run_cmd liftCoreM do
  addDecl <| .thmDecl
    { name := `ctl_true, levelParams := [], type := mkConst ``True, value := mkConst ``True.intro }

#print axioms ctl_true
