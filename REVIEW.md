# Review packet: Miller's primality test under GRH, and what the Lean results add

**Where this stands (2026-12-18).** A study, not a new result. This file is for someone who wants to check it: every claim with its exact statement, what each one assumes, who has checked it and how, and links to the papers and sources. The long account is `STUDY.md`; the sources, with how far each was read, are in `SOURCES.md`. On 17 December the study was rebased onto the current `main` of the private repository it was written in and every check was run again, the Python ones on gembox (the 27 GB shared Linux machine the study was written on) and the Lean ones from a fresh download on rented machines, with wider checks added. Nothing changed in the Python results, and the Lean build of 16 December gave the same output, with its three exports byte for byte the same. The two things the earlier versions took wholly from others were checked here: that the published proof of GRH passes an independent checker (section 4.6), and that the test's Lean theorems follow from it with no hypothesis (section 4.7). The second was checked for two projects, each by Lean itself with the whole proof loaded and by an independent checker on all of the proof under the test's theorems. What was stopped or did not finish is in section 4.8.

`ln` and `log` are the natural logarithm. "GRH" below means: every zero of the Riemann zeta function and of every Dirichlet L-function with `0 < Re s < 1` has `Re s = 1/2`.

## 1. The claims, in one list

| # | claim | kind | status |
|---|---|---|---|
| C1 | The test of section 2.1 with the limit `(ln n)²` on prime bases is correct for every odd `n > 3` if GRH holds. | mathematics, on paper | A short derivation (section 2.3) from two refereed theorems, written out in `STUDY.md`. The same derivation is in the paper draft of `mizar/PseudoPrimeLean`, which had it first. Not new. |
| C2 | The same with the limit `2 (ln n)²`. | mathematics, on paper | Bach 1990, Theorem 2, plus the remark that prime bases suffice. Textbook. |
| C3 | A Lean program that tries every integer base below about `(ln n)²` decides primality if GRH for Dirichlet L-functions holds; likewise `0.7 (ln n)²` for `n ≥ 10¹¹`. | Lean, third party (`Deterministic-Primality-GRH`) | Built and checked here on 16 December, and again on 17 December from a fresh download: the same output and byte-identical exports. Three kernels accept it, and it holds on a Mathlib compiled from source. Sections 4.3 to 4.5. |
| C4 | The same two statements with no hypothesis, by plugging in the Lean proof of GRH released on 20 November 2026. | Lean, third party | Checked here three ways (section 4.7). Lean itself, with the whole proof loaded, compiles the twelve theorems that plug it in and reports only the three standard axioms. con-leche accepts the three of them that state the test, together with three restatements of mine and all of the proof they rest on, 1,470,270 declarations. And in two halves: Lean's kernel and nanoda accept those theorems from one assumed statement, and con-leche accepts them once Sutherland's published export of the proof is put in that statement's place, which it does only if the export proves it. |
| C5 | A second, independent Lean statement of the unconditional test (`amrehan/grh-miller`, limit about `2 (ln n)²`). | Lean, third party | Built here inside the proof's tree, on a rented machine and on gembox; Lean's kernel replays 14 of its 15 modules. Checked here as C4 was (section 4.7). Lean itself, with the whole proof loaded, compiles its ten unconditional theorems and reports only the three standard axioms. con-leche accepts two of them, `millerPrime_iff` and `exists_miller_witness_lt`, together with all of the proof they rest on, 1,469,295 declarations. From one assumed statement, Lean's kernel and nanoda accept all ten; con-leche's compare run of that file against Sutherland's export was killed for memory, so that route stops one step short (section 4.8). |
| C6 | The Lean proof of GRH itself is accepted by Lean's kernel and by independent kernels. | Lean, third party | One independent checker, con-leche, run here on Sutherland's published export: accepted (section 4.6). Lean's own kernel and the other kernels on it are taken from Sutherland's and Rubinstein's records (section 6.3). |
| C7 | The Python implementation gives the right verdict on everything it was tested on, and the timings at 64, 256, 1024 and 4096 bits. | software, this study | Tests and measurements re-run on 17 December: no verdict or count changed. Section 4.2. |
| C8 | The limit `max(2, 0.27006127589021 (ln n)²)` on prime bases (`mizar/PseudoPrimeLean`). | Lean, third party | Not built or checked by me. Implemented here only to be counted and timed. |

Nothing in C1 to C8 is a result of this study. What the study adds is the derivation written out for a reader, an implementation with tests and timings, the reading of the Lean statements, and the builds and checks in section 4.

## 2. Statements

### 2.1 The test

```
is_prime(n):                         n odd, n > 3
    write n - 1 = 2^s * d with d odd
    for each prime a <= B(n):
        x = a^d mod n
        if x is 1 or n - 1: next a
        repeat s - 1 times:
            x = x^2 mod n
            if x is n - 1: next a
        return COMPOSITE             a is a witness; this needs no hypothesis
    return PRIME                     correct if GRH holds
```

Three limits `B(n)` are implemented in `miller_grh.py`:

| rule | `B(n)` | bases at 64 / 256 / 1024 / 4096 bits (the four primes timed) |
|---|---|---|
| `lls` | `(ln n)²` | 297 / 3,388 / 41,816 / 543,589 |
| `bach` | `2 (ln n)²`, and `a < n` | 546 / 6,316 / 79,060 / 1,038,400 |
| `claimed` | `max(2, 0.27006127589021 (ln n)²)` | 99 / 1,060 / 12,669 / 161,109 |

A COMPOSITE verdict is unconditional and comes with its witness. Only a PRIME verdict uses a hypothesis.

### 2.2 The theorems it rests on, as their papers state them

Text in italics is quoted from the paper. The rest is my restatement in the paper's notation.

- **Lenstra 1979, Theorem 2** (no hypothesis). If `n ≠ 4` and `a^(n−1) ≡ 1 mod n` for every prime `a < (log n)²`, then `n` is squarefree.
- **Lenstra 1979, Theorem 3** (no hypothesis). For an odd prime `p` there is a prime `a < 4 (log p)²` with `a^(p−1) ≢ 1 mod p²`. Its proof begins *"By [1], we may assume that p > 3·10⁹"*, where [1] is a table of Brillhart, Tonascia and Weinberger (1971).
- **Bach 1990, Theorem 2** (ERH), p. 372. *Let G be a nontrivial subgroup of Z/(m)\* such that n ∈ G for all positive n < x. Then x < 2 (log m)².* "Nontrivial" means proper.
- **Lamzouri, Li and Soundararajan 2015, Theorem 1.1** (GRH). Let `q ≥ 3000` and let `H` be a proper subgroup of `(Z/qZ)*`. Part (2): *Suppose q is not divisible by any prime below (log q)². Then there is a prime ℓ ≤ (log q)² with ℓ not lying in the subgroup H.*

### 2.3 The derived statement, C1

**Claim.** Assume the Riemann hypothesis for zeta and for the L-functions of the real characters `(· / m)`, where `m ≡ 1 mod 4` is a prime or a product of two distinct primes. Let `n > 3` be odd. Then `n` is prime if and only if every prime `a ≤ (ln n)²` passes the strong test of section 2.1.

**Proof, in four steps** (in full in `STUDY.md`, "Why it is correct"). Suppose `n` is composite and every such `a` passes.

1. None of those primes divides `n`: a base that divides `n` fails.
2. `n` is squarefree, by Lenstra's Theorem 2, since passing implies `a^(n−1) ≡ 1 mod n`.
3. So `n` has two distinct prime factors `p`, `q`. Let `2^v`, `2^w` be the exact powers of 2 in `p − 1`, `q − 1`, with `v ≤ w`. An elementary lemma (below) says every base that passes has `(a/q) = +1` if `v < w` and `(a/p)(a/q) = +1` if `v = w`. Let `H` be the set of residues modulo `n` where that symbol is `+1`. It is a proper subgroup, and it contains every prime `a ≤ (ln n)²`.
4. For `n ≥ 3000`, that contradicts LLS Theorem 1.1(2) with `q = n`, whose condition on small prime factors is step 1. For `n < 3000`, a composite `n ≥ 9` has a prime factor at most `√n < (ln n)²`, which step 1 rules out.

