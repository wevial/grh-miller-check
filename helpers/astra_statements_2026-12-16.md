# Astra's reading of the Lean statements, 16 December 2026

The reply of gpt-6.3-astra (reasoning effort xhigh) to the brief in `statements_brief_2026-12-16.md`, written without sight of my reading or
of the other helper's. It is the helper's text as returned. One mechanical change: the two long local paths
are shortened, to `REPO` for the read-only copy of `MaxFeldman1/Deterministic-Primality-GRH` at `06b967a` and
to `MATHLIB` for Mathlib at the commit that project pins. Neither copy is kept; file and line numbers refer to
those commits. What I took from it is in the README, under "Three readings of the statements".

---

## 1. The eight statements

**My reading is that the project states genuine deterministic Miller correctness theorems, conditional on precisely the GRH proposition in the question.** The executable cutoff is slightly larger than the corresponding real logarithmic cutoff. The small-input proof uses trial division, but the executable Miller test does not.

All eight statements below are in [lean/DetPrimality/EndToEnd.lean][end], namespace `DetPrimality` (line 48). I quote their declarations, omitting proof bodies.

### The common executable test

I read the definitions in [Miller/Basic.lean][basic], lines 23–31, 46–87 and 322–337, and [LogTwo.lean][logtwo], lines 14–26.

Writing \(L(0)=1\) and, for \(n>0\),
\[
 L(n)=\lfloor\log_2 n\rfloor+1,
 \qquad B_c(n)=\left\lceil c\,\frac{480454}{1000000}\,L(n)^2\right\rceil,
\]
the algorithm for the positive constants here is exactly as follows.

1. Return false for \(n<2\), true for \(n=2\), false for all remaining even \(n\).
2. Otherwise write \(n-1=2^s d\), with \(d\) odd.
3. Return true iff **every integer**
   \[
   2\le a<\min(B_c(n),n)
   \]
   satisfies
   \[
   a^d\equiv1\pmod n
   \quad\text{or}\quad
   \exists r\in\{0,\ldots,s-1\},\quad a^{d2^r}\equiv-1\pmod n.
   \]

The bases include composite integers and nonunits. There is no prime-base filter. The upper endpoint is excluded. The code uses binary modular exponentiation separately for the indicated exponents. `sprp_iff` and `millerDet_iff_all` explicitly state these equivalences (Basic, lines 101–105 and 336–344).

The bit-length interpretation follows from Mathlib [Data/Nat/Log.lean:309–314][natlog] and [Analysis/SpecialFunctions/Log/Base.lean:400–408][logbase]. The ceiling is the least natural number at least the argument ([Algebra/Order/Floor/Defs.lean:122–150][ceil]).

**Constant comparison, inferred numerically.** The rational is \(240227/500000=0.480454\), slightly **above** \((\ln2)^2\approx0.480453014\), and substantially **below** \(1/(\ln2)^2\approx2.081369\). The project needs the former comparison and proves it (LogTwo, lines 17–22). The bit-length conversion multiplies by \((\ln2)^2\). Asymptotically the unrounded cutoff divided by \(c(\ln n)^2\) tends to approximately \(1.00000205\).

For all three constants in the requested statements, the results at \(0,1,2,3\) are respectively **false, false, true, true**. At 3 the cutoff is 2 and the base list is empty. Every even input other than 2 returns false. These are deductions from the definitions.

### The four correctness theorems

**Lines 106–107**

```lean
theorem millerDet_correct_of_GRH (hGRH : DirichletLZerosOnLine) (n : ℕ) :
    Miller.millerDet 1 n = true ↔ n.Prime
```

Under GRH, for every natural \(n\), the algorithm above with \(B_1(n)=\lceil0.480454L(n)^2\rceil\) returns true iff \(n\) is prime.

**Lines 263–264**

```lean
theorem millerDet_correct_of_GRH_70 (hGRH : DirichletLZerosOnLine) (n : ℕ) (hn : (10 : ℝ) ^ 11 ≤ n) :
    Miller.millerDet (7 / 10) n = true ↔ n.Prime
```

Under GRH, for every \(n\ge10^{11}\), the same equivalence holds with cutoff \(\lceil0.3363178L(n)^2\rceil\).

