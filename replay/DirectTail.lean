
/-! -----------------------------------------------------------------------------------------------
Everything above this line is `grh-bridge/GRHBridge.lean` of `MaxFeldman1/Deterministic-Primality-GRH`
at `06b967aa`, less its twelve `#print axioms` lines.  `replay/direct.sh one` puts the two halves
together and prints the lines it drops.  What follows is mine and is part of neither project.

Why one file and one report.  An axiom report walks every proof term its theorem depends on.  Here
that is the whole proof of GRH: 94 GB of compiled files, on a machine with 27 GB of memory, so each
report reads the proof from disk again.  The bridge file asks for twelve.  `garden_direct_bundle`
below is one term that uses all twelve theorems and my three restatements, and a theorem's axioms are
among the axioms of anything that uses it, so the one report on the bundle covers each of the fifteen,
and `LFunction_eq_zero_re` with them.
-/

set_option pp.fullNames true

/-! The proposition the primality project assumes and the one the November proof proves are the same
constant, `DirichletLZerosOnLine` of the module `Statements`, and by unfolding it is this. -/

example : DirichletLZerosOnLine =
    (∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2) := rfl

#check (LFunction_eq_zero_re : DirichletLZerosOnLine)

/-! The test with no hypothesis, restated with `Nat.Prime` spelled out. -/

theorem garden_miller_one (n : ℕ) : DetPrimality.Miller.millerDet 1 n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH LFunction_eq_zero_re n

theorem garden_miller_70 (n : ℕ) (hn : 10 ^ 11 ≤ n) :
    DetPrimality.Miller.millerDet (7 / 10) n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH_70 LFunction_eq_zero_re n (by exact_mod_cast hn)

theorem garden_miller_best (n : ℕ) : DetPrimality.millerDetBest n = true ↔ Nat.Prime n :=
  DetPrimality.millerDetBest_correct_of_GRH LFunction_eq_zero_re n

/-- One term that uses all fifteen theorems. -/
def garden_direct_bundle :=
  And.intro @millerDet_correct <| And.intro @millerDetBits_correct <|
  And.intro @sqrtModDet_correct <| And.intro @sqrtModDet_isSome_iff <|
  And.intro @charBound_table <| And.intro @charBound_eventually <|
  And.intro @subgroupBound_eventually <| And.intro @millerDet_70_correct <|
  And.intro @millerDetBest_correct <| And.intro @charBound_record <|
  And.intro @charBound_record076 <| And.intro @charBound_record_tight <|
  And.intro @garden_miller_one <| And.intro @garden_miller_70 @garden_miller_best

#print axioms garden_direct_bundle

/-! What is loaded, and what `LFunction_eq_zero_re` is in it.  Counting the constants reads no proof. -/

open Lean in
#eval show Lean.Elab.Command.CommandElabM Unit from do
  let env ← getEnv
  let mods := env.header.moduleNames
  IO.println s!"modules loaded: {mods.size}; constants: {env.constants.fold (fun n _ _ => n + 1) 0}"
  for r in [`Mathlib, `DetPrimality, `Init, `Lean, `Std, `Batteries, `Aesop] do
    IO.println s!"modules under {r}: {(mods.filter fun m => m.getRoot == r).size}"
  for c in [`LFunction_eq_zero_re, `riemannHypothesis] do
    let kind := match env.find? c with
      | some (.thmInfo _) => "a theorem"
      | some (.axiomInfo _) => "an axiom"
      | some _ => "another kind of constant"
      | none => "not there"
    let home := match env.getModuleIdxFor? c with
      | some i => s!"module {mods[i.toNat]!}"
      | none => "this file"
    IO.println s!"{c} is {kind}, declared in {home}"
