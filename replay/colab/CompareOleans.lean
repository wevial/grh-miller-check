import Lean
open Lean

/-!
Are two compiled copies of the same modules the same, constant by constant?

Mine.  Used to compare Mathlib as its own cache serves it with Mathlib compiled here from source.
For each module named in LIST (a path below the roots, without a suffix, as `Mathlib/Data/Nat/Basic`)
it reads the module's compiled parts from both roots (`.olean`, and `.olean.server` and
`.olean.private` where the module has them; the last part holds everything the others hold) and
compares the imports and every constant: its kind, name, universe parameters, type, value, and the
other fields the kernel reads.  Types and values are compared up to the names of bound variables,
which the kernel ignores.  A second count says how many constants differ in such names or in binder
annotations and in nothing else.  Extension entries (attributes, simp sets, docstrings) are not
compared; they are not part of what a kernel checks.  For a module that differs it lists the
constants that only one copy has, and the ones that both have and that are not the same, with the
first field that differs.

    lean --run CompareOleans.lean REF_ROOT NEW_ROOT LIST
-/

def qk : QuotKind → Nat
  | .type => 0 | .ctor => 1 | .lift => 2 | .ind => 3

def sameConst : ConstantInfo → ConstantInfo → Bool
  | .axiomInfo a, .axiomInfo b => a == b
  | .defnInfo a, .defnInfo b => a == b
  | .thmInfo a, .thmInfo b => a == b
  | .opaqueInfo a, .opaqueInfo b => a == b
  | .ctorInfo a, .ctorInfo b => a == b
  | .recInfo a, .recInfo b => a == b
  | .quotInfo a, .quotInfo b => a.toConstantVal == b.toConstantVal && qk a.kind == qk b.kind
  | .inductInfo a, .inductInfo b =>
    a.toConstantVal == b.toConstantVal && a.numParams == b.numParams && a.numIndices == b.numIndices
      && a.all == b.all && a.ctors == b.ctors && a.numNested == b.numNested && a.isRec == b.isRec
      && a.isUnsafe == b.isUnsafe && a.isReflexive == b.isReflexive
  | _, _ => false

def exprsOf : ConstantInfo → Array Expr
  | .defnInfo v => #[v.type, v.value]
  | .thmInfo v => #[v.type, v.value]
  | .opaqueInfo v => #[v.type, v.value]
  | .recInfo v => #[v.type] ++ v.rules.toArray.map (·.rhs)
  | ci => #[ci.type]

def strictSame (a b : ConstantInfo) : Bool :=
  let x := exprsOf a
  let y := exprsOf b
  x.size == y.size && (x.zip y).all fun (p, q) => p.equal q

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom" | .defnInfo _ => "def" | .thmInfo _ => "theorem" | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot" | .inductInfo _ => "inductive" | .ctorInfo _ => "constructor" | .recInfo _ => "recursor"

def howDiffer (x y : ConstantInfo) : String :=
  if kindOf x != kindOf y then s!"{kindOf x} against {kindOf y}"
  else if x.levelParams != y.levelParams then "universe parameters"
  else if x.type != y.type then "type"
  else if exprsOf x != exprsOf y then "value"
  else "another field"

def listed (xs : Array String) : String :=
  if xs.size ≤ 40 then ", ".intercalate xs.toList
  else ", ".intercalate (xs.extract 0 40).toList ++ s!", and {xs.size - 40} more"

def partsOf (base : String) : IO (Array System.FilePath) := do
  let mut out := #[]
  for suffix in [".olean", ".olean.server", ".olean.private"] do
    let f : System.FilePath := base ++ suffix
    if ← f.pathExists then out := out.push f
  return out

def main (args : List String) : IO UInt32 := do
  let [refRoot, newRoot, listFile] := args
    | throw <| IO.userError "usage: lean --run CompareOleans.lean REF_ROOT NEW_ROOT LIST"
  let mut modules := 0
  let mut constants := 0
  let mut namesOnly := 0
  let mut bad : Array String := #[]
  for rel in ← IO.FS.lines listFile do
    if rel == "" then continue
    let pa ← partsOf s!"{refRoot}/{rel}"
    let pb ← partsOf s!"{newRoot}/{rel}"
    if pa.size == 0 || pa.size != pb.size then
      IO.println s!"DIFFERENT {rel}: {pa.size} compiled parts against {pb.size}"
      bad := bad.push rel
      continue
    let da ← readModuleDataParts pa
    let db ← readModuleDataParts pb
    let some (a, _) := da.back? | throw <| IO.userError s!"nothing read for {rel}"
    let some (b, _) := db.back? | throw <| IO.userError s!"nothing read for {rel}"
    modules := modules + 1
    if a.imports.map (·.module) != b.imports.map (·.module) then
      IO.println s!"DIFFERENT {rel}: imports"
      bad := bad.push rel
      continue
    let mut ma : Std.HashMap Name ConstantInfo := {}
    let mut mb : Std.HashMap Name ConstantInfo := {}
    for ci in a.constants do ma := ma.insert ci.name ci
    for ci in b.constants do mb := mb.insert ci.name ci
    let onlyA := (a.constants.filter fun ci => !mb.contains ci.name).map fun ci => s!"{ci.name} ({kindOf ci})"
    let onlyB := (b.constants.filter fun ci => !ma.contains ci.name).map fun ci => s!"{ci.name} ({kindOf ci})"
    let mut differ : Array String := #[]
    for x in a.constants do
      if let some y := mb[x.name]? then
        constants := constants + 1
        if !sameConst x y then differ := differ.push s!"{x.name} ({howDiffer x y})"
        else if !strictSame x y then namesOnly := namesOnly + 1
    if !(onlyA.isEmpty && onlyB.isEmpty && differ.isEmpty) then
      IO.println s!"DIFFERENT {rel}: {a.constants.size} constants against {b.constants.size}"
      if !onlyA.isEmpty then IO.println s!"  only in the first: {listed onlyA}"
      if !onlyB.isEmpty then IO.println s!"  only in the second: {listed onlyB}"
      if !differ.isEmpty then IO.println s!"  in both and not the same: {listed differ}"
      bad := bad.push rel
  IO.println s!"modules compared: {modules}; constants in both copies, compared: {constants}"
  IO.println s!"constants equal up to bound-variable names and binder annotations, but not letter for letter: {namesOnly}"
  IO.println s!"modules that differ: {bad.size}"
  return if bad.isEmpty then 0 else 1
