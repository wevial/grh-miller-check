import Lean
/-!
Mine.  Compiled as a library of its own with the same `leanOptions` as the library under test, it
prints the options a file of that library is elaborated with.
-/
open Lean Elab Command in
#eval show CommandElabM Unit from do
  IO.println s!"GARDEN-PROBE maxSynthPendingDepth={← getNatOption `maxSynthPendingDepth 1} (Lean's default 1) maxHeartbeats={← getNatOption `maxHeartbeats 200000} (default 200000) autoImplicit={← getBoolOption `autoImplicit true}; set explicitly: {← getOptions}"