**The elementary lemma** (no hypothesis; proved in `STUDY.md`, checked by brute force for every odd composite below 6000 in `test_miller_grh.py`, section 4). Let `n` be odd and composite, and call `a` a liar if it passes. (a) If `p` is prime and `p² | n`, every `a` with `a^(n−1) ≡ 1 mod n` has `a^(p−1) ≡ 1 mod p²`. (b) If `p ≠ q` are primes dividing `n`, with `v ≤ w` as above, every liar has `(a/q) = +1` if `v < w` and `(a/p)(a/q) = +1` if `v = w`.

**Why prime bases are enough.** The least positive integer outside a proper subgroup `H`, counting integers that share a factor with `n` as outside, is prime, since a product of two smaller integers inside `H` is inside `H`. LLS state part (2) for a prime `ℓ` directly.

### 2.4 The hypothesis, in Lean

From `Statements.lean` of the November archive, which the community repository and the project of C3 carry with the same definition:

```lean
def DirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
```

Every modulus `N ≥ 1`, every Dirichlet character, primitive or not. `DirichletCharacter.LFunction` is Mathlib's analytic continuation of `∑ χ(n) n^(−s)` (`Mathlib/NumberTheory/LSeries/DirichletContinuation.lean` at commit `0df444a3`). The modulus 1 is included, and the L-function of its one character is the zeta function, so this one proposition covers both kinds of function that the paper proofs use. `Main.lean` of the archive proves it, and proves Mathlib's `RiemannHypothesis` as a separate theorem:

```lean
theorem riemannHypothesis : RiemannHypothesis := rhOfAll
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := claimAll.2.1
```

### 2.5 The conditional theorems, C3

`MaxFeldman1/Deterministic-Primality-GRH` at commit `06b967a`. These are the statements as Lean prints them from the compiled project (`replay/check.out`, produced by `replay/Check.lean`):

```lean
def DetPrimality.log2SqUpper : ℚ := 480454 / 1000000

def DetPrimality.Miller.millerBound : ℚ → ℕ → ℕ :=
fun c n => ⌈c * DetPrimality.log2SqUpper * ↑(n.log2 + 1) ^ 2⌉₊

def DetPrimality.Miller.millerDet : ℚ → ℕ → Bool :=
fun c n =>
  if n < 2 then Bool.false
  else if n = 2 then Bool.true
  else if n % 2 = 0 then Bool.false
  else (List.range' 2 (Min.min (DetPrimality.Miller.millerBound c n) n - 2)).all
         fun a => DetPrimality.Miller.sprp n a

def DetPrimality.Miller.sprp : ℕ → ℕ → Bool :=
fun n a =>
  have s := DetPrimality.Miller.twoVal (n - 1);
  have d := DetPrimality.Miller.oddPart (n - 1);
  DetPrimality.Miller.powMod a d n == 1 ||
    (List.range s).any fun r => DetPrimality.Miller.powMod a (d * 2 ^ r) n == n - 1

DetPrimality.millerDet_correct_of_GRH : DirichletLZerosOnLine →
  ∀ (n : ℕ), DetPrimality.Miller.millerDet 1 n = Bool.true ↔ Nat.Prime n

DetPrimality.millerDet_correct_of_GRH_70 : DirichletLZerosOnLine →
  ∀ (n : ℕ), 10 ^ 11 ≤ ↑n → (DetPrimality.Miller.millerDet (7 / 10) n = Bool.true ↔ Nat.Prime n)

DetPrimality.millerDetBest_correct_of_GRH : DirichletLZerosOnLine →
  ∀ (n : ℕ), DetPrimality.millerDetBest n = Bool.true ↔ Nat.Prime n
```

