
/-! -----------------------------------------------------------------------------------------------
Everything above this line is `Unconditional/Unconditional.lean` of `amrehan/grh-miller` at
`e3e573a1`, less its ten `#print axioms` lines.  `replay/direct.sh gm` puts the two halves together
and prints the lines it drops.  What follows is mine and is part of neither project.

One term and one axiom report, for the reason given in `DirectTail.lean`: a report walks every proof
term under its theorem, which here is the whole proof of GRH, and this machine has to read that from
disk each time.  A theorem's axioms are among the axioms of anything that uses it, so the one report
on the bundle covers each of the ten theorems.
-/

set_option pp.fullNames true

#check (LFunction_eq_zero_re : DirichletLZerosOnLine)
#check (dirichletLZerosOnLine : GRHMiller.DirichletLZerosOnLine)

set_option linter.defProp false in
/-- One term that uses all ten theorems. -/
def garden_direct_gm_bundle :=
  And.intro @dirichletLZerosOnLine <| And.intro @bach <|
  And.intro @exists_miller_witness_lt <| And.intro @prime_iff_no_miller_witness_lt <|
  And.intro @small_ne_one <| And.intro @small_nonresidue <|
  And.intro @prime_iff_no_small_miller_witness <| And.intro @prime_iff_no_miller_witness_le_cutoff <|
  And.intro @millerPrime_iff @abelian_dedekindZeta_RH

#print axioms garden_direct_gm_bundle

/-! What is loaded, and what `LFunction_eq_zero_re` is in it.  Counting the constants reads no proof. -/

open Lean in
#eval show Lean.Elab.Command.CommandElabM Unit from do
  let env ← getEnv
  let mods := env.header.moduleNames
  IO.println s!"modules loaded: {mods.size}; constants: {env.constants.fold (fun n _ _ => n + 1) 0}"
  for r in [`Mathlib, `GRHMiller, `Zeta23, `DetPrimality, `Init, `Lean, `Std, `Batteries, `Aesop] do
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
