# A second kernel: nanoda on exports of the build (2026-12-16)

**Where this stands.** Done. nanoda 0.4.19, a checker for Lean's logic written in Rust, accepts the correctness theorems of `Deterministic-Primality-GRH` at `06b967a` together with everything they depend on: 77,070 constants, 66,310 of them Mathlib's and 2,741 the project's. It also accepts every theorem that the project's own audit scripts name and that rests on the standard axioms: 81,945 constants, 7,049 of them the project's, out of the 11,226 the project declares. The only axioms in either set are `propext`, `Quot.sound` and `Classical.choice`. It rejects a forged theorem, and it refuses the five theorems that rest on `sorry`. This checks the step from GRH to the test, as the rest of `replay/` does, and nothing about GRH.

## What was run

All of it in the sandbox of `../replay.sh`, with no network, on the build described in `../build.log`. Times are wall-clock; memory is the peak systemd records for the sandbox.

| output (script) | what | result | time, memory |
|---|---|---|---|
| `export_build.out` | lean4export at `15f6055` (tag `v4.33.0`), built with the v4.33.1 toolchain | 6 jobs, exit 0 | 9 s, 1.4 GB |
| `control.out` (`ctl.sh`) | export `ctl_true` from `../CtlGood.lean` and `ctl_false` from `../CtlBad.lean`, nanoda on each | accepts the first (exit 0); rejects the second (exit 101, "assertion failed: self.def_eq(u, v)") | 2 s |
| `export.out` (`export.sh`) | compile `../Check.lean` as a module, then export the 19 names of `names.txt` with what they depend on | `main.export`, 814,019,659 bytes | 62 s, 4.7 GB |
| `main.out` | nanoda on `main.export` | "Checked 77070 declarations with no errors", exit 0 | 2 min 13 s, 2.7 GB |
| `export2.out` (`export2.sh`) | export the 130 names of `names_audit.txt`, and separately the 5 of `names_sorry.txt` | `audit.export`, 997,525,343 bytes; `sorry.export`, 487,629,746 bytes | 82 s, 2.6 GB |
| `audit.out` | nanoda on `audit.export` | "Checked 81945 declarations with no errors", exit 0 | 32 min 40 s, 3.6 GB |
| `sorry.out` | nanoda on `sorry.export` | refuses it: "export file declares unpermitted axiom "sorryAx"", exit 1 | 3 s |
| `export_count.out` (`export_count.py`) | count the constants in each export file | 77,070 and 81,945, the numbers nanoda reports | 10 to 15 s each |
| `origins.out` (`Origins.lean`, `origins.sh`) | walk the same dependencies inside Lean, and ask Lean which module declares each constant | 77,070 and 81,945 again, kind by kind; the module counts below | 30 s, 1.3 GB |

So three programs agree on the count. lean4export wrote 77,070 constants for the 19 names: 59,444 theorems, 13,808 definitions, 1,215 inductive types with 1,328 constructors and 1,217 recursors, 51 opaque constants, 4 quotient primitives and 3 axioms. nanoda reports 77,070 checked. A separate walk of the dependencies inside Lean finds the same eight counts. The same holds at 81,945. The agreement is on numbers: nanoda prints only a total, and nothing here compares names. The walk inside Lean follows lean4export's rule on the same compiled files, so it shows how the total is made up and that the rule was followed. It does not show that the export is faithful to those files.

The exports are not kept. Their sha256: `main.export` `56912ea9a0dc3ad25c03c06e38583a198440c926c629833797ce694cfbcfd47f`, `audit.export` `a862c4861a9d6f6bead7cf07aeaa55c074592bcd0d0b4cedc7d646695eb93303`, `sorry.export` `cd9ecb6dac5ead58f57cd760d3726404d71fda1f73dc2da81ea3b43e7dc33ec7`.

## The names

- `names.txt`, 19 names. The three correctness theorems as `Check.lean` restates them, with GRH written out as a hypothesis and `Nat.Prime` in the conclusion (`replay_miller_one`, `replay_miller_70`, `replay_miller_65`). Its five lemmas about the limit, the bases and the strong test. And eleven of the project's theorems: `millerDet_correct_of_GRH` and its versions at 0.7, 0.66 and 0.65, the combined test, three bounds for characters, two for subgroups, and `bachBoundComposite_one_ge_3000_of_GRH`.
- `names_audit.txt`, 130 names, the 19 among them. The 121 theorems that the project's six audit scripts ask about and that rest on the standard axioms (`../audit.out`, `../audit_other.out`); `millerDet_correct_of_GRH_66`, which those scripts leave out; and the eight of mine.
- `names_sorry.txt`, the five theorems for which Lean lists `sorryAx`.

`main.out` prints the nineteen statements as nanoda holds them, with every notation unfolded. That is one more way to read them. `replay_miller_one` there has as its hypothesis "for all `N`, `χ`, `s`: `0 < re s`, `re s < 1` and `L(χ, s) = 0` give `re s = 1/2`", and as its conclusion `millerDet 1 n = true ↔ Nat.Prime n`.

