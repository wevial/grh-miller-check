import DetPrimality
import Check

/-!
Every constant the project declares, as a list for the exporter.

Mine, not the project's.  The second kernel on 16 December was given 130 named theorems and what they
depend on, which left 4,177 of the project's constants seen by Lean's kernel only.  This writes the
lists for two wider exports:

* `names_project_ok.tsv`: every constant declared by a module of the project that is not marked
  unsafe or partial and depends on no axiom other than `propext`, `Classical.choice` and `Quot.sound`;
* `names_env_ok.tsv`: the same for every module that is loaded, so all of Mathlib that the project
  imports, Lean's core library and the other dependencies.  Lean's own library declares three more
  axioms (`Lean.ofReduceBool`, `Lean.ofReduceNat`, `Lean.trustCompiler`) and a few of its constants
  use them; those are counted in the output and left out of this list;
* `names_project_sorry.tsv`: the project's constants that do depend on `sorryAx`, which a checker
  that permits only the three standard axioms must refuse.

"Depends on" is lean4export's rule (`Export.lean`, `dumpConstant`), as in `nanoda/Origins.lean`.
A name is written one component per tab-separated field, `s:<text>` or `n:<number>`, because the
exporter's own command line cannot spell private names; `MainFile.lean` reads this form.

    LEAN_PATH=<the project's search path>:<directory of Check.olean> lean AllNames.lean
-/

open Lean

namespace AllNames

def projectRoots : List Name := [`DetPrimality, `Statements]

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

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "def"
  | .thmInfo _ => "thm"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot"
  | .inductInfo _ => "inductive type"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

def encode (n : Name) : String :=
  "\t".intercalate <| n.components.map fun
    | .str _ s => "s:" ++ s
    | .num _ k => "n:" ++ toString k
    | .anonymous => "s:"

/-- A component with a tab or a line break in it could not be written in this form. -/
def writable (n : Name) : Bool :=
  n.components.all fun
    | .str _ s => !(s.contains '\t' || s.contains '\n' || s.contains '\r')
    | _ => true

def save (file : String) (names : Array Name) : IO Unit :=
  IO.FS.writeFile file <| "\n".intercalate (names.map encode).toList ++ "\n"

