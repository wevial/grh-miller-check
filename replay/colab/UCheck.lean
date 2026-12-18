import Main
import DetPrimality.EndToEnd

/-!
A check file of my own for the half with no hypothesis.  It is not part of either project.

`Main` is the root module of the November 2026 proof (`LFunction_eq_zero_re`), here in the copy kept by
`leanprover-community/riemann-hypothesis`, restored from that repository's cache of compiled files.
`DetPrimality.EndToEnd` is `MaxFeldman1/Deterministic-Primality-GRH`, compiled here in the same
workspace.  It is in the root namespace and opens nothing.
-/

set_option pp.fullNames true

/-! ## 1. One proposition, two files

The proposition that the primality project assumes and the one the November proof proves are the same
constant, `DirichletLZerosOnLine` of the module `Statements`, and by unfolding it is this. -/

example : DirichletLZerosOnLine =
    (∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2) := rfl

#print DirichletLZerosOnLine
#check (LFunction_eq_zero_re : DirichletLZerosOnLine)
#check (riemannHypothesis : RiemannHypothesis)
#check @DetPrimality.millerDet_correct_of_GRH

/-! ## 2. The test, with no hypothesis -/

theorem garden_miller_one (n : ℕ) : DetPrimality.Miller.millerDet 1 n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH LFunction_eq_zero_re n

theorem garden_miller_70 (n : ℕ) (hn : 10 ^ 11 ≤ n) :
    DetPrimality.Miller.millerDet (7 / 10) n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH_70 LFunction_eq_zero_re n (by exact_mod_cast hn)

theorem garden_miller_best (n : ℕ) : DetPrimality.millerDetBest n = true ↔ Nat.Prime n :=
  DetPrimality.millerDetBest_correct_of_GRH LFunction_eq_zero_re n

#print axioms garden_miller_one
#print axioms garden_miller_70
#print axioms garden_miller_best
#print axioms LFunction_eq_zero_re
#print axioms riemannHypothesis

/-! ## 3. What is loaded -/

open Lean in
#eval show Lean.Elab.Command.CommandElabM Unit from do
  let env ← getEnv
  let mods := env.header.moduleNames
  let mut n := 0
  let mut axioms : Array Name := #[]
  for (c, ci) in env.constants do
    n := n + 1
    if ci matches .axiomInfo _ then axioms := axioms.push c
  let where_ (c : Name) : Name :=
    match env.getModuleIdxFor? c with
    | some i => mods[i.toNat]!
    | none => `UCheck
  IO.println s!"modules loaded: {mods.size}; constants: {n}"
  IO.println s!"axioms declared anywhere in them: {axioms.size}"
  for c in axioms.qsort (fun a b => a.toString < b.toString) do
    IO.println s!"    {c}  (module {where_ c})"
  for r in [`Mathlib, `DetPrimality, `Init, `Lean, `Std, `Batteries, `Aesop] do
    IO.println s!"modules under {r}: {(mods.filter fun m => m.getRoot == r).size}"