(The line breaks in `millerDet` are mine; the text is Lean's.) How this differs from C1:

- The program tries **every integer** `a` with `2 ≤ a < min(millerBound c n, n)`, primes and composites alike. For a 64-bit `n` that is 1,966 bases where the prime-base rule has 297.
- The limit is computed from the **bit length**: `⌈c · 0.480454 · bits²⌉`. It is never below `c (ln n)²` and can be up to 3% above `(ln n)²` at 64 bits. At 64, 256, 1024 and 4096 bits it is 1,968, 31,488, 503,793 and 8,060,681.
- The small cases are settled inside the proof, by the kernel evaluating the program for `n < 3000`, not by a separate branch of the program.
- The 0.7 version is this project's own mathematics. Its README says: "The new mathematics (results 5–11) was produced by AI agents with little human mathematical guidance."

### 2.6 The unconditional theorems, C4

`grh-bridge/GRHBridge.lean` of the same project, verbatim (sha256 of the file `bd4a6730…9b6d7cac`; its hash and Lean's twelve axiom reports are in `replay/colab/out/uncond/stub_bridge.out`):

```lean
import Main
import DetPrimality

theorem millerDet_correct (n : ℕ) : DetPrimality.Miller.millerDet 1 n = true ↔ n.Prime :=
  DetPrimality.millerDet_correct_of_GRH LFunction_eq_zero_re n

theorem millerDet_70_correct (n : ℕ) (hn : (10 : ℝ) ^ 11 ≤ n) :
    DetPrimality.Miller.millerDet (7 / 10) n = true ↔ n.Prime :=
  DetPrimality.millerDet_correct_of_GRH_70 LFunction_eq_zero_re n hn

theorem millerDetBest_correct (n : ℕ) : DetPrimality.millerDetBest n = true ↔ n.Prime :=
  DetPrimality.millerDetBest_correct_of_GRH LFunction_eq_zero_re n
```

`Main` is the root module of the proof of GRH. Each theorem is one line: the conditional theorem applied to `LFunction_eq_zero_re`. The file also restates the bit-operation bound (`31 (log₂ n + 1)⁵`), two square-root statements, and the project's bounds for single characters and for subgroups of index at least 4. Its doc comments are left out above.

### 2.7 The second project, C5

`amrehan/grh-miller` at commit `e3e573a`, `GRHMiller/MillerTest.lean` and `Unconditional/Unconditional.lean`, verbatim:

```lean
def bachCutoff (n : ℕ) : ℕ := 2 * ((7 * (Nat.log 2 n + 1)) / 10 + 1) ^ 2

def millerPrime (n : ℕ) : Bool :=
  if n ≤ bachCutoff n then 2 ≤ n && n.minFac == n
  else n % 2 == 1 &&
    (List.range (bachCutoff n)).all fun i ↦ Nat.gcd (i + 1) n == 1 && !isWitnessB n (i + 1)

-- conditional
theorem millerPrime_iff (hGRH : DirichletLZerosOnLine) (n : ℕ) : millerPrime n = true ↔ n.Prime

-- unconditional
theorem dirichletLZerosOnLine : GRHMiller.DirichletLZerosOnLine := LFunction_eq_zero_re
theorem millerPrime_iff (n : ℕ) : GRHMiller.millerPrime n = true ↔ n.Prime :=
  GRHMiller.millerPrime_iff dirichletLZerosOnLine n
theorem exists_miller_witness_lt (n : ℕ) (hodd : Odd n) (h1 : 1 < n) (hnp : ¬ n.Prime) :
    ∃ a : ℕ, 0 < a ∧ a < n ∧ (a : ℝ) < 2 * Real.log n ^ 2 ∧ GRHMiller.IsMillerWitness n a
```

For `n ≤ bachCutoff n` the program uses trial division (`Nat.minFac`). Above that, for odd `n`, it tries every integer base from 1 to `bachCutoff n` (4,050 for a 64-bit input, where `2 (ln n)²` is 3,935). Its proof of the constant 2 is its own route, not Bach's: a positivity argument on the explicit formula for moduli from 49,152 up and a computation inside the kernel below.

## 3. Assumptions

### 3.1 Of the mathematics (C1, C2)

1. **The hypothesis.** For C1: RH for zeta, and for `L(s, χ)` with `χ` the real primitive character `(· / m)`, `m ≡ 1 mod 4` a prime or a product of two distinct primes. LLS state Theorem 1.1 under GRH in general; that their proof uses only zeta (Lemmas 2.1, 2.4) and the one primitive character inducing `χ` (Lemmas 2.2, 2.3) is my reading of their section 3. For C2: Bach states his ERH for Hecke L-functions; the rational case uses zeta and the primitive character inducing `χ` (his Lemmas 4.4, 5.5, 5.6, 6.1).
2. **The form of the hypothesis.** Only "the zeros in the strip are on the line". The bound on bases is a consequence the papers prove from it. No zero-density or explicit-formula statement is assumed separately.
3. **The papers' proofs.** Lenstra's, Bach's and LLS's are refereed and not machine-checked. I read them (Lenstra whole; Bach whole; LLS pp. 1–12, the whole proof of Theorem 1.1) and did not re-derive the analytic parts.
4. **Finite parts inside those proofs.** Lenstra's Theorem 3 takes primes up to `3·10⁹` from a 1971 table: recomputed by `lenstra_table.py` (144,449,536 odd primes; only 1093 and 3511 have `2^(p−1) ≡ 1 mod p²`, and neither has it for 3). LLS's threshold 3000: below it the test is checked directly. Bach uses a table of primitive roots below 1000: below a million the test is checked directly.
5. **The elementary lemma** of section 2.3 and the step "the least integer outside a proper subgroup is prime".

### 3.2 Of the Lean claims (C3 to C6)

What a "checked" in section 4 rests on, most basic first:

1. **A kernel being right.** Lean's kernel; separately nanoda (Rust, other authors); and, from 17 December, con-leche (written in Lean, with its own representation of terms and a Lean proof that it accepts no proof of `False`). All three use built-in arithmetic on numerals, and the project leans on it (`decide +kernel` on 748 lines of its source). A caution on how independent the third is: by its README con-leche was "implemented and proven to be consistent by Claude (Fable and Opus), under heavy supervision by Joachim Breitner at the Lean FRO", and the proof of GRH is, by the title of Banks's exposition, "the Alpöge-Claude proof". It shares no code with the other two kernels. It does not have a different kind of author.
2. **The export.** nanoda reads what `lean4export` writes from the compiled files (con-leche can read either). That the export is faithful is assumed; the counts of constants agree three ways (the export, nanoda, a separate walk inside Lean). One property of the exporter matters when two exports are compared: it writes each term once, and takes terms that differ only in the names of bound variables to be the same term (`Export.lean`, `visitedExprs`; Lean's `==` on terms ignores those names). So the bound-variable names in an export depend on the order of export, and two exports of the same constant can differ letter for letter. The kernels ignore those names. `replay/colab/export_fingerprint.py` compares exports with and without them; without them it also ignores binder annotations, the `let` non-dependence flag and term metadata, and that is what "up to the names of bound variables" means in its comparisons below.
3. **Lean's elaborator** having turned the source into the terms the kernels check. A kernel checks terms.
4. **The definitions being the intended ones.** `DirichletCharacter.LFunction`, `Nat.Prime`, `Real.log` are Mathlib's. A kernel cannot tell that a definition is the wrong one. The project's own definitions (`millerDet`, `sprp`, `millerBound`) are short and quoted above.
5. **The statement meaning what it is read to mean.** For the statement of GRH and the first project's theorems, three readings made separately (mine, and those of two other AI models consulted, gpt-6.3-astra and gemini-4-neon) agree; `helpers/*_statements_2026-12-16.md`. The second project's statements were read by me alone.
6. **Mathlib's compiled files.** On 16 December they were taken from the Mathlib project's cache and loaded as they are. On 17 December one machine compiled Mathlib and its dependencies, all but ProofWidgets, from source instead and set the two side by side (section 4.4): all but 11 of 8,312 modules come out byte for byte as the cache has them, the constants differ in 5 modules, in four of them only in lemmas that tactics generate and in the proofs that use them and in the fifth in the statement of one generated equation lemma, and the project built on the source-compiled Mathlib gives the same 77,070 constants, two of them agreeing only up to the names of bound variables (item 2). So for C3 this assumption is now only: *Mathlib's source at the pinned commit*. For C4 and C5 the Mathlib under the proof of GRH is still the cached one (item 7).
7. **For C4 and C5: how the two halves are joined.** Three ways, each resting on something different (section 4.7 has the runs and ends with what each one's weak point is).
   - *Composed.* The step from the statement of GRH to the test is checked with that statement assumed, and the published proof of the statement is checked separately. That the statement is the same object in both rests on con-leche's comparison (its terms carry no bound-variable names: "Binder names and binder infos are not stored at all", `OVERVIEW.md`) and on my own table of hashes. This route loads none of the proofs in the community repository's cache. That cache comes into it at two places only: its compiled `Statements` module supplies the definition the assumed statement is written with, and its tree is where the project was compiled.
   - *con-leche on the compiled files.* This rests on the checker and on nothing about where the files came from: it checks every declaration under the theorems it is asked for.
   - *Lean, with the proof loaded.* This rests on the compiled files of the community repository's cache (164,464 modules) being a true compile of the proof, because Lean does not check what it imports. Of that cache the community's own notes (`verification/CACHE.md`) say: "These caches include outputs from **untrusted pull requests and volunteer machines**. The metadata and digest checks establish which bytes were published for which inputs; they do not verify proofs. An independent fresh build is needed when you need to trust the result." The con-leche run just named is a check of those same files.
8. **For C6: the published export.** Section 4.6 checks one file, Sutherland's `solution.ndjson`, with one checker. That the file is what the public source produces when compiled is his statement (his page describes the build; his list of compiled-file hashes is there), and it was not tested here. His record has Lean's kernel, nanoda, lean4lean and others on his own build; Rubinstein's is a second party's build. Of the proof of GRH itself, the README of its shortened edition says: "The proof has passed machine checks only… No mathematician has read it through, and no paper comes with it." Banks's exposition (section 6.3) has appeared since; it says of itself "Nothing in the present paper is certified by Lean".

### 3.3 Of the implementation and the timings (C7)

1. The limit is computed in floating point and nudged up by one part in 2⁴⁰. If `math.log` is right to four parts in 10¹³ the computed limit is never below the true one (squaring doubles the logarithm's error, and 2⁻⁴⁰ is about 9.1 parts in 10¹³). It can be one above (compared with an 80-digit computation on 179,384 inputs).
2. Python's `pow(a, d, n)` and GMP's `mpz_powm` are right.
3. The published primes used as inputs are prime (standards and tables; FLINT's unconditional prover agrees on the four that are timed).
4. Timings are one core of one machine (AMD Ryzen 7 H 255, Python 3.14.4, GMP 6.3.0). Every single-core time for a complete 4096-bit run of the test is extrapolated from a sample of bases; the other tests at that size were timed in full. One complete 4096-bit run exists, on 8 cores (13 December).

## 4. What was checked, and what the re-run of 17 December showed

Three kinds of machine did the work. **gembox** is the machine the study was written on. The **rented machines** are four Google Colab machines started from gembox, each from an empty disk: `cond` (8 threads, 51 GB), `src` (24 threads, 47 GB), `uncond` (8 threads, 51 GB) and `export` (12 threads, 53 GB). On them every downloaded project was fetched fresh at its pinned commit, and every step that runs a project's code ran as an unprivileged user with the network closed. Each step's start, time, exit code and largest process are in `replay/colab/out/<machine>/steps.tsv`, and its output, headed by its command (cut at 400 characters), is in the file of the step's name beside it. A step stopped from outside has no line in `steps.tsv`, only its output file. Memory figures in this section, a machine's size or a process's largest size, are in units of 2³⁰ bytes, as the tools report them, and written GB except inside a quoted line; file sizes and amounts read from disk are in units of 10⁹ bytes.

### 4.1 The rebase

The branch held nothing that `main` did not already have (the study has been on `main` since 16 December), so the rebase was a fast-forward over 77 commits of other work, `1dae70f` to `8ee74cc2`. None of the 77 touches the study or its sources note (`SOURCES.md`). **No conflicts, and no file of the study changed.**

### 4.2 The Python checks (C1's finite parts and C7), on gembox

All six scripts of section 7 were run again at `8ee74cc2`. All exit 0. **No verdict, base count, limit or table entry changed; only times did.**

| script | what it checks | 17 December against 16 December |
|---|---|---|
| `test_miller_grh.py` | every `n < 1,000,000` against a sieve under all three rules; 33 Carmichael numbers and the published strong pseudoprimes; published primes up to 521 bits, and products of published primes up to 5120 bits; the elementary lemma for every odd composite below 6000; the limits on 179,384 inputs against an exact computation | "ALL PASSED", 56 s. The output differs only in the columns of seconds. |
| `cross_check.py` | this implementation against the two helpers' in 65,908 comparisons (every `n` from −3 to 30,000, published primes and pseudoprimes, prime powers, random numbers up to 256 bits) | no disagreement; the output is identical |
| `lenstra_table.py` | Lenstra's use of the 1971 table: 144,449,536 odd primes up to `3·10⁹` | the same two primes (1093, 3511) and the same conclusion; only the line of wall time and workers differs (53 s on 8 workers, 64 s on 6 then) |
| `replay/compare_lean.py` | this implementation's limits beside the Lean definitions' | identical |
| `measure.py` | the timings of C7 | limits, integers tried and prime bases identical. Times of the test on primes within 7% (for example rule `lls` with GMP: 485 µs, 26.1 ms, 10.6 s, 2.1 h extrapolated then; 491 µs, 27.6 ms, 10.9 s, 2.2 h now). |
| `compare_flint.py` | against FLINT's unconditional prover on four primes at each size | the same verdicts. Miller's test with rule `lls` over FLINT, as a ratio of times: 849 to 1031 at 64 bits (836 to 1039 then), 1.58 to 1.77 at 256 (1.33 to 1.71), 8.27 to 8.36 at 1024 (8.11 to 8.34), 27.5 to 29.1 at 4096 (28.7 to 29.4). |

The outputs are in `rerun-2026-12-17/`. The `*.out` files and `measure.json` at the top level are still those of 16 December, and the tables of `STUDY.md` quote those.

### 4.3 C3 from a fresh download (machine `cond`)

The project, Mathlib's compiled files and the tools were fetched again, and the scripts of 16 December were run unchanged. `replay/colab/compare_1216.py` sets each output beside the one of 16 December that is in `replay/`:

| step | 16 December, gembox | 17 December, fresh machine |
|---|---|---|
| `lake build` of the project | 8882 jobs, four `sorry` warnings, all in `Bach/Blueprint.lean` (lines 48, 58, 70, 83) | the same |
| the project's own axiom audit (`Audit.lean`) | 124 lines; 5 name `sorryAx`, none of them a theorem of C3 | the same 124 lines |
| its five other audit files | 3, 1, 20, 4 and 6 lines | the same |
| `Check.lean` (the statements of section 2.5 and their axioms) | 86 lines | byte for byte the same |
| Lean's kernel again on every module (`leanchecker`) | 175 modules | the same 175 and the root module `DetPrimality`, which was not asked for then; 32 minutes, 21.9 GB |
| the export of 19 named constants (`replay/nanoda/names.txt`, the three theorems among them) and all they use | 814,019,659 bytes, sha256 `56912ea9…fd47f` | **byte for byte the same** |
| the exports for the audit and for the `sorry` control | 997,525,343 and 487,629,746 bytes | byte for byte the same |
| nanoda on the first export | 77,070 declarations, no errors | the same |
| nanoda on the audit export | 81,945 declarations, no errors | the same (76 minutes) |
| nanoda on the `sorry` export, which it must refuse | refused: `unpermitted axiom "sorryAx"` | the same |
| both checkers on a false theorem made for the purpose | refused | refused |

So C3 reproduces exactly: on a machine that had never seen the project, the compiled statements and the three exports come out as the same bytes.

One thing went wrong on the way and is worth a reviewer's knowing: `leanchecker` with 8 threads was killed by the machine at 48.7 GB. It replays its targets in parallel, an environment each. The run that stands used 2 threads.

### 4.4 Mathlib from source, in place of its cache (machine `src`)

Assumption 6 of section 3.2 was that Mathlib's compiled files, downloaded from the Mathlib project's cache, are what its source produces. This machine compiled Mathlib `0df444a3` and its dependencies from source (8,711 jobs, 42 minutes on a 24-thread machine, with 14 Lean threads) and compared. One dependency, ProofWidgets, kept its cached files: `replay/colab/vm/work_src.sh` does not clear them, and none of the constants C3 uses is from it.

- **Files.** Of 8,312 Mathlib modules, the main compiled file (`.olean`) is byte for byte the cache's for 8,311. Of the four files beside it, `.olean.private` and `.ilean` differ for 11 modules, `.olean.server` for 1 and `.ir` for none. Batteries, Aesop, Qq, Plausible, LeanSearchClient and ImportGraph are identical throughout.
- **Constants.** 569,987 constants are in both copies, and they are identical outside 5 modules. In four of the five (`BifunctorHomotopy`, `MvPolynomial/Rename`, `PartrecCode`, `MvPolynomial/MonomialOrder`) the difference is in the private helper lemmas that the `simp` and `abel` tactics generate while they run (names ending `_simp_1_k`, `_abel_1_k`): 2 are only in the cache's copy, 8 only in the copy compiled here, one differs in its universe parameters, and the proof of the one theorem in each module that uses them differs with them. Every statement a user of Mathlib can name is the same there. In the fifth module one statement differs: `SimpleGraph.Walk.take.eq_2`, an equation lemma that Lean generates on demand (the copy compiled here has one more hypothesis). Thirteen more constants agree up to the names of bound variables and binder annotations.
- **The project on top.** Built on the source-compiled Mathlib, the project gives the same 8882 jobs, the same 124 audit lines and the same `Check.lean` output, and nanoda accepts the same 77,070 declarations. The export's bytes differ from 16 December's. Constant by constant (`replay/colab/export_fingerprint.py`): the same 77,070 constants in the same order, 77,068 identical in every field, and two (`faaDiBruno_aux2` and its `match_1_1`, private to Mathlib's `FaaDiBruno.lean`) that agree up to the names of bound variables (section 3.2, item 2).

So nothing C3 rests on depends on the cache: the statements, their axioms and the second kernel's verdict are the same on a Mathlib compiled here from source.

### 4.5 A third kernel on C3 (machine `src`)

con-leche (section 6.4) is a checker written in Lean, with its own representation of terms. Sutherland's page names it as the fastest independent check of the proof of GRH. It was built here from source at the two commits his page gives. Section 3.2, item 1, says how independent it is and is not.

| run | result |
|---|---|
| the control: one true theorem, one false | accepts the first; "invalid: type mismatch in theorem ctl_false" for the second |
| all of Mathlib `0df444a3`, from the files compiled here from source | "accepted 750227 declarations", 85 s |
| the three theorems of C3 and all they use, from compiled files | "accepted 73566 declarations", 53 s |
| every constant of the project | declined, as it should be, at the first that uses `sorry` (`DetPrimality.Bach.summable_zeroOrd_div_normSq`) |

Its count of 73,566 for the three theorems is not nanoda's 77,070, and the two did not check the same set: the export nanoda read holds 19 named constants with all they use (`replay/nanoda/names.txt`: the three theorems, eight more of the project's and eight of mine), and con-leche was asked for the three theorems only. Part of the gap is a way of counting: con-leche counts an inductive type with its constructors and recursors as one declaration (on two exports its count is exactly the export's less the constructors and recursors), which would make the export 74,525. The other 959 I did not trace. In section 4.7 con-leche reads an export that contains the same three theorems, and there the counts agree.

So C3 has now been through three kernels: Lean's (every module of the project), nanoda (the export's 19 named constants, the three theorems among them, with all they use; and every one of the project's 11,165 constants that is free of `sorry` and not marked `partial`, with all they use: 86,398 declarations, no errors, counted the same by the export, by nanoda and by a walk inside Lean), and con-leche (the three theorems with all they use). nanoda refuses the 11 constants that rest on `sorry`.

One run went wider than the project. Every constant that is loaded when the project is, and that rests on the three standard axioms only, was exported and given to nanoda: 777,877 constants, 568,061 of them Mathlib's and the rest Lean's own libraries, the smaller dependencies and the project. "Checked 777877 declarations with no errors", in 37 minutes at 14.1 GB (`out/cond/nanoda_env.out`; the list and what it leaves out are in `allnames.out`: 714 constants marked unsafe, 3,757 marked partial, and 25 that rest on another axiom, none of those 25 the project's except the 11 above). So the Mathlib this study stands on, as its cache serves it, has been through a second kernel, all of it but what is left out above, and through a third (the table above, on the copy compiled from source).

### 4.6 C6: the published proof of GRH, checked here by one kernel (machine `export`)

On 16 December this study took C6 wholly from others. Sutherland publishes the proof as one export file, `solution.ndjson`, 61,570,595,788 bytes unpacked, with a second file, `challenge.ndjson`, that holds only the five headline statements with `sorry` for their proofs. His page says the independent kernels need about 100 GB on that file, except con-leche, which needs about 50. No machine here has 100 GB. One has 53.

- **The files are his.** Both packed files and both unpacked files have the sha256 his page prints (`out/export/sha_packed.out`, `sha_unpacked.out`).
- **The checker behaves on controls.** It accepts a true theorem and rejects a false one. Given the challenge alone it declines ("use of the sorryAx axiom in value of riemannHypothesis").
- **The proof against its statements.** `con-leche --compare challenge.ndjson solution.ndjson` ended, after 42 minutes at a peak of 43.7 GiB:

  ```
  con-leche: accepted 51692 declarations, 5 axioms justified by the solution solution.ndjson (1468418 declarations accepted) (--verified)
  con-leche: theorem riemannHypothesis justified by the solution
  con-leche: theorem riemannZeta_eq_zero_re justified by the solution
  con-leche: theorem LFunction_ne_zero_of_half_lt_re justified by the solution
  con-leche: theorem LFunction_eq_zero_re justified by the solution
  con-leche: theorem LFunction_eq_zero_re_of_isPrimitive justified by the solution
  ```

  Those six lines are, letter for letter, the six that close his own log of this run (`con-leche-compare.log` on his page; 3 minutes 23 seconds on 64 threads there).

What this adds to his record, and what it does not. It is the same checker at the same commit as one of his runs, on his published files, on another machine with another operator, so it shows that his result for that checker repeats from what he published. (His log names its challenge file `challenge_canonical.ndjson`; I used the published `challenge.ndjson`, and cannot tell whether the two are the same bytes.) It is not a new kind of evidence: Lean's own kernel on the whole proof is still taken from his record and Rubinstein's, nanoda from his alone, and the export file itself was made by him from his build. Whether that file is what the public source produces was not tested here (section 5).

One small thing found on the way: his page says the challenge "Unpacks to 350,862,970 bytes". The file with the sha256 the page prints is 350,862,311 bytes. The hash is right; the size on the page is not that file's.

### 4.7 C4 and C5: the step from the proof of GRH to the test (machines `uncond` and `export`, and gembox)

**What could not be run on the rented machines.** The direct check is to compile `GRHBridge.lean` with the proof of GRH on its search path and have Lean report the axioms of `millerDet_correct`. That needs one Lean process to import the proof's root module `Main`, about 164,000 compiled modules. Lean maps each imported module into memory, and a Colab machine allows a process 65,530 mappings (`vm.max_map_count`, which is read-only there, also for root). The compile died at 65,532 mappings with "failed to read file" on a file that exists (`out/uncond/bridge.out`, `dbg_maps.out`).

So on those machines the join was made in parts, (a) to (e) below, none of which needs a Lean process to hold the whole proof. The direct check was then run on gembox, which allows 1,048,576 mappings: part (f).

**What was run instead on the rented machines.**

*(a) The project inside the proof's own tree.* The community repository at `f28a764e` was cloned and its cache of compiled files restored: 164,464 compiled modules, 94.4 GB. `Deterministic-Primality-GRH` was compiled inside that tree, against the same Mathlib files the proof was compiled against, with the project's own compiler options (checked by a probe module): 8882 jobs, exit 0, the same 124 audit lines as in section 4.3, and `leanchecker` replays all its modules (49 minutes, 23.2 GB). No file of the restored cache was touched by the build. The tree's `Statements.lean` differs from the project's copy in one line, its import; the definition of section 2.4 is the same text.

*(b) The bridge against a stand-in.* A short module of mine named `Main` imports the tree's `Statements` and declares

```lean
axiom riemannHypothesis : RiemannHypothesis
axiom LFunction_eq_zero_re : DirichletLZerosOnLine
```

`GRHBridge.lean`, unchanged (the sha256 of section 2.6), compiles against it in 24 seconds, and Lean reports for each of its twelve theorems

```
'millerDet_correct' depends on axioms: [LFunction_eq_zero_re, propext, Classical.choice, Quot.sound]
```

So the bridge uses **one** thing from the proof of GRH: `LFunction_eq_zero_re`. Not `riemannHypothesis`, and no lemma from inside the proof. Lean's kernel replays the compiled bridge (`leanchecker`, exit 0). Exported with all it depends on, and with three restatements of mine that spell out `Nat.Prime` (`replay/colab/UCheck.lean`), it is 78,297 constants, 4 of them axioms. nanoda accepts all 78,297 when that one axiom is permitted ("Checked 78297 declarations with no errors") and refuses the file when it is not (`unpermitted axiom "LFunction_eq_zero_re"`). con-leche, given the file alone, declines it for the same reason. I call this file the tests' challenge, after the name Sutherland's record uses for the five statements with their proofs left out.

*(c) The stand-in's statement is the proof's statement.* Two ways. First, my own tables (`export_fingerprint.py`): Sutherland's published challenge and the tests' challenge share 53,708 constants, and exactly one differs by more than the names of bound variables: `LFunction_eq_zero_re` itself, which is a theorem with a `sorry` proof in his file and an axiom in mine. Its type has the same hash in both, and so has the type of `DirichletLZerosOnLine`; that definition's value is the same up to bound-variable names (`out/gembox/fp_sutherland_challenge_vs_tests.out`). Second, and independent of my script, part (d).

*(d) The tests' challenge against the published proof.* On machine `export`, the run of section 4.6 again with the tests' challenge in place of Sutherland's: `con-leche --compare challenge_tests.ndjson solution.ndjson`. It checks every declaration of the published proof, then every declaration of the tests' challenge, and accepts the challenge's axiom only if the proof's export holds a theorem of that name and type and everything the type reads is the same in both files, record by record.

It ended, after 44 minutes at a peak of 44.0 GiB (`out/export/cl_tests_compare.out`):

```
con-leche: accepted 75748 declarations, 1 axioms justified by the solution solution.ndjson (1468418 declarations accepted) (--verified)
con-leche: axiom LFunction_eq_zero_re justified by the solution
```

75,748 is the tests' challenge as con-leche counts it (78,297 constants less 1,330 constructors and 1,219 recursors, which it counts with their types). The twelve theorems of `GRHBridge.lean` are among them, and so is everything of Mathlib and of the project that they use.

**C5, the second project.** `amrehan/grh-miller` at `e3e573a1` was compiled inside the same tree: 9244 jobs, exit 0, 28 minutes, no `sorry` warning, and `leanchecker` replays 14 of its 15 modules, one at a time (22 minutes, 8.0 GB). The one not named is the root module `GRHMiller`, which only imports the others; the modules of `Zeta23` that the project brings with it were compiled in the same build and not replayed. Its example `prime_two_pow_64_sub_59 (hGRH : DirichletLZerosOnLine) : Nat.Prime 18446744073709551557`, which has the kernel evaluate the test on `2^64 − 59`, checks in 50 seconds on the three standard axioms. Its file `Unconditional.lean` imports `Main` and stops at the same limit. Against the stand-in of part (b) it compiles in 10 seconds, and Lean reports for each of its ten theorems (`prime_iff_no_small_miller_witness`, `millerPrime_iff`, `bach` and seven more)

```
'millerPrime_iff' depends on axioms: [LFunction_eq_zero_re, propext, Classical.choice, Quot.sound]
```

`leanchecker` replays it. Its export is 111,140 constants, 4 of them axioms; nanoda accepts all of them with the one axiom permitted ("Checked 111140 declarations with no errors") and refuses the file without; con-leche, given the file alone, declines it for that axiom.

The run of part (d) on this file **did not finish**. con-leche checked all 1,468,418 declarations of the published proof, began on the project's 108,119, and was killed by the machine at 50.5 GB of its 53, the largest machine I could get on Colab (`out/export/cl_gm_compare.out`). So con-leche has not matched this project's file to the published export. What stands in its place is my tables: the two challenges were compiled against the same stand-in, they share 72,259 constants, and none of those differs beyond the names of bound variables, `LFunction_eq_zero_re` and `DirichletLZerosOnLine` among them (`out/gembox/fp_tests_vs_gm.out`); and against Sutherland's challenge this file differs beyond those names in the one constant `LFunction_eq_zero_re`, exactly as the tests' file does (`out/gembox/fp_sutherland_challenge_vs_gm.out`). So the statement this project assumes is the statement that part (d) showed the published proof proves. The runs of parts (e) and (f) below were made on this project's file too, and both finished.

*(e) con-leche on the compiled files themselves.* con-leche can read compiled files in place of an export, and it reads them without mapping them, so the limit does not stop it (it held 92 mappings when I looked by hand, after it had read every module; no output records that). On `uncond` it was given the two compiled files of part (b) and, on its search path, the restored tree with the proof's real `Main`, not the stand-in. The name `LFunction_eq_zero_re` in the bridge's proofs then resolves to the proof's theorem. It read the import closure, 175,653 modules holding 2,654,137 constants, and was asked for six of them with everything they depend on: `millerDet_correct`, `millerDet_70_correct` and `millerDetBest_correct` of `GRHBridge.lean`, and my three restatements. That came to 1,470,270 declarations: the proof of GRH as far as those theorems rest on it, the project, and the part of Mathlib under both. After 1 hour 52 minutes at a peak of 26.9 GiB (`out/uncond/cl_real.out`):

```
con-leche: accepted 1470270 declarations (--verified)
```

con-leche accepts no axiom but the three standard ones. So this one run says what parts (b) to (d) say in three steps: a kernel that shares no code with Lean's has checked those six theorems, with no hypothesis, down to the axioms. What it stands on is different. It does not use Sutherland's export; it reads the compiled files of the community repository's cache, and it takes nothing in them on trust, since every declaration it was asked for, and every one those depend on, is checked. The other nine theorems of `GRHBridge.lean` were not named in this run.

The same run for the second project (`out/uncond/cl_real_gm.out`). con-leche was given the compiled `Unconditional.lean` of the stand-in build, with the real `Main` on its search path, and asked for two of its ten theorems with everything they depend on: `millerPrime_iff`, that the program decides primality, and `exists_miller_witness_lt`, that every odd composite `n` has a witness below `2 (ln n)²`. It read 175,612 modules holding 2,647,913 constants. After 1 hour 52 minutes at a peak of 31.8 GiB:

```
con-leche: accepted 1469295 declarations (--verified)
```

The other eight theorems of that file were not named.

*(f) Lean itself, on gembox.* gembox allows a process 1,048,576 mappings. It is a 27 GB machine shared with other work, so this ran in the sandbox of section 7, with no network after the download and under a memory cap at every step: 10 GB for the download, 12 GB and four threads for compiling the project, 16 GB and one thread for the last step (`replay/direct.sh`; outputs in `replay/colab/out/gembox-direct/`, with each step's threads and cap in `steps.tsv`). The community repository's cache was restored there as on `uncond` (164,464 compiled modules, the same commit, the same hashes of `Statements.lean`, `Main.lean` and `GRHBridge.lean`), and the project compiled inside the tree as in part (a): 8882 jobs, exit 0, and the same 124 audit lines.

Then Lean compiled `Direct.lean` with the real `Main` on its search path. That file, which `replay/direct.sh` builds (it is not kept here; `direct_file.out` records its hash), is `GRHBridge.lean` less its twelve `#print axioms` lines, the rest byte for byte (`direct_file.out`), followed by `replay/DirectTail.lean`: my three restatements, one term `garden_direct_bundle` that uses all fifteen theorems, one axiom report on that term, and a few lines that print what is loaded. Lean accepted the file, exit 0. From what it printed (`direct.out`; left out here are a linter's remark that the bundle should be called a theorem, and seven lines of module counts):

```
LFunction_eq_zero_re : DirichletLZerosOnLine
'garden_direct_bundle' depends on axioms: [propext, Classical.choice, Quot.sound]
modules loaded: 175651; constants: 2654138
LFunction_eq_zero_re is a theorem, declared in module Main
riemannHypothesis is a theorem, declared in module Main
```

A theorem's axioms are among the axioms of any term that uses it. So the one report says of each of the twelve theorems of `GRHBridge.lean`, `millerDet_correct` among them, and of `LFunction_eq_zero_re` itself, that it depends on no axiom but the three standard ones. The same file compiled against the stand-in reports `[LFunction_eq_zero_re, propext, Classical.choice, Quot.sound]` and "is an axiom" (`direct_stub.out`), so the report does tell the two cases apart. No file of the restored cache was changed by any step.

Why one report and not the file as it is. An axiom report walks every proof term under its theorem, which here is the whole proof: 94 GB of compiled files, on a machine that was allowed to hold 16 GB of them at a time. The run took 40 minutes and read 785 GB from disk for 47 seconds of Lean's own computing. `GRHBridge.lean` as it is asks twelve times. I started that first and stopped it after 35 minutes, before its first report (`bridge.out`, `driver.log`).

*The second project, the same way* (`replay/direct.sh gm`). `grh-miller` and the `Zeta23` modules it uses were copied into the same tree on gembox and compiled there as on `uncond`: 9244 jobs, exit 0, 13 minutes over three steps, no `sorry` warning (`gm_deps.out`, `gm_heavy.out`, `gm_build.out`). `DirectGm.lean`, which `replay/direct.sh` builds (it is not kept here; `direct_gm_file.out` records its hash), is the project's `Unconditional.lean` less its ten `#print axioms` lines, the rest byte for byte (`direct_gm_file.out`), followed by `replay/DirectGmTail.lean`: one term `garden_direct_gm_bundle` that uses all ten theorems, one axiom report on that term, and the same lines about what is loaded. Lean accepted the file, exit 0, after 1 hour 25 minutes (`direct_gm.out`; left out here are nine lines of module counts and the timing):

```
LFunction_eq_zero_re : DirichletLZerosOnLine
dirichletLZerosOnLine : GRHMiller.DirichletLZerosOnLine
'garden_direct_gm_bundle' depends on axioms: [propext, Classical.choice, Quot.sound]
modules loaded: 175611; constants: 2647914
LFunction_eq_zero_re is a theorem, declared in module Main
riemannHypothesis is a theorem, declared in module Main
```

So each of the ten theorems of `Unconditional.lean`, `millerPrime_iff` among them, depends on no axiom but the three standard ones. Compiled against the stand-in, the same file reports `[LFunction_eq_zero_re, propext, Classical.choice, Quot.sound]` and "is an axiom" (`direct_gm_stub.out`). No file of the restored cache was changed. This run read about as much from disk as the first, 740 GB, and took twice as long; I did not look into why.

What this is, and is not. It is Lean, with every compiled module of the proof loaded, elaborating the bridge's theorems and having its kernel accept them against the proof's own `LFunction_eq_zero_re`. It is not a check of the proof. On import Lean takes compiled files as they are, and these are the community repository's cache, which that repository says to treat as untrusted (section 3.2, item 7). The checks of the proof itself are Sutherland's, and here con-leche's, in section 4.6 and in part (e).

**What C4 and C5 mean after this.** For C4 there are now three routes, run here, with different weak points.

1. *Composed* (parts b to d). The bridge's theorems follow from one assumed statement, by Lean's kernel and nanoda (con-leche does not take an assumed statement: alone it declines the file, and in the compare run it accepts the same theorems with the published proof in the statement's place). The published export of the proof proves that statement, by con-leche here and by Lean's kernel and nanoda in Sutherland's record. The statement is the same object in both files, by con-leche's compare run and by my tables. Its weak point is the join: two files and a matching rule, where one would like one environment.
2. *One independent kernel on one environment* (part e). con-leche checks three of the bridge's theorems and my restatements together with all of the proof they rest on, 1,470,270 declarations, and accepts. Its weak point is that it is one checker, the same one as in route 1, and that it covers the three theorems about the test, not all twelve.
3. *Lean itself* (part f). Lean elaborates all twelve with the proof loaded and reports the three standard axioms. Its weak point is that Lean does not check what it imports.

Routes 2 and 3 use the same cache of compiled files, restored on two machines (the same commit and the same count of modules; I did not compare the two restored trees byte for byte), and each covers the other's weak point: Lean's own elaborator and kernel accept the bridge on top of those files, and a second kernel accepts what is in them. Route 1 ties the same statement to the export that the wider community checked.

For C5 the same three routes were run on the second project's file, and two of them finished. Route 2: con-leche accepts `millerPrime_iff` and `exists_miller_witness_lt` with all of the proof they rest on, 1,469,295 declarations. Route 3: Lean compiles all ten theorems with the proof loaded and reports the three standard axioms. Route 1 stops one step short: Lean's kernel and nanoda accept the ten theorems from the one assumed statement, but con-leche's compare run against the published export was killed for memory, and what stands in its place is my tables (above, under C5).

None of this says that `DirichletLZerosOnLine` means what a number theorist means by GRH for Dirichlet L-functions, or that the test's Lean definition is the test. Those are readings (sections 2.4 and 2.5), and the place where a reviewer's time is best spent. And "accepted by the kernels" is all that is claimed for the proof of GRH itself: no mathematician's reading of it is reported here.

### 4.8 What was stopped or did not finish

- **Killed for memory:** con-leche's compare run of the second project's file against the published export (section 4.7, under C5), at 50.5 GB of 53.
- **Stopped by me:** `leanchecker --fresh -v DetPrimality` on `cond`, which sends every declaration of Mathlib and of the project through Lean's kernel again from the compiled files. It runs on one thread, and after 70 minutes had printed one line and gave no way to tell how far it was; I had allowed it 15 hours. What stands where it would have: Lean's kernel checked every declaration of Mathlib when `src` compiled it from source (section 4.4), nanoda accepted the 777,877 declarations loaded with the project that rest on the three standard axioms only, from the cache's files (782,365 are loaded; the others are marked unsafe or partial, or rest on another axiom; section 4.5), and con-leche accepted the 750,227 declarations of the Mathlib compiled from source (section 4.5).
- **Stopped by me, five minutes in:** a table of hashes for every constant of the published export, to set my own exports beside it constant by constant (about two hours). **Not run:** con-leche's plain run on that export with its released build (the compare run of section 4.6 used the build of branch `compare`). They were the last two steps on `export`.
- **Stopped by me:** `GRHBridge.lean` compiled as it is on gembox, with its twelve axiom reports (section 4.7, part f).

Why the machines were stopped when they were: at most three could run at once, and other work on the same account had been waiting an hour and a half for one. The steps given up were the ones whose answer was least in doubt.

**Will not be run again (decided 18 December).** The study is closed, and none of these steps will be run again. Other checks here already cover most of the same ground:

- The compare run: con-leche accepted the second project's two main theorems on the compiled files, with all of the proof of GRH they rest on, and Lean compiled all ten with the whole proof loaded (section 4.7, parts e and f). What the compare run would have added is con-leche's own tie from that project's file (all ten theorems) to Sutherland's export. As it stands, the first project has that tie from con-leche, while the second is tied to Sutherland's export only through my hash tables (section 4.7, under C5) and to the community's cache through parts (e) and (f). Run with 12 workers, it was killed for memory on the largest machine available here (53 GB); no other setting was tried.
- The fresh replay of Mathlib: most of its ground is covered by the compile from source and the two other kernels, as above. Lean's own kernel has not replayed the cache's files.
- The hash table and the plain run: the plain run would re-check the published export with con-leche's released build, where the `compare` build already accepted all 1,468,418 declarations of it (section 4.6). The hash table would compare my own exports directly with the published export, on every constant they share with it; my tables already compare three of them (the first project's main export and the two challenges) with Sutherland's challenge, on the constants the challenge holds, and section 4.6 matched that challenge to the export (section 4.7, part d, matched the first project's file to it directly). The audit export of section 4.3 is compared with neither.
- `GRHBridge.lean` as it is: `Direct.lean` begins with `GRHBridge.lean` less its twelve `#print axioms` lines, byte for byte, and appends `replay/DirectTail.lean`, which runs one axiom report on a term that uses all twelve of its theorems and my three restatements (section 4.7, part f).

## 5. Not checked, and questions for a reviewer

Not done here:

- **Lean's own kernel and nanoda on the whole proof of GRH.** Each needs about 100 GB by Sutherland's page; no machine here has that. Lean's own kernel on it is taken from his record and Rubinstein's, and nanoda from his alone. Here the proof was checked by con-leche only: all of his export (section 4.6, and again at the start of each compare run), and, as far as the test's theorems rest on it, the community cache's compiled files (section 4.7, part e).
- **Compiling the proof of GRH from source.** By the bridge project's README that is about a day on 192 cores and 1.1 TB of output. So whether Sutherland's export, or the community cache, is what the public source produces was not tested. Of the 164,463 compiled files named both in the cache and in the hashes Sutherland lists for the original archive's build, 90,480 differ in bytes, `Main.olean` among them, and 73,983 are the same (his list has 10,724 more; `replay/colab/out/uncond/against_sutherland.out`); the cache is of the shortened edition and was compiled elsewhere, his page says such hashes depend on the directory the build ran in, and I did not look further into why.
- **The other theorems under con-leche with the real proof.** The runs of part (e) named three of the twelve theorems of `GRHBridge.lean` and two of the ten of `Unconditional.lean`. Lean's reports in part (f) cover all of them; con-leche's runs do not.
- **con-leche's compare run of the second project's file against the published export**: killed for memory and will not be run again (section 4.8).
- **C8.** `PseudoPrimeLean`'s limit `max(2, 0.27006127589021 (ln n)²)` was not built or checked.
- **`leanchecker --fresh`**, and the two steps on the published export listed in section 4.8.
- **Any reading by a mathematician** of the proof of GRH or of the project's argument for the constant 0.7. I know of none.
- **Reading:** Wedeniwski's thesis (not obtainable), the proofs in Qin–Sun and in Shunia, Liu's paper, OpenAI's paper. Running: Qin–Sun's and Shunia's tests, ECPP, any of the libraries.

Questions where a second opinion would be worth most:

1. **Section 3.1, item 1.** Is it right that LLS's proof of Theorem 1.1(2) uses GRH only for zeta and for the one primitive character inducing `χ`? The claim C1 does not need this (it can assume GRH in general), but `STUDY.md` says it.
2. **Section 2.3, step 4.** LLS's theorem is applied at modulus `q = n` to the subgroup `H` cut out by a character of conductor `q'` or `p'q'` dividing `n`. Their proof uses "since `q` has no prime factors below `X` we have `S(X, χ) = S(X, χ̃)`". Is there any condition on `H` or on `χ̃` that this use misses?
3. **Section 2.5.** Is the reading of `millerDet` right, in particular that `List.range' 2 (min (millerBound c n) n − 2)` is the integers `2, …, min(millerBound c n, n) − 1`?
4. **The 0.7 constant** (`millerDet_correct_of_GRH_70`). Lean accepts the proof from the hypothesis. No mathematician has read the argument that I know of, and its authors ask that "an expert should confirm novelty".
5. **Bach's Table 1 against `(ln n)²`** (`STUDY.md`, "Is there a tighter bound"): for moduli between `10³` and about `10³¹`, a row of Bach's table gives a smaller limit than `(ln n)²` for subgroups containing −1. Does it apply to the test as it stands?

## 6. Links

### 6.1 The papers the test rests on

| paper | published version | free copy |
|---|---|---|
| G. L. Miller, "Riemann's hypothesis and tests for primality", J. Comput. System Sci. 13 (1976) 300–317 | [doi:10.1016/S0022-0000(76)80043-8](https://doi.org/10.1016/S0022-0000(76)80043-8) | [author's copy](https://www.cs.cmu.edu/~glmiller/Publications/Papers/Mi76.pdf) |
| H. W. Lenstra Jr., "Miller's primality test", Inform. Process. Lett. 8 (1979) 86–88 | [doi:10.1016/0020-0190(79)90149-2](https://doi.org/10.1016/0020-0190(79)90149-2) | [author's copy](https://pub.math.leidenuniv.nl/~lenstrahw/PUBLICATIONS/1979e/art.pdf) |
| E. Bach, "Explicit bounds for primality testing and related problems", Math. Comp. 55 (1990) 355–380 | [doi:10.1090/S0025-5718-1990-1023756-8](https://doi.org/10.1090/S0025-5718-1990-1023756-8) | the AMS page serves the PDF; I read it from the Wayback Machine's capture of that PDF |
| Y. Lamzouri, X. Li and K. Soundararajan, "Conditional bounds for the least quadratic non-residue and related problems", Math. Comp. 84 (2015) 2391–2412 | [doi:10.1090/S0025-5718-2015-02925-1](https://doi.org/10.1090/S0025-5718-2015-02925-1) | [arXiv:1309.3595](https://arxiv.org/abs/1309.3595) (v3 corrects a lemma used only for Theorems 1.2 and 1.3) |

### 6.2 Papers on sharper constants and other tests

- E. Carneiro, M. B. Milinovich, E. Quesada-Herrera and A. P. Ramos, "Fourier optimization, the least quadratic non-residue, and the least prime in an arithmetic progression", Math. Comp. 96 (2025) 927–960, [doi:10.1090/mcom/4154](https://doi.org/10.1090/mcom/4154), [arXiv:2404.08380](https://arxiv.org/abs/2404.08380). The asymptotic constant 0.7615 for one quadratic character.
- Qin and Sun, "Deterministic Primality Testing in Nearly Cubic Time under GRH", [arXiv:2612.17054](https://arxiv.org/abs/2612.17054) (preprint; statements read only).
- Shunia, "Deterministic polynomial-time primality testing with a single binomial congruence", [arXiv:2611.02280](https://arxiv.org/abs/2611.02280) (preprint; statements read only).
- Enge, "FastECPP over MPI", [arXiv:2404.05506](https://arxiv.org/abs/2404.05506) (abstract only).

### 6.3 The proof of GRH, and the records of its checking

- L. Alpöge's note of 20 November 2026: [alpo.ge/remark.pdf](https://alpo.ge/remark.pdf). The archive it links, joined, is 239,275,554 bytes with sha256 `9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc`.
- The community repository: [leanprover-community/riemann-hypothesis](https://github.com/leanprover-community/riemann-hypothesis), used here at commit `f28a764e76a18f68680446bf09682c24d1a8b5c4`.
- A. V. Sutherland's verification record: [math.mit.edu/~drew/grh/](https://math.mit.edu/~drew/grh/); for OpenAI's December proofs, [math.mit.edu/~drew/erh/](https://math.mit.edu/~drew/erh/).
- Banks, an exposition of the proof for Dirichlet L-functions: [arXiv:2612.09198](https://arxiv.org/abs/2612.09198) (sections 1.1, 1.2 and 10 read).
- Liu, a written proof for the zeta function: [arXiv:2611.38136](https://arxiv.org/abs/2611.38136) (cited by Banks; not read).
- OpenAI's December release is cited from Sutherland's page; I have no link to its paper and did not read it.

### 6.4 The Lean projects and the tools

- [MaxFeldman1/Deterministic-Primality-GRH](https://github.com/MaxFeldman1/Deterministic-Primality-GRH) at `06b967aa93bd631fcca4d02b411e4459b2375a16` (Lean v4.33.1, Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`).
- [amrehan/grh-miller](https://github.com/amrehan/grh-miller) at `e3e573a104d39b2f211a68dd5f1b64829942fa6b`; it takes its explicit formula from `anthropics/zeta-23-lean` at `16a5ce41304fcdaea4e0be7c132e1c361dc26da5` (that address now redirects to `anthropics/formal-math`).
- [leanprover/lean4export](https://github.com/leanprover/lean4export) at `15f6055e299ad5b89345e533cc2192f4cc00f659`; [ammkrn/nanoda_lib](https://github.com/ammkrn/nanoda_lib), version 0.4.19 as shipped with Lean v4.35.0 (sha256 of the binary `cbf13950fc4a48f635a0beceeb5ed32dd82568b870cfd081b6391c1f2cf02ba5`).
- [leanprover/con-leche](https://github.com/leanprover/con-leche), the third kernel, at `cd2eceab2e9b10404c663b468639c8aa99d0d1f2` (master) and `5dc36dc15b7bee891a02406b78a8ac816a47baad` (branch `compare`, which has the `--compare` run), built with Lean v4.36.0. These are the two commits Sutherland's page names.
- Sutherland's files used in section 4.6, from [math.mit.edu/~drew/grh/](https://math.mit.edu/~drew/grh/): `solution.ndjson.zst` (7,699,933,588 bytes, sha256 `61a8938ad5f5e57397c1c0e3b954916af546d9004ade01c3555744a681b05381`) and `challenge.ndjson.zst` (46,881,299 bytes, sha256 `c24ef99dab3556a52c7fb886e03cf22a242f3b96f82ae4cc40539e5d2f678ac6`).
- The other Lean projects that state the test, and the libraries that run it, are listed with what was read of each in `STUDY.md` ("The step in Lean", "Who runs it"). Several of those repositories also hold material on integer factoring. That is outside this study and was not read.

Every link above answered on 17 December 2026 (the con-leche repository and Sutherland's files on the 18th, UTC), and each DOI's title and authors were confirmed in the DOI registry. The AMS site refuses scripted requests, so the two AMS pages were confirmed through the registry and not opened.

## 7. How to repeat it

**The Python checks**, in the top-level directory, with Python 3.9 or later and nothing installed (GMP is the system's `libgmp`, loaded through `ctypes`); `compare_flint.py` alone needs `python-flint`:

```
python3 test_miller_grh.py        # the tests of section 3.1 and C7; about a minute; must end "ALL PASSED"
python3 cross_check.py            # against the two helper implementations; half a minute
python3 lenstra_table.py          # the 1971 table, recomputed; about a minute on 8 cores
python3 replay/compare_lean.py    # this implementation's limits beside the Lean definitions'
python3 measure.py                # the timings; 6 minutes; rewrites measure.json
python3 compare_flint.py          # against FLINT's prover; 20 minutes
```

Each exits 0 on success and writes what `*.out` holds. The outputs of 17 December are in `rerun-2026-12-17/`, beside a log of times and exit codes.

**The Lean checks of C3 on one machine** (12 GB is enough if the one heavy module is built alone): `replay/replay.sh`, whose header gives the order, and `replay/nanoda/README.md` for the second kernel. It runs the project's code in a bubblewrap sandbox with no network.

**The direct check of C4 and C5** (section 4.7, part f), on a machine that allows a process more than 220,000 memory mappings (I counted 219,662 in `/proc` while it ran) and has 100 GB of disk to spare: `replay/direct.sh clone`, `fetch`, `THREADS=4 MEM=12G replay/direct.sh intree`, `THREADS=1 MEM=16G replay/direct.sh one`, and then `gm` for the second project, in that order (the script's default cap, 10 GB and two threads, is too small for `one`, whose largest process was 12.1 GB); its header says what each does. Same sandbox, network only in `fetch`; `clone` and the start of `gm` fetch sources with plain `git clone`, outside it. Under the caps named in section 4.7 it took a quarter of an hour to download and verify, three quarters of an hour to compile the project and 40 minutes for the last step; `gm` took 13 minutes to compile the second project and 1 hour 25 minutes for its last step. Nearly all of the last step is reading; on a machine with memory for 94 GB of files it should be much shorter (not measured).

**The Lean checks of C3 to C6 on rented machines**: `replay/colab/README.md`. Four machines, started from gembox with `launch.sh` and emptied by `collect.sh`; every finished step's start, time, exit code and largest process are in `replay/colab/out/<machine>/steps.tsv`, and its command (cut at 400 characters) and output in the file of the same name (a step stopped from outside has only the output file). `replay/colab/compare_1216.py` sets the first machine's outputs beside those of 16 December.

**The proof of GRH itself (C6)**, with one checker: download the two files of section 6.4 from Sutherland's page, check their sha256, build con-leche at branch `compare`, and run `con-leche --compare challenge.ndjson solution.ndjson`. Its peak was 43.7 GiB of memory here (45.8 GiB in his log), and the unpacked file takes 62 GB of disk; 42 minutes on 12 threads here, 3 minutes 23 seconds on his 64. `replay/colab/vm/fetch_export.sh` and `work_export.sh` are those steps. The other kernels on the full export need about 100 GB by his page, which is more than any machine used here has.
