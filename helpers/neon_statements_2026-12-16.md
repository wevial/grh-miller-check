# Neon's reading of the Lean statements, 16 December 2026

The reply of gemini-4-neon (thought level xhigh) to the brief in `statements_brief_2026-12-16.md`, written without sight of my reading or
of the other helper's. It is the helper's text as returned. One mechanical change: the two long local paths
are shortened, to `REPO` for the read-only copy of `MaxFeldman1/Deterministic-Primality-GRH` at `06b967a` and
to `MATHLIB` for Mathlib at the commit that project pins. Neither copy is kept; file and line numbers refer to
those commits. What I took from it is in the README, under "Three readings of the statements".

---

Base repository read (read-only): `REPO` (abbreviated `REPO` below; links use full paths). Mathlib read at `MATHLIB/Mathlib` (abbreviated `MATHLIB`).

---

## 1. The eight Lean theorem statements and their unfolded mathematical meaning

### Shared definitions unfolded (read in source)

* **`Miller.millerBound`** ([Miller/Basic.lean:322](REPO/lean/DetPrimality/Miller/Basic.lean#L322)) and **`log2SqUpper`** ([LogTwo.lean:15](REPO/lean/DetPrimality/LogTwo.lean#L15)):
  ```lean
  def log2SqUpper : ℚ := 480454 / 1000000
  def millerBound (c : ℚ) (n : ℕ) : ℕ := ⌈c * log2SqUpper * ((Nat.log2 n + 1 : ℕ) : ℚ) ^ 2⌉₊
  ```
  * **Bit length:** `Nat.log2 n` satisfies `if 2 ≤ n then Nat.log2 (n / 2) + 1 else 0` (read via `Nat.log2_def` in [Miller/LLSSmall.lean:36-50](REPO/lean/DetPrimality/Miller/LLSSmall.lean#L36-L50)), so `Nat.log2 0 = Nat.log2 1 = 0` and `Nat.log2 n = ⌊log₂ n⌋` for `n ≥ 1`. Thus `L(n) := Nat.log2 n + 1` is `1` for `n = 0` and `⌊log₂ n⌋ + 1` (exact binary bit length, `2^(L-1) ≤ n < 2^L`) for `n ≥ 1` (inferred).
  * **Rounding:** `⌈q⌉₊` is `Nat.ceil q` ([Algebra/Order/Floor/Defs.lean:122,138](MATHLIB/Mathlib/Algebra/Order/Floor/Defs.lean#L122-L138)), the least natural number `≥ q` (`0` if `q ≤ 0`).
  * **Exact rational constant and comparison with `(ln 2)²` and `1 / ln² 2`:** `log2SqUpper = 480454 / 1000000 = 240227 / 500000 = 0.480454`. Note that `(ln n)² = (ln 2)² · (log₂ n)²` (equivalently `(log₂ n)² = (1 / ln² 2) · (ln n)²`). So `log2SqUpper` approximates **`(ln 2)²` from above** (proved in [LogTwo.lean:17-22](REPO/lean/DetPrimality/LogTwo.lean#L17-L22)), not `1 / ln² 2` (inferred numerically):
    * `(ln 2)² ≈ 0.4804530139`, so `log2SqUpper` exceeds `(ln 2)²` by `≈ 9.86 × 10⁻⁷` (a relative factor `log2SqUpper / (ln 2)² ≈ 1.0000020524`).
    * Equivalently, `1 / log2SqUpper = 500000 / 240227 ≈ 2.08136471` lies slightly below `1 / (ln 2)² ≈ 2.08136898`.
    * Explicitly for the three constants used:
      * `c = 1`: `millerBound 1 n = ⌈(240227 / 500000) · (⌊log₂ n⌋ + 1)²⌉` (`n ≥ 1`),
      * `c = 7/10`: `millerBound (7/10) n = ⌈(1681589 / 5000000) · (⌊log₂ n⌋ + 1)²⌉` (`0.3363178 · L²`),
      * `c = 13/20`: `millerBound (13/20) n = ⌈(3122951 / 10000000) · (⌊log₂ n⌋ + 1)²⌉` (`0.3122951 · L²`).
    * Because `L(n) = ⌊log₂ n⌋ + 1 > log₂ n = (ln n)/(ln 2)` for `n ≥ 1`, `millerBound c n ≥ c · (ln n)²` for `c ≥ 0` ([Miller/Basic.lean:332-334](REPO/lean/DetPrimality/Miller/Basic.lean#L332-L334)).

* **`Miller.sprp`** ([Miller/Basic.lean:23-88](REPO/lean/DetPrimality/Miller/Basic.lean#L23-L88)):
  * `powMod a e n` computes `a ^ e % n` by binary exponentiation (proved in `powMod_eq`, [Miller/Basic.lean:31](REPO/lean/DetPrimality/Miller/Basic.lean#L31)).
  * `oddDecomp m = (s, d)` satisfies `2^s · d = m` and `d` odd when `m ≠ 0` (`oddDecomp_spec`, [Miller/Basic.lean:54-55](REPO/lean/DetPrimality/Miller/Basic.lean#L54-L55)); `twoVal m = s`, `oddPart m = d` (lines 71, 74).
  * `sprp n a` writes `n - 1 = 2^s · d` (`d` odd for `n > 1`) and returns `true` iff `a^d % n = 1` or there exists `r ∈ {0, 1, ..., s - 1}` with `a^(d · 2^r) % n = n - 1` (for `n > 1`, proved equivalent to `a^d ≡ 1 (mod n) ∨ ∃ r < s, a^(d·2^r) ≡ -1 (mod n)` in `sprp_iff`, [Miller/Basic.lean:101-105](REPO/lean/DetPrimality/Miller/Basic.lean#L101-L105)). That is the standard Miller–Rabin strong-probable-prime test to base `a` (without a separate `gcd` check; non-units fail `sprp` automatically for `n > 1`, [Miller/Composite.lean:24-39](REPO/lean/DetPrimality/Miller/Composite.lean#L24-L39)).

* **`Miller.millerDet`** ([Miller/Basic.lean:326-330](REPO/lean/DetPrimality/Miller/Basic.lean#L326-L330)):
  ```lean
  def millerDet (c : ℚ) (n : ℕ) : Bool :=
    if n < 2 then false
    else if n = 2 then true
    else if n % 2 = 0 then false
    else (List.range' 2 (min (millerBound c n) n - 2)).all (fun a => sprp n a)
  ```
  * **Special inputs:** returns `false` for `n = 0, 1`; `true` for `n = 2`; `false` for all even `n ≥ 4`.
  * **Odd `n ≥ 3` — exact bases tried:** `List.range' 2 k` enumerates **all integers** (not just primes) `a` with `2 ≤ a < 2 + k` (verified via `millerDet_iff_all`, [Miller/Basic.lean:336-344](REPO/lean/DetPrimality/Miller/Basic.lean#L336-L344)). With `k = min (millerBound c n) n - 2` (truncated `ℕ` subtraction), the bases tested are every integer `a` satisfying `2 ≤ a < min(millerBound c n, n)` — i.e., **from `2` (inclusive) to `min(millerBound c n, n) - 1` (inclusive)**, or the empty list if `min(millerBound c n, n) ≤ 2`.
  * **`n = 3`:** `Nat.log2 3 + 1 = 2`, `2² = 4`. For `c = 1`, `millerBound 1 3 = ⌈1.921816⌉₊ = 2`; for `c = 7/10`, `⌈1.3452712⌉₊ = 2`; for `c = 13/20`, `⌈1.2491804⌉₊ = 2`. In all three cases `min(2, 3) - 2 = 0`, so `List.range' 2 0 = []` and `millerDet c 3` returns `true` **without testing any base** (inferred from the definitions).
  * **`Nat.Prime`:** Mathlib's `Irreducible` on `ℕ` ([Data/Nat/Prime/Defs.lean:42-43](MATHLIB/Mathlib/Data/Nat/Prime/Defs.lean#L42-L43)), i.e., standard primality (`≥ 2`, only divisors `1` and `n`).

* **`Bach.R11Bound`** ([Bach/R11Defs.lean:85-87](REPO/lean/DetPrimality/Bach/R11Defs.lean#L85-L87)):
  ```lean
  def R11Bound (c : ℝ) (n : ℕ) : Prop :=
    ∀ χ : DirichletCharacter ℂ n, χ ≠ 1 →
      ∃ a : ℕ, 1 ≤ a ∧ (a : ℝ) < c * Real.log n ^ 2 ∧ χ (a : ZMod n) ≠ 1
  ```
  Here `1` is the principal (trivial) Dirichlet character mod `n` (`1` on units, `0` on non-units; [MulChar/Basic.lean:104-105,249-250](MATHLIB/Mathlib/NumberTheory/MulChar/Basic.lean#L104-L105)), and `Real.log n ^ 2` is `(ln n)²` (confirmed in [LogTwo.lean:34](REPO/lean/DetPrimality/LogTwo.lean#L34), [LLSAssembly.lean:137-138](REPO/lean/DetPrimality/Bach/LLSAssembly.lean#L137-L138)). Because `χ(a) = 0 ≠ 1` whenever `gcd(a, n) > 1`, non-units count as witnesses `a`.

* **`Bach.R12Bound`** ([Bach/R12M4Real.lean:20-23](REPO/lean/DetPrimality/Bach/R12M4Real.lean#L20-L23)):
  ```lean
  def R12Bound (c : ℝ) (n : ℕ) : Prop :=
    ∀ H : Subgroup (ZMod n)ˣ, 4 ≤ H.index →
      ∃ a : ℕ, 1 ≤ a ∧ (a : ℝ) < c * Real.log n ^ 2 ∧
        (¬ IsUnit (a : ZMod n) ∨ ∃ u : (ZMod n)ˣ, (u : ZMod n) = a ∧ u ∉ H)
  ```
  Here `H.index` is `Nat.card ((ZMod n)ˣ ⧸ H)` ([GroupTheory/Index.lean:57-58](MATHLIB/Mathlib/GroupTheory/Index.lean#L57-L58)), i.e., `[(ℤ/nℤ)ˣ : H]`. Again, any integer `a` with `gcd(a, n) > 1` satisfies the first disjunct `¬ IsUnit (a : ZMod n)`.

All eight theorems below live in `namespace DetPrimality` in [EndToEnd.lean](REPO/lean/DetPrimality/EndToEnd.lean) and take `hGRH : DirichletLZerosOnLine` (unfolded in §2).

---

### 1.1 `millerDet_correct_of_GRH` — [EndToEnd.lean:106-107](REPO/lean/DetPrimality/EndToEnd.lean#L106-L107)

```lean
theorem millerDet_correct_of_GRH (hGRH : DirichletLZerosOnLine) (n : ℕ) :
    Miller.millerDet 1 n = true ↔ n.Prime
```

* **Ordinary mathematics:** Assuming GRH (`DirichletLZerosOnLine`), for **every natural number `n ≥ 0`**: `n` is prime iff either `n = 2`, or `n ≥ 3` is odd and every integer `a` with `2 ≤ a < min(⌈(240227/500000) · (⌊log₂ n⌋ + 1)²⌉, n)` passes the strong-probable-prime test mod `n` (returning `false` for `0, 1`, and even `n ≥ 4`, and `true` vacuously for `n = 3`).
* **Range of `n`:** All `n ∈ ℕ` (`n ≥ 0`).

### 1.2 `millerDet_correct_of_GRH_70` — [EndToEnd.lean:263-264](REPO/lean/DetPrimality/EndToEnd.lean#L263-L264)

```lean
theorem millerDet_correct_of_GRH_70 (hGRH : DirichletLZerosOnLine) (n : ℕ) (hn : (10 : ℝ) ^ 11 ≤ n) :
    Miller.millerDet (7 / 10) n = true ↔ n.Prime
```

* **Ordinary mathematics:** Assuming GRH, for every integer **`n ≥ 10¹¹`**: `n` is prime iff `n` is odd and every integer `a` with `2 ≤ a < min(⌈(1681589/5000000) · (⌊log₂ n⌋ + 1)²⌉, n)` passes the strong-probable-prime test mod `n` (for `n ≥ 10¹¹`, the `min` is always the `millerBound` term; even `n ≥ 10¹¹` return `false`).
* **Range of `n`:** `n ∈ ℕ` with `n ≥ 10¹¹` (stated as `(10 : ℝ) ^ 11 ≤ n`, equivalent to `10^11 ≤ n` in `ℕ`).

### 1.3 `millerDet_correct_of_GRH_65` — [EndToEnd.lean:277-278](REPO/lean/DetPrimality/EndToEnd.lean#L277-L278)

```lean
theorem millerDet_correct_of_GRH_65 (hGRH : DirichletLZerosOnLine) (n : ℕ) (hn : (10 : ℝ) ^ 13 ≤ n) :
    Miller.millerDet (13 / 20) n = true ↔ n.Prime
```

* **Ordinary mathematics:** Assuming GRH, for every integer **`n ≥ 10¹³`**: `n` is prime iff `n` is odd and every integer `a` with `2 ≤ a < min(⌈(3122951/10000000) · (⌊log₂ n⌋ + 1)²⌉, n)` passes the strong-probable-prime test mod `n` (even `n ≥ 10¹³` return `false`).
* **Range of `n`:** `n ∈ ℕ` with `n ≥ 10¹³`.

### 1.4 `millerDetBest_correct_of_GRH` — [EndToEnd.lean:284-288](REPO/lean/DetPrimality/EndToEnd.lean#L284-L288)

```lean
def millerDetBest (n : ℕ) : Bool :=
  if n < 10 ^ 11 then Miller.millerDet 1 n else Miller.millerDet (7 / 10) n

theorem millerDetBest_correct_of_GRH (hGRH : DirichletLZerosOnLine) (n : ℕ) :
    millerDetBest n = true ↔ n.Prime
```

* **Ordinary mathematics:** Assuming GRH, for **every `n ∈ ℕ`**: the piecewise test that runs `millerDet 1 n` when `n < 10¹¹` and `millerDet (7/10) n` when `n ≥ 10¹¹` returns `true` iff `n` is prime. For `n = 0, 1, 2, 3` and even `n`, it behaves identically to `millerDet 1` below `10¹¹` (`false, false, true, true` [0 bases], `false` for even `n ≥ 4`), and identically to `millerDet (7/10)` (`false` for even `n ≥ 10¹¹`) from `10¹¹` upward.
* **Range of `n`:** All `n ∈ ℕ` (`n ≥ 0`).

### 1.5 `subgroupBound_table_of_GRH` — [EndToEnd.lean:243-249](REPO/lean/DetPrimality/EndToEnd.lean#L243-L249)

```lean
theorem subgroupBound_table_of_GRH (hGRH : DirichletLZerosOnLine) :
    (∀ n : ℕ, (10 : ℝ) ^ 10 ≤ n → Bach.R12Bound 0.75 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 10 ≤ n → Bach.R12Bound 0.72 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 11 ≤ n → Bach.R12Bound 0.7 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 11 ≤ n → Bach.R12Bound 0.68 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 12 ≤ n → Bach.R12Bound 0.66 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 13 ≤ n → Bach.R12Bound 0.65 n)
```

* **Ordinary mathematics:** Assuming GRH, for each of the six pairs `(c, N₀) ∈ {(0.75, 10¹⁰), (0.72, 10¹⁰), (0.7, 10¹¹), (0.68, 10¹¹), (0.66, 10¹²), (0.65, 10¹³)}`, for every integer `n ≥ N₀` (prime or composite) and every subgroup `H ≤ (ℤ/nℤ)ˣ` of index `[(ℤ/nℤ)ˣ : H] ≥ 4`, there exists an integer `a` with `1 ≤ a < c · (ln n)²` such that either `gcd(a, n) > 1` or `(a mod n) ∈ (ℤ/nℤ)ˣ \ H`. (Since `1 ∈ H` and `gcd(1, n) = 1`, necessarily `a ≥ 2`; inferred.)
* **Range of `n`:** Respectively `n ≥ 10¹⁰, 10¹⁰, 10¹¹, 10¹¹, 10¹², 10¹³`.

### 1.6 `subgroupBound_eventually_of_GRH` — [EndToEnd.lean:254-257](REPO/lean/DetPrimality/EndToEnd.lean#L254-L257)

```lean
theorem subgroupBound_eventually_of_GRH (hGRH : DirichletLZerosOnLine) :
    ∀ c : ℝ, 0.6417 < c → ∃ N₀ : ℕ, ∀ n : ℕ, N₀ ≤ n → ∀ H : Subgroup (ZMod n)ˣ, 4 ≤ H.index →
      ∃ a : ℕ, 1 ≤ a ∧ (a : ℝ) < c * Real.log n ^ 2 ∧
        (¬ IsUnit (a : ZMod n) ∨ ∃ u : (ZMod n)ˣ, (u : ZMod n) = a ∧ u ∉ H)
```

* **Ordinary mathematics:** Assuming GRH, for every real `c > 0.6417` there exists an integer `N₀` such that for every `n ≥ N₀` and every subgroup `H ≤ (ℤ/nℤ)ˣ` of index `≥ 4`, there exists an integer `a` with `1 ≤ a < c · (ln n)²` that either is not coprime to `n` or represents a unit of `(ℤ/nℤ)ˣ` outside `H`.
* **Range of `n`:** All `n ≥ N₀` for an unexplicit existential `N₀` (in the proof [Bach/R12M4.lean:177](REPO/lean/DetPrimality/Bach/R12M4.lean#L177), `N₀ = ⌈exp(10⁸ / 0.80106)⌉`, independent of `c`).

### 1.7 `charBound_table_of_GRH` — [EndToEnd.lean:226-231](REPO/lean/DetPrimality/EndToEnd.lean#L226-L231)

```lean
theorem charBound_table_of_GRH (hGRH : DirichletLZerosOnLine) :
    (∀ n : ℕ, (10 : ℝ) ^ 9 ≤ n → Bach.R11Bound 0.95 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 10 ≤ n → Bach.R11Bound 0.9 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 11 ≤ n → Bach.R11Bound 0.85 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 13 ≤ n → Bach.R11Bound 0.8 n) ∧
    (∀ n : ℕ, (10 : ℝ) ^ 14 ≤ n → Bach.R11Bound 0.78 n)
```

* **Ordinary mathematics:** Assuming GRH, for each of the five pairs `(c, N₀) ∈ {(0.95, 10⁹), (0.9, 10¹⁰), (0.85, 10¹¹), (0.8, 10¹³), (0.78, 10¹⁴)}`, for every integer `n ≥ N₀` and every non-principal complex Dirichlet character `χ` mod `n`, there exists an integer `a` with `1 ≤ a < c · (ln n)²` such that `χ(a) ≠ 1` (either `gcd(a, n) > 1` so `χ(a) = 0`, or `gcd(a, n) = 1` and `χ(a) ≠ 1`; necessarily `a ≥ 2`).
* **Range of `n`:** Respectively `n ≥ 10⁹, 10¹⁰, 10¹¹, 10¹³, 10¹⁴`.

### 1.8 `charBound_eventually_of_GRH` — [EndToEnd.lean:237-238](REPO/lean/DetPrimality/EndToEnd.lean#L237-L238)

```lean
theorem charBound_eventually_of_GRH (hGRH : DirichletLZerosOnLine) :
    ∀ c : ℝ, 0.7772 < c → ∃ N₀ : ℕ, ∀ n : ℕ, N₀ ≤ n → Bach.R11Bound c n
```

* **Ordinary mathematics:** Assuming GRH, for every real `c > 0.7772` there exists `N₀ ∈ ℕ` such that for every `n ≥ N₀` and every non-principal Dirichlet character `χ` mod `n`, there exists an integer `a` with `1 ≤ a < c · (ln n)²` and `χ(a) ≠ 1` (with non-units counting).
* **Range of `n`:** All `n ≥ N₀` for an unexplicit existential `N₀` (in the proof [Bach/R11Asm.lean:284](REPO/lean/DetPrimality/Bach/R11Asm.lean#L284), `N₀ = ⌈exp(10⁸ / 0.88158)⌉`, independent of `c`).

---

## 2. The hypothesis `DirichletLZerosOnLine`

* **Exact definition:** Read verbatim in [lean/Statements.lean:10-12](REPO/lean/Statements.lean#L10-L12) (root namespace; re-exported via `import Statements` in [GRHStatements.lean:1](REPO/lean/DetPrimality/GRHStatements.lean#L1)):
  ```lean
  def DirichletLZerosOnLine : Prop :=
    ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
      0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
  ```
* **Which L-function:** It speaks of **Mathlib's** `DirichletCharacter.LFunction` ([NumberTheory/LSeries/DirichletContinuation.lean:61](MATHLIB/Mathlib/NumberTheory/LSeries/DirichletContinuation.lean#L61)), defined as `ZMod.LFunction χ s := N ^ (-s) * ∑ j : ZMod N, χ j * hurwitzZeta (toAddCircle j) s` ([NumberTheory/LSeries/ZMod.lean:83-84](MATHLIB/Mathlib/NumberTheory/LSeries/ZMod.lean#L83-L84)) for `χ : DirichletCharacter ℂ N` (`MulChar (ZMod N) ℂ`, [DirichletCharacter/Basic.lean:40](MATHLIB/Mathlib/NumberTheory/DirichletCharacter/Basic.lean#L40)). It agrees with the Dirichlet series for `Re s > 1` (`LFunction_eq_LSeries`, line 75) and equals `riemannZeta` when `N = 1` (`LFunction_modOne_eq`, line 67). Nothing in `REPO` redefines or shadows `DirichletCharacter`, `LFunction`, or `DirichletLZerosOnLine` (checked by `grep` across all `.lean` files in `lean/` and `grh-bridge/`). Quantifying over all (including imprimitive and trivial) characters mod `N ≥ 1` includes RH for `ζ` (`N = 1`) and does not introduce off-line zeros in `0 < Re s < 1`, because the extra Euler factors `1 - χ*(p)p^{-s}` vanish only on `Re s = 0` (inferred mathematically).
* **Comparison with the prompt's proposition / joining with the November 2026 archive:**
  * Textually, [lean/Statements.lean:10-12](REPO/lean/Statements.lean#L10-L12) is **character-for-character identical** to the proposition quoted in the prompt.
  * **Joining:** If the external archive proves `LFunction_eq_zero_re : DirichletLZerosOnLine` with that exact definition against the same Lean (`v4.33.1`, [lean-toolchain:1](REPO/lean/lean-toolchain#L1)) and Mathlib commit (`0df444a360eaa60ab8c11dca51a86af692955474`, [lakefile.toml:11](REPO/lean/lakefile.toml#L11)), **no mathematical glue is needed**: applying `DetPrimality.millerDet_correct_of_GRH LFunction_eq_zero_re` directly (as in [grh-bridge/GRHBridge.lean:15](REPO/grh-bridge/GRHBridge.lean#L15)) works directly. At the build level, [bin/check_bridge.sh:12-17](REPO/bin/check_bridge.sh#L12-L17) puts both projects' prebuilt `.olean` directories on `LEAN_PATH` (archive first), which requires `Statements` to have matching compiled interfaces (byte-identical `Statements.lean` and identical toolchain/Mathlib).
  * **Cannot settle by reading:** I did **not** read the external archive (`CocoSgt/riemann-hypothesis-lean`), so I cannot verify from these files that its `src/Statements.lean` matches, that `LFunction_eq_zero_re` has that type, or what axioms it uses.

---

## 3. Ways the formal statements are weaker than, or differ from, the plain gloss

1. **No hidden primality oracle in `millerDet`, but hardcoded parity/small-`n` guards and vacuous `n = 3`:**
   * `millerDet` ([Miller/Basic.lean:326-330](REPO/lean/DetPrimality/Miller/Basic.lean#L326-L330)) does **not** call `Nat.Prime`, a primality table, or trial division beyond `n < 2`, `n = 2`, and `n % 2 = 0`.
   * For `n = 3` (with `c = 1, 7/10, 13/20`), `min(millerBound c 3, 3) - 2 = 0` by truncated `ℕ` subtraction, so the base list is empty and `millerDet` returns `true` vacuously without running `sprp` (inferred from [Miller/Basic.lean:322,330](REPO/lean/DetPrimality/Miller/Basic.lean#L322-L330)).
   * The `< 3000` lookup/trial-division check (`llsElem_table`, [Miller/LLSSmall.lean:96-130](REPO/lean/DetPrimality/Miller/LLSSmall.lean#L96-L130)) is only in the **proof** of `millerDet_correct_of_GRH`, not inside `millerDet` itself.

2. **`millerBound c n` strictly overshoots `c · (ln n)²` (statement is slightly weaker than testing `< c (ln n)²`):**
   * Because `millerBound c n = ⌈c · 0.480454 · (⌊log₂ n⌋ + 1)²⌉` dominates `c · (ln n)²`, `millerDet c n` tests **more** bases than `c · (ln n)²`. Thus `millerDet c n = true ↔ n.Prime` does not formally assert that bases `< c (ln n)²` alone suffice (that stronger analytic claim is instead in `bachBoundComposite_one_ge_3000_of_GRH` and `subgroupBound_table_of_GRH`, which use `Real.log n ^ 2` directly).
   * Besides the tiny `+2.05 × 10⁻⁶` excess of `0.480454` over `(ln 2)²` and `< 1` from `⌈·⌉₊`, the bit-length rounding `⌊log₂ n⌋ + 1` adds up to `~2 c (ln 2) ln n` bases (inferred numerically). Concrete examples:
     * At `n = 3001` (`(ln n)² ≈ 64.11`), `millerBound 1 3001 = 70`, testing `2..69` (`≈ 1.08 (ln n)²`).
     * At `n = 10¹¹` (`0.7 (ln n)² ≈ 449.1`), `millerBound (7/10) (10¹¹) = 461`, testing `2..460` (`≈ 0.717 (ln n)²`).
     * At `n = 2³⁷ + 1` (`0.7 (ln n)² ≈ 460.4`), `millerBound (7/10) (2³⁷ + 1) = 486`, testing `2..485` (`≈ 0.737 (ln n)²`).

3. **All integer bases, not prime bases:** `millerDet` loops over every integer `2 ≤ a < min(millerBound c n, n)`, not just prime bases. Likewise, `R11Bound` and `R12Bound` assert existence of a natural number `a`, not a prime `a` (though the minimal witness is automatically prime; inferred).

4. **Restricted ranges and piecewise test:**
   * `millerDet_correct_of_GRH_70` covers only `n ≥ 10¹¹`, and `_65` only `n ≥ 10¹³` (neither covers smaller `n`).
   * `millerDetBest` is not a single-constant test; it switches from `c = 1` to `c = 7/10` at `10¹¹` ([EndToEnd.lean:284-285](REPO/lean/DetPrimality/EndToEnd.lean#L284-L285)).

5. **Non-unit witnesses and subgroup index in the character/subgroup theorems:**
   * Both `R11Bound` (`charBound_*`) and `R12Bound` (`subgroupBound_*`) allow a non-unit `a` (`gcd(a, n) > 1`, where `χ(a) = 0 ≠ 1`). For composite `n` having a prime factor `< c (ln n)²`, those statements hold trivially via that factor and do **not** give a coprime character non-residue (Bach's Theorem 2 form, not Theorem 3's coprime-unit form; for prime `n` large enough that `c (ln n)² < n`, every witness is automatically a unit).
   * `subgroupBound_table_of_GRH` and `subgroupBound_eventually_of_GRH` apply only to subgroups of **index `≥ 4`**, not all proper subgroups (so they do not cover index-2 subgroups like quadratic residues).
   * `charBound_eventually_of_GRH` and `subgroupBound_eventually_of_GRH` leave `N₀` unexplicit in the statement (in the proofs it is `⌈exp(10⁸/0.88158)⌉₊` and `⌈exp(10⁸/0.80106)⌉₊`).

6. **No running-time claim in these statements:** None of the eight theorems states a time bound. (`sprp` in [Miller/Basic.lean:84-87](REPO/lean/DetPrimality/Miller/Basic.lean#L84-L87) even recomputes `powMod a (d * 2^r) n` from scratch for each `r < s`, rather than squaring; separate files in `Complexity/` prove bounds only for bit-level variants equivalent to `millerDet 1`, not `_70`, `_65`, or `millerDetBest`.)

7. **Name shadowing, notations, instances, `variable`/section hypotheses, `ℕ` arithmetic:**
   * **Shadowing:** `grep` across all `.lean` files in `lean/` and `grh-bridge/` found no redefinition or shadowing of `Nat.Prime`, `DirichletCharacter`, `LFunction`, `RiemannHypothesis`, `ZMod`, `Subgroup`, or `Nat.log2`.
   * **Notations / instances / options:** `grep` across all `.lean` files found **zero** `instance` declarations (or `@[instance]` attributes), **zero** global/scoped `notation`/`infix`/`prefix`/`postfix`/`macro`/`syntax`/`elab`/`run_cmd`. Only `local notation` exists in proof files (`Λ` for `vonMangoldt`, `χ₁` for `(1 : DirichletCharacter ℂ 1)`, `γ` for `eulerMascheroniConstant`, `lg` for `log ∘ Gamma`). Only four `set_option` keys appear anywhere: `maxHeartbeats`, `maxRecDepth`, `exponentiation.threshold`, `linter.unusedSectionVars`.
   * **Hidden hypotheses:** `autoImplicit = false` is set in [lakefile.toml:5](REPO/lean/lakefile.toml#L5). None of `Statements.lean`, `EndToEnd.lean`, `Miller/*`, `R11Defs.lean`, `R12M4Real.lean`, or `GRHBridge.lean` has any `variable` or `section` block wrapping the eight theorems or their definitions (checked by reading and `grep`).
   * **`ℕ` arithmetic:** Truncated subtraction occurs in `min (millerBound c n) n - 2` (harmlessly vacuously true for `n = 3`, see #1) and in `n - 1` inside `sprp` (never reached for `n < 3` via `millerDet`, since `n < 2` and `n = 2` exit first). `powMod` and `oddDecomp` are proved exact against `a^e % n` and `2^s d = m` ([Miller/Basic.lean:31,54](REPO/lean/DetPrimality/Miller/Basic.lean#L31)).

8. **Reachability of the four `sorry`s in `Bach/Blueprint.lean`:**
   * `grep` across all `.lean` files in `lean/` and `grh-bridge/` confirmed that the **only** `sorry`s anywhere in the repository are the four in [Bach/Blueprint.lean:51,62,76,85](REPO/lean/DetPrimality/Bach/Blueprint.lean#L51-L85) (`summable_zeroOrd_div_normSq`, `re_logDeriv_eq_tsum`, `explicit_formula_bound`, `tsum_vonMangoldt_term_two_le`), and there are **zero** occurrences of `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `sorryAx`, `ofReduceBool`, `trustCompiler`, `lcProof`, or `csimp` in code.
   * Reading all 605 lines of [Bach/Blueprint.lean](REPO/lean/DetPrimality/Bach/Blueprint.lean), the declarations tainted by those four `sorry`s are `norm_logDeriv_LFunction_two_le`, `summable_zeroSum`, `zeroSum_le`, `norm_smoothPsi_le`, `bachBoundChar_of_GRH`, and `grh_implies_bach`. Grepping all `.lean` files outside `Blueprint.lean` and `Audit.lean` for those 10 names (plus `blueprintInputs`) found **only** `blueprintInputs` in [Bach/Assembly.lean:56-60](REPO/lean/DetPrimality/Bach/Assembly.lean#L56-L60), which is unused outside `Audit.lean`. Therefore **none of the eight theorems (including `millerDet_correct_of_GRH`) reaches any `sorry` in `Blueprint.lean`** (inferred from source inspection; cannot verify with Lean's `#print axioms` without running `lean`).

9. **Uses of `decide`, `decide +kernel`, and `native_decide`:**
   * **`native_decide`:** **None** anywhere in `lean/` or `grh-bridge/` (checked by `grep`).
   * **`decide` / `decide +kernel` in the proof cones of the eight theorems** (note: `decide +kernel` reduces inside Lean's kernel without adding compiler axioms, unlike `native_decide`):
     * **Small-`n` primality table (`millerDet_correct_of_GRH` and `millerDetBest_correct_of_GRH`):** [Miller/LLSSmall.lean:122-124](REPO/lean/DetPrimality/Miller/LLSSmall.lean#L122-L124) uses `decide +kernel` to verify `(List.range 3000).all (fun n => llsElem_millerDet n == llsElem_primeB n) = true`, checking that a structurally-recursive mirror of `millerDet 1 n` agrees with trial division up to `54` for all `0 ≤ n < 3000`.
     * **Finite group/arithmetic facts in Layer 3 (`millerDet_correct_of_GRH_70`, `_65`, `millerDetBest`):** [Miller/LiarIndex.lean:63,65,67,269](REPO/lean/DetPrimality/Miller/LiarIndex.lean#L63-L67) checks `4 * 7 = 1` in `ZMod 27` (`decide`), `4^9 = 1` and `4^3 ≠ 1` in `(ZMod 27)ˣ` (`decide +kernel`), and `1, 2, 3 ∣ 6` (`decide`).
     * **Analytic numerical certificates (`millerDet_correct_of_GRH`):** [Bach/LLSZetaConst.lean:109](REPO/lean/DetPrimality/Bach/LLSZetaConst.lean#L109) checks `harmonic 1024 ≤ 750918 / 100000` (`decide +kernel`); [Bach/SharpZeroSum.lean:268,270](REPO/lean/DetPrimality/Bach/SharpZeroSum.lean#L268-L270) (used via `szs_gamma_gt`, `szs_log_pi_gt` in `LLSGain`, `LLSAssembly`, `LLSZetaConst`) checks `750819 / 100000 ≤ harmonic 1023` and `2^845 · 10000^512 ≤ 31415^512` (`decide +kernel`).
     * **Analytic numerical certificates (Rounds 11–12: `charBound_*`, `subgroupBound_*`, `_70`, `_65`, `millerDetBest`):**
       * [Bach/R11Asm.lean:137-294](REPO/lean/DetPrimality/Bach/R11Asm.lean#L137-L294) and [Bach/R12M4.lean:48-187](REPO/lean/DetPrimality/Bach/R12M4.lean#L48-L187): `decide +kernel` checks integer power inequalities `A^400 · (10^10)^p ≤ 27182818283^p · 100^400` certifying `ln((A/100)^4) ≤ p/100`.
       * [Bach/R11ZeroSumNum.lean:101,115,247-262](REPO/lean/DetPrimality/Bach/R11ZeroSumNum.lean#L101-L115) and [Bach/R11ChiF.lean:379-394](REPO/lean/DetPrimality/Bach/R11ChiF.lean#L379-L394): `decide +kernel` verifies a 255-entry integer table of `⌊2²⁰ log₂ n⌋` and 9 integer partial-sum bounds over `n < 256` (bounding `∑ n^{-3/2} (ln n)^k`).
       * [Bach/R11ZeroSumGamma.lean:205-216](REPO/lean/DetPrimality/Bach/R11ZeroSumGamma.lean#L205-L216), [Bach/R11ZetaXNum.lean:135](REPO/lean/DetPrimality/Bach/R11ZetaXNum.lean#L135), [Bach/R11ChiBound.lean:104](REPO/lean/DetPrimality/Bach/R11ChiBound.lean#L104): `decide +kernel` checks finite rational partial sums (digamma/trigamma at `3/4, 5/4`) and two integer power bounds for `ln π`; [Bach/R11AsmCore.lean:127](REPO/lean/DetPrimality/Bach/R11AsmCore.lean#L127) and [R11ChiBound.lean:67,363,365](REPO/lean/DetPrimality/Bach/R11ChiBound.lean#L67) use `decide` for `Nat.choose 3 1 = 3` and parity of `2, 3, 4`.
       * (Modules outside these 8 theorems—e.g. `ConstPsiOneGrid*`, `CompositeReduction`, `Barrier/dual*`, `TonelliShanks/LLSSqrt`—also use `decide +kernel`, e.g. for lcm-product and dual-certificate grids.)

---

## 4. Discrepancies in `README.md` and `STATUS.md`

### Claims in `README.md` exceeding or differing from the Lean statements read

1. **Unconditional counterparts claimed but absent from `GRHBridge.lean`:** [README.md:6-11,20-22](REPO/README.md#L6-L22) states that *"Every theorem below is proved in Lean: ... unconditionally, by plugging in the GRH proof of the Alpöge archive [Alp26], in `grh-bridge/GRHBridge.lean`"*. In [grh-bridge/GRHBridge.lean](REPO/grh-bridge/GRHBridge.lean), there are **no** unconditional counterparts for `subgroupBound_table_of_GRH`, `millerDet_correct_of_GRH_66`, `millerDet_correct_of_GRH_65` (all mentioned in Row 5, [README.md:44](REPO/README.md#L44)), or `Bach.llsPrime_bachBound_one_all_of_GRH` (Row 3, though Row 3 marks `—`). Also, the unconditional claims depend on an external unbundled archive ([README.md:84-100](REPO/README.md#L84-L100)), which cannot be verified from this repo.
2. **Audit coverage overclaimed:** [README.md:13,132](REPO/README.md#L13) says `#print axioms` reports only the standard three for every listed theorem and `Audit.lean` has `#print axioms` for all composed theorems. [Audit.lean](REPO/lean/DetPrimality/Audit.lean) omits `millerDet_correct_of_GRH_66`, `neh_barrier` (printed inside `Nehari.lean:233` instead), and all `Complexity/` theorems.
3. **"Least character non-residue" prose omits non-unit witnesses:** [README.md:5,47-49](REPO/README.md#L47-L49) describes `R11Bound` as a character non-residue bound without noting in prose that non-units (`χ(a) = 0 ≠ 1`) satisfy `R11Bound` for composite `n` (though [README.md:26-28](REPO/README.md#L26-L28) quotes `R11Bound` verbatim).
4. **Barrier meta-claims exceed what Lean proves:** [README.md:50-51](REPO/README.md#L50-L51) states *"so the method cannot prove any constant below 0.760748 ... With 9: the limit is in `[0.760748, 0.760753]`"* and *"kernels with all support in the counted range give `c ≥ 1`"*. In [Barrier/dual2_Main.lean:76-102](REPO/lean/DetPrimality/Barrier/dual2_Main.lean#L76-L102) and [Barrier/Nehari.lean:183-186](REPO/lean/DetPrimality/Barrier/Nehari.lean#L183-L186), Lean proves only the analytic Fourier/Laplace inequalities (`dual2_EP1_le`, `neh_barrier`) and `0.760748 ≤ (1.146514²)⁻¹` (`by norm_num`); the link from those functionals to what the CMQR/explicit-formula proof method can prove is informal commentary, not formalized.
5. **Minor prose omissions/slips in `README.md`:**
   * [README.md:79-80](REPO/README.md#L79-L80) lists two uncharged items in the complexity model (base budget, `n → bits`), omitting the third uncharged item documented in [Complexity/cx_Main.lean:24-25](REPO/lean/DetPrimality/Complexity/cx_Main.lean#L24-L25) and [STATUS.md:470](REPO/STATUS.md#L470): **unary loop counters**.
   * [README.md:104-105](REPO/README.md#L104-L105) writes *"If `n` is composite, the strong liars lie in a proper subgroup ... (of index ≥ 4 for `n ≠ 9`)"*, dropping the hypothesis that `n` is **odd** (present in Row 4, line 38, and in [LiarIndex.lean:218](REPO/lean/DetPrimality/Miller/LiarIndex.lean#L218)).
   * [README.md:44](REPO/README.md#L44) says *"constant 0.7 for `n ≥ 10¹¹`"* without quoting `millerBound` or noting the bit-length overshoot above `0.7 (ln n)²` (Row 1 does say *"about `(ln n)²`"*).
6. **Where `README.md` claims *less* than the Lean statements:**
   * Row 3 ([README.md:37](REPO/README.md#L37)) prose says `a ≤ (ln n)²`, whereas the Lean statement right beside it proves strict `a < Real.log n ^ 2`.
   * Row 5 ([README.md:44](REPO/README.md#L44)) mentions `subgroupBound_table_of_GRH` without listing its three other proved rows `(0.75, 10¹⁰)`, `(0.72, 10¹⁰)`, `(0.68, 10¹¹)`. Also `Bach/R11Asm.lean:275` proves `(0.79, 10¹³)` (not exposed in `charBound_table_of_GRH` or `README.md`).

### Claims in `STATUS.md` exceeding, contradicting, or lagging behind the Lean code

1. **Outdated `millerBound` and `nonResidueBound` formulas never updated:** [STATUS.md:73,140,143](REPO/STATUS.md#L73) prints `def millerBound (c : ℚ) (n : ℕ) : ℕ := ⌈c⌉₊ * (Nat.log2 n + 1) ^ 2` and `nonResidueBound c p = ⌈c⌉·(size p)²`. Nowhere in `STATUS.md` is the later switch to `LogTwo.lean` / `log2SqUpper = 480454/1000000` recorded (`grep` found zero hits). That Round-1 formula would collapse `c = 7/10` and `13/20` to `⌈c⌉₊ = 1` (off by `1/ln² 2 ≈ 2.081`), contradicting the actual code in [Miller/Basic.lean:322](REPO/lean/DetPrimality/Miller/Basic.lean#L322) and [TonelliShanks/Basic.lean:145](REPO/lean/DetPrimality/TonelliShanks/Basic.lean#L145). (More generally, `STATUS.md` is an append-only log, so lines 1–460 contain earlier round states—`c = 1024`, sorries in `EndToEnd`, missing complexity—superseded by later entries.)
2. **Bridge theorems claimed in Rounds 11–12 that are missing from `GRHBridge.lean`:** [STATUS.md:489-496](REPO/STATUS.md#L489-L496) lists `subgroupBound_table_of_GRH`, `millerDet_correct_of_GRH_66`, and `_65` under *"Under GRH (`EndToEnd.lean`), unconditional via `grh-bridge/GRHBridge.lean`"* and says *"axioms standard for all (and for the bridge versions)"*, but [grh-bridge/GRHBridge.lean](REPO/grh-bridge/GRHBridge.lean) omits all three (and `Audit.lean` omits `_66`).
3. **Overstated formalization of the framework limit:** [STATUS.md:518,526](REPO/STATUS.md#L518-L526) writes *"Hence, in Lean: `0.760748 ≤ framework limit < 0.760753`"*. As noted above, "framework limit" is not formalized in Lean.
4. **Minor omissions:** [STATUS.md:490](REPO/STATUS.md#L490) omits `1 ≤ a` in its prose summary of `charBound_table_of_GRH` (essential because `χ(0) = 0 ≠ 1`; present in Lean), and [STATUS.md:505-506](REPO/STATUS.md#L505-L506) praises `kx_millerDet_bit_cost_karatsuba_real` as *"honest bit-step cost model, μ precomputation charged"* without repeating Round 9's caveat that `kx_millerDetK` ([kx_Main.lean:142-146](REPO/lean/DetPrimality/Complexity/kx_Main.lean#L142-L146)) still leaves `millerBound 1 n - 2`, `cx_bits n`, and unary loop counters uncharged.

---

## 5. What was not read / cannot be settled by reading

* **Not read (except via whole-tree `grep` scans for `sorry`, `admit`, `axiom`, `native_decide`, `decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `instance`, `notation`, `set_option`, and name shadowing):** the proof bodies of the deeper analytic modules in `lean/DetPrimality/Bach/` (`Growth`, `ZeroCount`, `Hadamard*`, `Explicit*`, `LLSZeta*` outside `LLSZetaConst:90-135`, `LLSPerron*`, `LLSGain*`, `R11ZeroSum*`/`R11ZetaX*`/`R11Chi*` outside the inspected certificate sections, `R12M4Char`, `R12M4Core`, `R13*`, `R14*` outside `R14Asm:1-100`, `Assembly`, `Constant*`, `Const*`, `SharpZeroSum`, `SharpExplicit`, `ZeroSumGain`, `Numerics`); `Characters/Bridge.lean` and `Notes.md`; `Complexity/cx_Bits.lean`, `cx_MillerBits.lean`, `kx_Barrett.lean`, `kx_Karatsuba.lean`; `Barrier/dual_*.lean` and `dual2_Run*`/`dual2_Data`; `research/`, `blueprint/`, `NOTES.md`, `bin/check.sh`.
* **Not read / external:** the November 2026 Alpöge GRH archive (`CocoSgt/riemann-hypothesis-lean`) and Lean 4 core source (`Init.Data.Nat.Log2`, `Init.Data.List`).
* **Cannot be settled by reading alone:** whether the project compiles cleanly under Lean `v4.33.1`, what `#print axioms` actually outputs, whether `leanchecker` passes, and whether the external archive actually proves `LFunction_eq_zero_re : DirichletLZerosOnLine` with standard axioms.
* **Factoring / discrete-log scope check:** No `.lean` files in `lean/` or `grh-bridge/` concerned integer factoring or discrete-logarithm methods, so none had to be skipped on that basis.