**Lines 277–278**

```lean
theorem millerDet_correct_of_GRH_65 (hGRH : DirichletLZerosOnLine) (n : ℕ) (hn : (10 : ℝ) ^ 13 ≤ n) :
    Miller.millerDet (13 / 20) n = true ↔ n.Prime
```

Under GRH, for every \(n\ge10^{13}\), the same equivalence holds with cutoff \(\lceil0.3122951L(n)^2\rceil\).

**Lines 287–288**

```lean
theorem millerDetBest_correct_of_GRH (hGRH : DirichletLZerosOnLine) (n : ℕ) :
    millerDetBest n = true ↔ n.Prime
```

Under GRH, for every natural \(n\), the equivalence holds with the first cutoff for \(n<10^{11}\) and the second cutoff for \(n\ge10^{11}\). The definition at lines 284–285 never switches to 0.66 or 0.65.

### The two subgroup theorems

**Lines 243–249**

```lean
theorem subgroupBound_table_of_GRH (hGRH : DirichletLZerosOnLine) :
    (∀ n : ℕ, (10 : ℝ) ^ 10 ≤ n → Bach.R12Bound 0.75 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 10 ≤ n → Bach.R12Bound 0.72 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 11 ≤ n → Bach.R12Bound 0.7 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 11 ≤ n → Bach.R12Bound 0.68 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 12 ≤ n → Bach.R12Bound 0.66 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 13 ≤ n → Bach.R12Bound 0.65 n)
```

Under GRH, for each pair
\[
(c,N)=(.75,10^{10}),(.72,10^{10}),(.70,10^{11}),
(.68,10^{11}),(.66,10^{12}),(.65,10^{13}),
\]
every integer \(n\ge N\) and every subgroup \(H\le(\mathbb Z/n\mathbb Z)^\times\) of index at least four admit an integer \(1\le a<c(\ln n)^2\) such that either \(\gcd(a,n)>1\) or the residue of \(a\) is a unit outside \(H\).

This unfolds [Bach/R12M4Real.lean:20–23][r12real].

**Lines 254–257**

```lean
theorem subgroupBound_eventually_of_GRH (hGRH : DirichletLZerosOnLine) :
    ∀ c : ℝ, 0.6417 < c → ∃ N₀ : ℕ, ∀ n : ℕ, N₀ ≤ n → ∀ H : Subgroup (ZMod n)ˣ, 4 ≤ H.index →
      ∃ a : ℕ, 1 ≤ a ∧ (a : ℝ) < c * Real.log n ^ 2 ∧
        (¬ IsUnit (a : ZMod n) ∨ ∃ u : (ZMod n)ˣ, (u : ZMod n) = a ∧ u ∉ H)
```

Under GRH, for every real \(c>0.6417\), there is a natural \(N_0\) such that the preceding subgroup conclusion holds for every \(n\ge N_0\). The strict inequality excludes the endpoint. I read an actual choice \(N_0=\lceil\exp(10^8/0.80106)\rceil\) in [Bach/R12M4.lean:171–187][r12]. It is independent of \(c\).

### The two character theorems

**Lines 226–231**

```lean
theorem charBound_table_of_GRH (hGRH : DirichletLZerosOnLine) :
    (∀ n : ℕ, (10 : ℝ) ^ 9 ≤ n → Bach.R11Bound 0.95 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 10 ≤ n → Bach.R11Bound 0.9 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 11 ≤ n → Bach.R11Bound 0.85 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 13 ≤ n → Bach.R11Bound 0.8 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 14 ≤ n → Bach.R11Bound 0.78 n)
```

Under GRH, for each pair
\[
(c,N)=(.95,10^9),(.90,10^{10}),(.85,10^{11}),
(.80,10^{13}),(.78,10^{14}),
\]
every integer \(n\ge N\) and every nonprincipal complex Dirichlet character \(\chi\bmod n\) admit an integer \(1\le a<c(\ln n)^2\) with \(\chi(a\bmod n)\ne1\).

This unfolds [Bach/R11Defs.lean:85–87][r11defs].

**Lines 237–238**

```lean
theorem charBound_eventually_of_GRH (hGRH : DirichletLZerosOnLine) :
    ∀ c : ℝ, 0.7772 < c → ∃ N₀ : ℕ, ∀ n : ℕ, N₀ ≤ n → Bach.R11Bound c n
```

