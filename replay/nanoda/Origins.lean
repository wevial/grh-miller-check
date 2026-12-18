import DetPrimality
import Check

/-!
Which of the project's modules do the checked theorems draw on?

Mine, not the project's.  For each list of names this walks the dependency closure that lean4export
writes out (its `Export.lean`, `dumpConstant`): the constants named in a constant's type and value; for
an inductive type its whole block, its constructors and its recursors; `Nat` for a numeral, `Char.ofNat`
and `String.ofList` for a string literal; `Eq` and the four `Quot` constants for a quotient primitive;
unsafe constants left out.  Then it asks Lean which module declares each constant of the closure.

Run in the sandbox, in the directory that holds `Check.olean` and the name lists:

    LEAN_PATH=<the project's search path>:. lean Origins.lean
-/

open Lean

namespace Origins

def exprNeeds (e : Expr) : Array Name := Id.run do
  let mut out := e.getUsedConstants
  if (e.find? fun x => x.isRawNatLit).isSome then out := out.push ``Nat
  if (e.find? fun x => x.isStringLit).isSome then out := (out.push ``Char.ofNat).push ``String.ofList
  return out

def needs (recMap : NameMap NameSet) (ci : ConstantInfo) : Array Name := Id.run do
  let mut out := exprNeeds ci.type
  match ci with
  | .defnInfo v => out := out ++ exprNeeds v.value
  | .thmInfo v => out := out ++ exprNeeds v.value
  | .opaqueInfo v => out := out ++ exprNeeds v.value
  | .quotInfo _ => out := out ++ #[``Eq, ``Quot, ``Quot.mk, ``Quot.lift, ``Quot.ind]
  | .inductInfo v =>
    out := out ++ v.all.toArray ++ v.ctors.toArray
    for i in v.all do
      if let some rs := recMap.get? i then
        for r in rs do out := out.push r
  | .ctorInfo v => out := out.push v.induct
  | .recInfo v =>
    out := out ++ v.all.toArray
    for r in v.rules do out := out ++ exprNeeds r.rhs
  | .axiomInfo _ => pure ()
  return out

def depClosure (env : Environment) (recMap : NameMap NameSet) (roots : Array Name) :
    NameSet × Array Name := Id.run do
  let mut seen : NameSet := {}
  let mut missing : Array Name := #[]
  let mut stack : Array Name := roots
  while !stack.isEmpty do
    let c := stack.back!
    stack := stack.pop
    if seen.contains c then continue
    match env.find? c with
    | none => missing := missing.push c
    | some ci =>
      if ci.isUnsafe then continue
      seen := seen.insert c
      for d in needs recMap ci do
        if !seen.contains d then stack := stack.push d
  return (seen, missing)

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "def"
  | .thmInfo _ => "thm"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot"
  | .inductInfo _ => "inductive type"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

#eval show Lean.Elab.Command.CommandElabM Unit from do
  let env ← getEnv
  let mods := env.header.moduleNames
  let modOf (n : Name) : Name :=
    match env.getModuleIdxFor? n with
    | some i => mods[i.toNat]!
    | none => `Origins
  -- one pass over every constant Lean has loaded: the recursors of each inductive type, and how many
  -- constants each module declares
  let mut recMap : NameMap NameSet := {}
  let mut total : Std.HashMap Name Nat := {}
  let mut unsafeIn : Std.HashMap Name Nat := {}
  for (n, ci) in env.constants do
    if ci.isUnsafe then unsafeIn := unsafeIn.insert (modOf n) (unsafeIn.getD (modOf n) 0 + 1)
    if let .recInfo rv := ci then
      for i in rv.all do
        recMap := recMap.alter i fun
          | none => some (NameSet.empty.insert rv.name)
          | some s => some (s.insert rv.name)
    let m := modOf n
    total := total.insert m (total.getD m 0 + 1)
  let isProject (m : Name) : Bool := m.getRoot == `DetPrimality || m == `Statements || m == `Check
  let project := (mods.filter isProject).qsort (fun a b => a.toString < b.toString)
  IO.println s!"modules loaded: {mods.size}; the project's, with Check: {project.size}"
  IO.println s!"of those, modules that declare no constant: {project.filter fun m => total.getD m 0 == 0}"
  let own := project.filter (· != `Check)
  IO.println s!"constants the project's modules declare: {own.foldl (fun s m => s + total.getD m 0) 0}; of them unsafe, which lean4export leaves out: {own.foldl (fun s m => s + unsafeIn.getD m 0) 0}, in {(own.filter fun m => unsafeIn.getD m 0 > 0).size} modules"
  for file in ["names.txt", "names_audit.txt"] do
    let roots := ((← IO.FS.lines file).filter (· != "")).map String.toName
    let (seen, missing) := depClosure env recMap roots
    let mut kinds : Std.HashMap String Nat := {}
    let mut reached : Std.HashMap Name Nat := {}
    let mut axioms : Array Name := #[]
    for c in seen do
      let some ci := env.find? c | continue
      kinds := kinds.insert (kindOf ci) (kinds.getD (kindOf ci) 0 + 1)
      if ci matches .axiomInfo _ then axioms := axioms.push c
      let m := modOf c
      reached := reached.insert m (reached.getD m 0 + 1)
    IO.println s!"==== {file}: {roots.size} names"
    IO.println s!"constants in the closure: {seen.size}; names not found: {missing}"
    IO.println s!"by kind: {kinds.toArray.qsort (fun a b => a.1 < b.1)}"
    IO.println s!"axioms: {axioms.qsort (fun a b => a.toString < b.toString)}"
    let declaring := project.filter fun m => total.getD m 0 > 0
    let used := project.filter fun m => reached.getD m 0 > 0
    let unused := declaring.filter fun m => reached.getD m 0 == 0
    let own := project.foldl (fun s m => s + reached.getD m 0) 0
    IO.println s!"project modules that declare a constant: {declaring.size}; in the closure: {used.size}; not in it: {unused.size}"
    IO.println s!"constants of the project in the closure: {own}; of everything else: {seen.size - own}, from {reached.size - used.size} modules"
    let mut libs : Std.HashMap Name Nat := {}
    for (m, k) in reached.toArray do
      let r := if isProject m then `project else m.getRoot
      libs := libs.insert r (libs.getD r 0 + k)
    IO.println s!"constants in the closure by library: {libs.toArray.qsort (fun a b => a.2 > b.2)}"
    -- a different question: which project modules must be compiled before the modules that declare
    -- these names can be, whether or not anything in them is used
    let mut imported : NameSet := {}
    let mut todo : Array Name := roots.map modOf
    while !todo.isEmpty do
      let m := todo.back!
      todo := todo.pop
      if imported.contains m || !isProject m then continue
      imported := imported.insert m
      if let some i := env.getModuleIdx? m then
        for imp in (env.header.moduleData[i.toNat]!).imports do
          todo := todo.push imp.module
    let notImported := project.filter fun m => !imported.contains m
    IO.println s!"project modules that the modules declaring these names import, themselves included: {imported.size} of {project.size}"
    IO.println s!"project modules they do not import: {notImported}"
    IO.println "project modules not in the closure (constants they declare):"
    for m in unused do
      IO.println s!"    {m} ({total.getD m 0})"
    IO.println "project modules in the closure (constants in the closure / constants they declare):"
    for m in used do
      IO.println s!"    {m} ({reached.getD m 0}/{total.getD m 0})"

end Origins