## What the checked sets draw on

From `origins.out`. The project builds 176 modules. 173 of them declare something: 11,226 constants in all, by Lean's count, which includes the ones Lean generates itself.

**The 19 names: 77,070 constants.**

- 74,319 are from 2,301 modules outside the project: Mathlib 66,310, Lean's core library (`Init`) 7,815, Batteries 189, Aesop 3, Std 2.
- 2,741 are the project's, and 10 are `Check.lean`'s.
- The project's come from 84 of those 173 modules: 75 of the 103 under `Bach/`, all six under `Miller/` that declare anything, and `EndToEnd`, `LogTwo` and `Statements`.
- Nothing comes from `Barrier/` (48 modules), `Complexity/` (7), `TonelliShanks/` (3), `Characters/` (1), `Interfaces`, `CompositeInterface`, or 28 of the `Bach/` modules. `Bach/ConstPsiOneGrid2`, the file of certificates that took nearly 12 GB to compile, is one of the 28. So are `ConstPsiOneGrid` and five files of `R13`/`R14` certificates.
- The modules that declare the 19 names, together with everything they import, directly or through others, are 109 of the 176. `Bach/ConstPsiOneGrid2` is not one of them. So a build of the correctness theorems alone would skip the file that needed the most memory here. I did not try such a build.

**The 130 names: 81,945 constants.**

- 7,049 are the project's, from 162 of the 173 modules. The other 4,177 of its constants have been through Lean's kernel only. None of the 11,226 is marked unsafe, so an export could hold any of them.
- The 11 modules it does not touch: seven under `Complexity/`, `Barrier/Nehari`, `Bach/R14CertB3m19`, `Bach/R14CertB3p3m33` and `TonelliShanks/Examples`.

## Tools

- `nanoda_bin` 0.4.19 (`ammkrn/nanoda_lib`), the binary that ships in the Lean v4.35.0 toolchain. Here it is a copy kept on gembox, the 27 GB shared Linux machine the study was written on, sha256 `cbf13950fc4a48f635a0beceeb5ed32dd82568b870cfd081b6391c1f2cf02ba5`. It was first used there on 12-08, for other work, and made to reject corrupted exports then.
- lean4export is `leanprover/lean4export` at `15f6055`, the tag for v4.33.0 and the commit used before in that other work. Cloned without credentials, built in the sandbox. The export format is 3.1.0.
- The three `*.cfg.json` files are nanoda's configuration as run: the three standard axioms permitted, any other axiom a hard error, the Nat and String extensions on.
- `Origins.lean` is mine. It follows lean4export's rule for what a constant depends on, which is why its counts can be compared with the export's.

## What this adds, and what it does not

Lean's own kernel had checked the project's declarations twice, at compile time and in the replay (`../leanchecker.out`), and both times it took Mathlib's compiled files as given. nanoda is a separate program by other authors. It checks every constant in an export from the axioms up. For the correctness theorems that includes 66,310 constants of Mathlib, so if one of those had no valid proof behind it, that would now be caught. The rest of Mathlib is not in the export and was not checked.

What it still rests on:

- nanoda being right. A second implementation makes a shared mistake less likely, not impossible. Its built-in arithmetic on numerals was on, as it is in Lean's kernel, and this project leans on it: `decide +kernel` is on 748 lines of its source.
- lean4export writing out what the compiled files hold.
- Lean's elaborator having turned the source into these terms. nanoda checks terms, not source text.
- The definitions being the intended ones. A kernel checks a proof against a statement. It cannot tell that a definition was changed.
- The statement meaning what it is read to mean.

## Two false starts

- `lean -o` refuses a source file outside its root directory, which is the working directory unless it is told otherwise ("input file '/work/home/Check.lean' must be contained in root directory (/work/repo/lean/)"). So `Check.lean` was copied beside the exports and compiled there. Compiled that way it prints the same 86 lines as `../check.out`.
- nanoda does not create the file named by `pp_output_path`, and stops if it is missing ("Failed to open pretty printer destination file: Os { code: 2, kind: NotFound, … }"). The statements go to standard output instead.

## To repeat it

With the build in place:

1. Clone lean4export at the tag into the sandbox's scratch home and build it: `replay.sh sh sh -c 'cd /work/home/lean4export && lake build'`.
2. Copy `nanoda_bin` into the scratch home. Put the scripts, the three name lists, the three `cfg.json` files, `Origins.lean` and `Check.lean` in `/work/home/x`, and the two control modules, compiled, in `/work/home/ctl`.
3. `replay.sh sh bash /work/home/x/ctl.sh`
4. `replay.sh sh bash /work/home/x/export.sh`, then `MEM=12G replay.sh sh /work/home/nanoda_bin /work/home/x/main.cfg.json`
5. `replay.sh sh bash /work/home/x/export2.sh`, then the same nanoda command with `audit.cfg.json` and with `sorry.cfg.json`.
6. `python3 -I export_count.py` on the exports, from outside the sandbox, and `replay.sh sh bash /work/home/x/origins.sh`.