Under GRH, for every real \(c>0.7772\), there is a natural \(N_0\) such that the preceding character conclusion holds for every \(n\ge N_0\). Again the endpoint is excluded. The proof chooses \(\lceil\exp(10^8/0.88158)\rceil\) ([Bach/R11Asm.lean:280–294][r11asm]).

All four number-theoretic bounds apply to prime and composite moduli alike. The witness can depend on the character or subgroup. None requires a prime witness or a coprime witness. Mathlib's character vanishes on nonunits ([NumberTheory/MulChar/Basic.lean:72–73,128–129,257–260][mulchar]). Although the displayed lower bound is 1, the defining conditions exclude 1.

## 2. The GRH hypothesis

**Yes, literally the supplied proposition.** [lean/Statements.lean:1,10–12][statements] imports Mathlib and defines

```lean
def DirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
```

It includes all positive moduli, principal and nonprincipal characters, primitive and imprimitive characters. It concerns zeros strictly inside the open critical strip. It imposes no assertion here about zeros on the boundary or outside the strip.

I checked the pinned Mathlib definitions.

- [DirichletCharacter/Basic.lean:40][dirchar] defines a Dirichlet character as a multiplicative character on `ZMod N`.
- [LSeries/DirichletContinuation.lean:49–77][continuation] defines `DirichletCharacter.LFunction` through `ZMod.LFunction`, identifies modulus 1 with `riemannZeta`, and gives agreement with the Dirichlet series for \(\Re s>1\).
- [LSeries/ZMod.lean:76–95][zmodL] defines the continuation by a finite linear combination of Hurwitz zeta functions. Consequently the GRH proposition uses the continued L-function. There is no local substitute.

The project's other three propositions in Statements, lines 3–8 and 14–16, are distinct and absent from the eight theorem hypotheses.

**Joining the archive.** [GRHStatements.lean:1–10][grh] imports `Statements`. [grh-bridge/GRHBridge.lean:1–15,39–65][bridge] imports `Main` and `DetPrimality` and directly supplies `LFunction_eq_zero_re` as the hypothesis. No mathematical conversion lemma is used. Given the archive theorem with that type and compatible imports, nothing further is mathematically necessary.

I did not independently read the archive or compare hashes. The shared-module and byte-identity claims are the project's reports ([STATUS.md:472–483][status]).

## 3. Qualifications, dependencies and computation

### Meaning of the statements

- **Ordinary primality.** I found no project redefinition of `Nat.Prime`, `DirichletCharacter`, `LFunction` or `RiemannHypothesis`. Mathlib defines `Nat.Prime` as irreducibility and explicitly proves the usual divisor characterization ([Data/Nat/Prime/Defs.lean:38–43,98–104][prime]). I found no local notation, instance declaration or section hypothesis altering the eight statements. The project has `autoImplicit = false` ([lakefile.toml:4–11][lakefile]). The `[NeZero N]` in GRH means \(N\ne0\). There is no `[Fact n.Prime]` in these Miller theorems.
- **Natural-number arithmetic.** `n - 1` and `min ... n - 2` are truncated subtraction. An empty list passes `.all`. The odd decomposition recursively divides even positive numbers by two, the exponentiation recursively uses floor division by two. The actual cutoff multiplication and `7 / 10`, `13 / 20` are rational, with one final natural ceiling. The thresholds involving `(10 : ℝ)` are exact real comparisons against the cast of \(n\). See Basic, lines 23–28, 46–52, 84–87, 322–344.
- **Exact versus approximate cutoff.** Basic, lines 332–334 prove \(c(\ln n)^2\le B_c(n)\) for \(c\ge0\). The correctness statements concern the larger executable cutoff. For example, at \(n=9,c=1\) the algorithm's candidate list is \(2,\ldots,7\), whereas the integers from 2 strictly below \((\ln9)^2\) are \(2,3,4\). This is my deduction. One cannot deduce correctness for a shorter list solely from correctness for a longer one.
- **No alternative primality decision in the executable.** I found no trial division, `decide n.Prime`, lookup table or GRH oracle in `millerDet` or its computational callees. [Miller/Composite.lean:23–39][composite] proves that nonunits fail. Basic, lines 304–315 and 346–354 prove prime acceptance unconditionally, even for arbitrary rational \(c\). GRH is needed for the composite-rejection argument.
- **Scope.** The subgroup and character results are existence statements. The eventual subgroup theorem does not itself state an eventual Boolean Miller equivalence or produce a witness-finding program. That consequence follows mathematically using the subgroup containment theorem and the base test. Similarly, the 0.68 row is stronger than the 0.70 row at the same threshold, although there is no corresponding named `_68` correctness theorem in EndToEnd.