#eval show Lean.Elab.Command.CommandElabM Unit from do
  let env ← getEnv
  let mods := env.header.moduleNames
  let modOf (n : Name) : Name :=
    match env.getModuleIdxFor? n with
    | some i => mods[i.toNat]!
    | none => `AllNames
  let isProject (m : Name) : Bool := projectRoots.contains m.getRoot
  -- pass 1: every constant, and the recursors of each inductive type
  let mut recMap : NameMap NameSet := {}
  let mut all : Array (Name × ConstantInfo) := #[]
  for (n, ci) in env.constants do
    if modOf n == `AllNames then continue
    all := all.push (n, ci)
    if let .recInfo rv := ci then
      for i in rv.all do
        recMap := recMap.alter i fun
          | none => some (NameSet.empty.insert rv.name)
          | some s => some (s.insert rv.name)
  all := all.qsort fun a b => Name.lt a.1 b.1
  IO.println s!"modules loaded: {mods.size}; constants in them: {all.size}"
  -- pass 2: who depends on whom, turned round
  let mut rev : Std.HashMap Name (Array Name) := {}
  let mut edges := 0
  for (n, ci) in all do
    if ci.isUnsafe || ci.isPartial then continue
    for d in needs recMap ci do
      edges := edges + 1
      rev := rev.alter d fun
        | none => some #[n]
        | some a => some (a.push n)
  IO.println s!"dependency edges (with repeats): {edges}"
  -- everything that reaches an axiom other than the three standard ones
  let standard : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  let mut tainted : NameSet := {}
  let mut sorryTainted : NameSet := {}
  for (ax, ci) in all do
    unless ci matches .axiomInfo _ do continue
    if standard.contains ax then continue
    let mut mine : NameSet := {}
    let mut stack : Array Name := #[ax]
    while !stack.isEmpty do
      let c := stack.back!
      stack := stack.pop
      if mine.contains c then continue
      mine := mine.insert c
      for d in rev.getD c #[] do
        if !mine.contains d then stack := stack.push d
    let mut inProject : Array Name := #[]
    for c in mine do
      tainted := tainted.insert c
      if isProject (modOf c) then inProject := inProject.push c
    if ax == ``sorryAx then sorryTainted := mine
    IO.println s!"axiom {ax} (declared in {modOf ax}): {mine.size} constants depend on it or are it, of them the project's: {inProject.size} {inProject.qsort Name.lt}"
  let mut envOk : Array Name := #[]
  let mut projOk : Array Name := #[]
  let mut projSorry : Array Name := #[]
  let mut projOther : Array Name := #[]
  let mut unwritable : Array Name := #[]
  let mut unsafeAll := 0
  let mut unsafeProj := 0
  let mut partialAll := 0
  let mut partialProj := 0
  let mut projAll := 0
  for (n, ci) in all do
    let p := isProject (modOf n)
    if p then projAll := projAll + 1
    if ci.isUnsafe then
      unsafeAll := unsafeAll + 1
      if p then unsafeProj := unsafeProj + 1
      continue
    if ci.isPartial then
      partialAll := partialAll + 1
      if p then partialProj := partialProj + 1
      continue
    if tainted.contains n then
      if p then
        if sorryTainted.contains n then projSorry := projSorry.push n else projOther := projOther.push n
      continue
    if !writable n then
      unwritable := unwritable.push n
      continue
    envOk := envOk.push n
    if p then projOk := projOk.push n
  save "names_env_ok.tsv" envOk
  save "names_project_ok.tsv" projOk
  save "names_project_sorry.tsv" projSorry
  IO.println s!"marked unsafe, left out as lean4export leaves them out: {unsafeAll}, of them the project's: {unsafeProj}"
  IO.println s!"marked partial, left out because no theorem may use them and nanoda refuses to read them: {partialAll}, of them the project's: {partialProj}"
  IO.println s!"names that cannot be written in the list form: {unwritable}"
  IO.println s!"constants left out because they depend on an axiom outside the three: {tainted.size}"
  IO.println s!"the project's constants that depend on sorryAx ({projSorry.size}): {projSorry}"
  IO.println s!"the project's constants that depend on another axiom outside the three ({projOther.size}): {projOther}"
  IO.println s!"constants the project's modules declare: {projAll}; in names_project_ok.tsv: {projOk.size}"
  IO.println s!"in names_env_ok.tsv: {envOk.size}"
  -- what an export of each list should hold, by lean4export's rule
  for (label, roots) in [("names_project_ok.tsv", projOk), ("names_env_ok.tsv", envOk)] do
    let mut seen : NameSet := {}
    let mut missing : Array Name := #[]
    let mut todo : Array Name := roots
    while !todo.isEmpty do
      let c := todo.back!
      todo := todo.pop
      if seen.contains c then continue
      match env.find? c with
      | none => missing := missing.push c
      | some ci =>
        if ci.isUnsafe || ci.isPartial then continue
        seen := seen.insert c
        for d in needs recMap ci do
          if !seen.contains d then todo := todo.push d
    let mut kinds : Std.HashMap String Nat := {}
    let mut libs : Std.HashMap Name Nat := {}
    let mut axioms : Array Name := #[]
    for c in seen do
      let some ci := env.find? c | continue
      kinds := kinds.insert (kindOf ci) (kinds.getD (kindOf ci) 0 + 1)
      if ci matches .axiomInfo _ then axioms := axioms.push c
      let m := modOf c
      let r := if isProject m then `project else m.getRoot
      libs := libs.insert r (libs.getD r 0 + 1)
    IO.println s!"==== {label}: {roots.size} names"
    IO.println s!"constants in the closure: {seen.size}; names not found: {missing}"
    IO.println s!"by kind: {kinds.toArray.qsort (fun a b => a.1 < b.1)}"
    IO.println s!"axioms: {axioms.qsort (fun a b => a.toString < b.toString)}"
    IO.println s!"by library: {libs.toArray.qsort (fun a b => a.2 > b.2)}"

end AllNames
