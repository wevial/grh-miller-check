import DetPrimality.EndToEnd

/-!
A check file of my own, compiled against the project after its build (network off, in the sandbox).
It is not part of the project.  It is in the root namespace and opens nothing, so every
unqualified name below is Mathlib's or Lean's.
-/

set_option pp.fullNames true

/-! ## 1. The hypothesis

By definitional unfolding, the project's `DirichletLZerosOnLine` is the proposition written out
here, which is the statement the November 2026 archive proves as `LFunction_eq_zero_re`. -/

example : DirichletLZerosOnLine =
    (∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2) := rfl

#print DirichletLZerosOnLine

/-! ## 2. The program, as Lean holds it -/

#print DetPrimality.log2SqUpper
#print DetPrimality.Miller.millerBound
#print DetPrimality.Miller.millerDet
#print DetPrimality.Miller.sprp
#print DetPrimality.millerDetBest

/-- The limit with `c = 1`, in plain terms: `⌈0.480454 · (bit length of n)²⌉`. -/
theorem replay_bound (n : ℕ) :
    DetPrimality.Miller.millerBound 1 n
      = ⌈(480454 / 1000000 : ℚ) * ((Nat.log2 n + 1 : ℕ) : ℚ) ^ 2⌉₊ := by
  rw [DetPrimality.Miller.millerBound, DetPrimality.log2SqUpper, one_mul]

/-- The limit is never below `(ln n)²` (the project's own lemma, restated). -/
theorem replay_bound_ge (n : ℕ) :
    Real.log n ^ 2 ≤ (DetPrimality.Miller.millerBound 1 n : ℝ) := by
  have h := DetPrimality.Miller.millerBound_ge (c := 1) (by norm_num) n
  simpa using h

/-- What the test does to an odd `n > 2`: every integer base from 2 up to, but not including,
the smaller of the limit and `n` is put through the strong test (the project's own lemma). -/
theorem replay_bases (n : ℕ) (h2 : 2 < n) (hodd : n % 2 = 1) :
    DetPrimality.Miller.millerDet 1 n = true ↔
      ∀ a, 2 ≤ a → a < DetPrimality.Miller.millerBound 1 n → a < n →
        DetPrimality.Miller.sprp n a = true :=
  DetPrimality.Miller.millerDet_iff_all 1 h2 hodd

/-- The strong test of one base, in `ZMod n`, with `n - 1 = 2 ^ s * d` and `d` odd. -/
theorem replay_sprp (n : ℕ) (hn : 1 < n) (a : ℕ) :
    DetPrimality.Miller.sprp n a = true ↔
      (a : ZMod n) ^ DetPrimality.Miller.oddPart (n - 1) = 1 ∨
        ∃ r < DetPrimality.Miller.twoVal (n - 1),
          (a : ZMod n) ^ (DetPrimality.Miller.oddPart (n - 1) * 2 ^ r) = -1 :=
  DetPrimality.Miller.sprp_iff hn a

theorem replay_decomp (m : ℕ) (hm : m ≠ 0) :
    2 ^ DetPrimality.Miller.twoVal m * DetPrimality.Miller.oddPart m = m ∧
      DetPrimality.Miller.oddPart m % 2 = 1 :=
  ⟨DetPrimality.Miller.twoVal_spec m, DetPrimality.Miller.oddPart_odd hm⟩

/-! ## 3. The theorems, restated with the hypothesis written out, proved by the project's -/

theorem replay_miller_one
    (h : ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2)
    (n : ℕ) : DetPrimality.Miller.millerDet 1 n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH h n

theorem replay_miller_70
    (h : ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2)
    (n : ℕ) (hn : 10 ^ 11 ≤ n) : DetPrimality.Miller.millerDet (7 / 10) n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH_70 h n (by exact_mod_cast hn)

theorem replay_miller_65
    (h : ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2)
    (n : ℕ) (hn : 10 ^ 13 ≤ n) : DetPrimality.Miller.millerDet (13 / 20) n = true ↔ Nat.Prime n :=
  DetPrimality.millerDet_correct_of_GRH_65 h n (by exact_mod_cast hn)

#check @DetPrimality.millerDet_correct_of_GRH
#check @DetPrimality.millerDet_correct_of_GRH_70
#check @DetPrimality.millerDet_correct_of_GRH_65
#check @DetPrimality.millerDetBest_correct_of_GRH
#check @DetPrimality.charBound_table_of_GRH
#check @DetPrimality.charBound_record_tight_of_GRH
#check @DetPrimality.subgroupBound_table_of_GRH
#check @DetPrimality.subgroupBound_eventually_of_GRH
#print DetPrimality.Bach.R11Bound
#print DetPrimality.Bach.R12Bound

/-! ## 4. What the proofs rest on -/

#print axioms replay_bound
#print axioms replay_bound_ge
#print axioms replay_bases
#print axioms replay_sprp
#print axioms replay_miller_one
#print axioms replay_miller_70
#print axioms replay_miller_65
#print axioms DetPrimality.millerDetBest_correct_of_GRH
#print axioms DetPrimality.charBound_table_of_GRH
#print axioms DetPrimality.charBound_record_tight_of_GRH
#print axioms DetPrimality.subgroupBound_table_of_GRH
#print axioms DetPrimality.subgroupBound_eventually_of_GRH

-- A control.  The project keeps four `sorry` in `Bach/Blueprint.lean`; a theorem that uses them
-- must show `sorryAx` here, or this report would be telling me nothing.
#print axioms DetPrimality.Bach.grh_implies_bach

/-! ## 5. Running it (compiled code, not the kernel) -/

-- every n below 3000 against Mathlib's own decision procedure for `Nat.Prime`: expect []
#eval (List.range 3000).filter (fun n => DetPrimality.Miller.millerDet 1 n != decide (Nat.Prime n))
-- the 7/10 rule is proved only from 10^11 up; below that, for information: expect [] if it happens to hold
#eval (List.range 20000).filter
  (fun n => DetPrimality.Miller.millerDet (7 / 10) n != decide (Nat.Prime n))
-- the limit at the four sizes measured in this folder, for c = 1 and c = 7/10
#eval [64, 256, 1024, 4096].map (fun b =>
  (b, DetPrimality.Miller.millerBound 1 (2 ^ b - 1), DetPrimality.Miller.millerBound (7 / 10) (2 ^ b - 1)))
-- how many bases a 64-bit input gets: the limit, minus the bases 0 and 1
#eval DetPrimality.Miller.millerBound 1 (2 ^ 64 - 59) - 2
-- composites that fool many small bases, then primes; the Python in this folder is run on the same list
#eval [9, 15, 25, 49, 561, 1105, 2047, 41041, 3215031751, 341550071728321, 3825123056546413051,
  318665857834031151167461, 2 ^ 61 + 1, 2 ^ 64 - 57].map
  (fun n => (n, DetPrimality.Miller.millerDet 1 n, DetPrimality.millerDetBest n))
#eval [2, 3, 5, 7, 1000003, 1000000007, 2 ^ 61 - 1, 2 ^ 64 - 59, 2 ^ 89 - 1, 2 ^ 127 - 1].map
  (fun n => (n, DetPrimality.Miller.millerDet 1 n, DetPrimality.millerDetBest n))