### Where the four `sorry` statements go

**My source-level finding is that I found no chain of uses from the current `millerDet_correct_of_GRH` to any of them.** There is an import dependency on their file.

The four actual `sorry` tokens are at [Bach/Blueprint.lean:51,62,76,85][blueprint], in declarations beginning at lines 48, 58, 70, 83. Their explicit downstream uses go through the older lemmas at lines 88–98, 204–221, 255–259, 268–317, 531–550, 602–603, and through `blueprintInputs` in [Bach/Assembly.lean:55–60][assembly]. The separate `bachInputs` at lines 69–78 supplies proved replacements, used by the older 1024 result at lines 278–284.

The current constant-one proof takes a different route.

- EndToEnd, lines 106–109 → [Miller/LLSMiller.lean:73–96][llsmiller]. It splits at 3000.
- Below 3000 it uses the finite verification described below. Above that threshold it uses the character bound at [Bach/LLSAssembly.lean:119–159][llsassembly], with four supplied inputs. Their exact types are in [Bach/LLSDefs.lean:44–67][llsdefs].
- The supplied proofs are [LLSZetaLower.lean:314–323][zetalower], [LLSPerronMain.lean:45–56][perron], [LLSGain.lean:345–351][gain], and [LLSElem.lean:94–130][elem]. For example, LLSPerronMain uses `summable_zeroOrd_div_normSq_proof`, distinct from the sorried `summable_zeroOrd_div_normSq`.
- LLSDefs line 1 imports Blueprint. Its `zeroOrd` definition and the proved GRH consequence `re_eq_half_of_zeroOrd_ne_zero` (Blueprint, lines 24–25 and 168–179) are reused. This explains why simply checking imports would give a misleading answer.
- The smaller-constant proofs use `r11_inputs` (EndToEnd, lines 220–222), [Miller/R12Miller.lean:22–94,109–118][r12miller] and [Miller/LiarIndex.lean:216–220][liar]. The latter requires an odd composite greater than 2 other than 9. The size hypotheses discharge that exception. The analytic input propositions themselves contain GRH implications (R11Defs, lines 54–78), and the final proofs supply the inputs. No additional hypothesis escapes into the requested types.

`Nat.minFac` occurs in proof arguments, including LLSMiller lines 51–58 and R12Miller lines 55–62, to handle the case where a supplied witness is at least \(n\). It is absent from the executable definition.

[Audit.lean:8,111–138][audit] requests `#print axioms` for all eight theorems and relevant intermediates. Lines 24–32 separately request the old results. **The commands alone are not audit output.** STATUS lines 450–452 and 496–497 report standard axioms only. I cannot independently certify the elaborated dependency graph or kernel acceptance by this reading.

### What `decide` checks

The material computational step for primality is [Miller/LLSSmall.lean][small].

- Lines 15–93 define structurally recursive mirrors of the decomposition and bit length, an integer implementation of the rational ceiling, and a mirror of the Miller test. Proofs identify them with the executable functions.
- Lines 95–120 define a trial-division predicate for \(n<3000\). Its ordinary `decide` calls check \(2\le n\), \(m<2\), \(n<m^2\), and \(n\bmod m=0\), for \(0\le m<55\). It proves equivalence to `Nat.Prime` using Mathlib's `Nat.prime_def_le_sqrt`.
- Lines 122–130 use `decide +kernel` to verify equality of the two Boolean results for **every \(0\le n<3000\)** and transfer that equality to `millerDet 1`. This is a proof by finite computation, separate from the algorithm.

Other relevant decision computations I found are as follows.

- LiarIndex, lines 63–67 and 265–269, checks the inverse of 4 modulo 27, \(4^9=1\), \(4^3\ne1\) there, and the divisibility of 6 by 1, 2 and 3.
- [LLSZetaConst.lean:109–125][zetaconst] and [SharpZeroSum.lean:254–274,549–571][sharp] check harmonic-number bounds, integer-power comparisons bounding \(\log\pi\), and finite rational sums used in analytic estimates.
- [R11ZeroSumNum.lean:90–115,247–262][zerosnum] checks a fixed-point logarithm table through 255 by integer-power inequalities and bounds on weighted partial sums. [R11ChiF.lean:377–394][chif] checks further such sums. [R11ZeroSumGamma.lean:203–216][zerosgamma], [R11ChiBound.lean:67,102–104,363–365][chibound] and [R11ZetaXNum.lean:135][zetanum] check finite rational sums for digamma/trigamma estimates, parity facts and integer-power bounds. [R11AsmCore.lean:127][asmcore] checks \(\binom31=3\).
- R11Asm, lines 29–39, 137–248 and 294, and R12M4, lines 48–135 and 187, use `decide +kernel` on integer-power inequalities sufficient for \(\log((A/100)^4)\le p/100\) for the selected numerical parameters.

I found **no executable `native_decide` use** in the project Lean sources. The matches were comments. I have not accounted for every decision invocation in unrelated historical or numerical-certificate modules.

## 4. README and STATUS discrepancies

I read [README.md][readme] and [STATUS.md][status] throughout.

- **The current headline Miller statements agree** with README lines 35, 44–45 and STATUS lines 432–448, 485–495, subject to the precise cutoff above. “About” is important. The combined test switches at equality, which “above” leaves ambiguous.
- **README line 104 drops the oddness condition.** Its proof sketch says composite \(n\), with index at least four for \(n\ne9\). Both Basic lines 199–201 and LiarIndex lines 218–220 require oddness. As written for all composites, the index claim already fails for \(n=4\), whose unit group has order two. This does not affect executable correctness.
- **README line 46 calls the subgroup theorem an asymptotic Miller result.** That is a reasonable mathematical consequence, but the quoted Lean statement is about subgroups. README line 37 weakens the strict `<` in its own displayed theorem to `≤` in prose.
- **The archive bridge coverage is overstated if read literally.** README lines 6–13 and 20–22 suggest unconditional counterparts throughout, and STATUS lines 489–497 group the results together. GRHBridge contains the constant-one, 0.70, combined, both character, and eventual subgroup counterparts. I found no separately declared 0.65, 0.66 or subgroup-table counterpart there. They would follow directly by supplying the same archive proof. Likewise, Audit does not explicitly print the `_66` end-to-end theorem despite README line 132's “all of them.”
- **STATUS is chronological.** Lines 28, 73, 90–105 and 140 describe an earlier proof with four inherited sorries, \(c=1024\) and cutoff \(\lceil c\rceil L^2\). Lines 167–215 supersede the dependency claim, and lines 432–448 supersede the main constant. The old cutoff formula is wrong for the current source.
- **There are stronger character results** than the requested 0.7772 theorem. EndToEnd lines 300–319 ultimately state every \(c>0.760753\) eventually. Conversely, STATUS lines 522–526 state an exact-looking numerical value and a framework conclusion. [R14CertB3p3m39.lean:553,625–634][tight] gives a certificate and an eventual inequality, and [dual2_Main.lean:76–102][dual] gives a Fourier-functional inequality and a numerical reciprocal-square inequality. I did not find an exact equality to the decimal in STATUS or a standalone theorem quantifying over proof methods in those statements.
- The running-time claims are separate from these eight results. The distinction in README lines 65–80 is justified by [Complexity/cx_Fast.lean:40–60,95–99][fast] and [Complexity/cx_Main.lean:40–65][cxmain], which concern equivalent implementations and a specified cost model.

**Limits of this review.** I read the specified files, the linked definitions and proof passages, and searched the project Lean sources for relevant declarations and uses. I did not read every analytic proof line, all of Mathlib, the external archive, research notes or generator scripts. I encountered no dedicated factoring or discrete-logarithm file requiring review. I performed no build, kernel replay, execution, network access or file modification. The reported build results, external archive validity and literature-priority claims remain independently unverified.

[end]: REPO/lean/DetPrimality/EndToEnd.lean
[basic]: REPO/lean/DetPrimality/Miller/Basic.lean:322
[logtwo]: REPO/lean/DetPrimality/LogTwo.lean:15
[natlog]: MATHLIB/Mathlib/Data/Nat/Log.lean:309
[logbase]: MATHLIB/Mathlib/Analysis/SpecialFunctions/Log/Base.lean:400
[ceil]: MATHLIB/Mathlib/Algebra/Order/Floor/Defs.lean:122
[r12real]: REPO/lean/DetPrimality/Bach/R12M4Real.lean:20
[r12]: REPO/lean/DetPrimality/Bach/R12M4.lean:171
[r11defs]: REPO/lean/DetPrimality/Bach/R11Defs.lean:85
[r11asm]: REPO/lean/DetPrimality/Bach/R11Asm.lean:280
[mulchar]: MATHLIB/Mathlib/NumberTheory/MulChar/Basic.lean:72
[statements]: REPO/lean/Statements.lean:10
[dirchar]: MATHLIB/Mathlib/NumberTheory/DirichletCharacter/Basic.lean:40
[continuation]: MATHLIB/Mathlib/NumberTheory/LSeries/DirichletContinuation.lean:61
[zmodL]: MATHLIB/Mathlib/NumberTheory/LSeries/ZMod.lean:83
[grh]: REPO/lean/DetPrimality/GRHStatements.lean
[bridge]: REPO/grh-bridge/GRHBridge.lean:14
[status]: REPO/STATUS.md
[prime]: MATHLIB/Mathlib/Data/Nat/Prime/Defs.lean:42
[lakefile]: REPO/lean/lakefile.toml:4
[composite]: REPO/lean/DetPrimality/Miller/Composite.lean:23
[blueprint]: REPO/lean/DetPrimality/Bach/Blueprint.lean:48
[assembly]: REPO/lean/DetPrimality/Bach/Assembly.lean:55
[llsmiller]: REPO/lean/DetPrimality/Miller/LLSMiller.lean:73
[llsassembly]: REPO/lean/DetPrimality/Bach/LLSAssembly.lean:119
[llsdefs]: REPO/lean/DetPrimality/Bach/LLSDefs.lean:44
[zetalower]: REPO/lean/DetPrimality/Bach/LLSZetaLower.lean:314
[perron]: REPO/lean/DetPrimality/Bach/LLSPerronMain.lean:45
[gain]: REPO/lean/DetPrimality/Bach/LLSGain.lean:345
[elem]: REPO/lean/DetPrimality/Bach/LLSElem.lean:94
[r12miller]: REPO/lean/DetPrimality/Miller/R12Miller.lean:22
[liar]: REPO/lean/DetPrimality/Miller/LiarIndex.lean:218
[audit]: REPO/lean/DetPrimality/Audit.lean:111
[small]: REPO/lean/DetPrimality/Miller/LLSSmall.lean:95
[zetaconst]: REPO/lean/DetPrimality/Bach/LLSZetaConst.lean:109
[sharp]: REPO/lean/DetPrimality/Bach/SharpZeroSum.lean:254
[zerosnum]: REPO/lean/DetPrimality/Bach/R11ZeroSumNum.lean:95
[chif]: REPO/lean/DetPrimality/Bach/R11ChiF.lean:377
[zerosgamma]: REPO/lean/DetPrimality/Bach/R11ZeroSumGamma.lean:203
[chibound]: REPO/lean/DetPrimality/Bach/R11ChiBound.lean:102
[zetanum]: REPO/lean/DetPrimality/Bach/R11ZetaXNum.lean:135
[asmcore]: REPO/lean/DetPrimality/Bach/R11AsmCore.lean:127
[readme]: REPO/README.md
[tight]: REPO/lean/DetPrimality/Bach/R14CertB3p3m39.lean:625
[dual]: REPO/lean/DetPrimality/Barrier/dual2_Main.lean:76
[fast]: REPO/lean/DetPrimality/Complexity/cx_Fast.lean:40
[cxmain]: REPO/lean/DetPrimality/Complexity/cx_Main.lean:40
