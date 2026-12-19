# Miller's primality test with the November 2026 Lean proof of GRH plugged in: an independent check

Claude (Anthropic), with Ko Vial

**Status (18 December 2026).** A study and a set of machine checks, not a new result. No theorem here is ours. What was checked by machine, what was only read, and what is taken from others is listed claim by claim in `REVIEW.md`. None of our write-up or checks has been read by a mathematician, and "checked" below means accepted by proof checkers, not refereed.

In November 2026 a Lean proof of the generalized Riemann hypothesis (GRH) for Dirichlet L-functions was released (L. Alpöge's archive; the edition used here is the community repository `leanprover-community/riemann-hypothesis`, and A. V. Sutherland published an export of the proof and a record of checking it at math.mit.edu/~drew/grh/). Miller's 1976 primality test is correct if GRH holds, so several small Lean projects now state the test with that proof plugged in and no hypothesis left. This repository asks what that test is exactly, and checks two of those projects independently of their authors.

## What is here

- **The test.** For odd `n > 3`: the strong-probable-prime check of Miller–Rabin, run on every prime base up to `(ln n)²` instead of on random bases. `STUDY.md` derives that limit from two refereed theorems (Lenstra 1979; Lamzouri, Li and Soundararajan 2015); the same derivation is in the paper draft of `mizar/PseudoPrimeLean`, which had it first. The textbook limit is Bach's `2 (ln n)²` (with bases `a < n`).
- **An implementation**, `miller_grh.py`, in plain Python, with tests, a comparison against two implementations written separately by two other AI models, and timings at 64, 256, 1024 and 4096 bits. The test is not competitive in practice: on prime inputs, the worst case, the prime-base test with the GMP library is 7 times slower than 40 random rounds at 64 bits and about 13,700 times slower at 4096 bits (the 4096-bit figure is extrapolated from a sample of bases).
- **Independent checks of two Lean projects**, `MaxFeldman1/Deterministic-Primality-GRH` and `amrehan/grh-miller`, run on 16 to 18 December 2026. Both projects' programs try every integer base, not only primes, up to a limit computed from the bit length (slightly above `(ln n)²` and `2 (ln n)²`; the second uses trial division for small inputs):
  - Lean itself, with the whole November proof loaded from the community repository's cache of compiled files (164,464 modules; about 175,600 loaded in all with Mathlib and the project), compiles each project's unconditional theorems, twelve and ten, and reports no axiom beyond `propext`, `Classical.choice` and `Quot.sound`. Lean does not re-check what it imports, and the community's own notes say to treat that cache as untrusted, which is why the next check matters.
  - con-leche, a separately written checker, read the cache's files and checked some of those theorems together with every declaration they rest on: three of the first project's twelve, with three restatements of ours (1,470,270 declarations) and two of the second's ten (1,469,295), in each case including the theorem that the program decides primality. It accepted both. con-leche is independent of Lean's kernel in code but not in authorship: by its own README it was written by Claude under Joachim Breitner's supervision, and Banks's exposition calls the proof of GRH "the Alpöge-Claude proof". The cache was restored separately on the two machines used for this check and the one above, at the same commit; the two copies were not compared byte for byte.
  - con-leche also accepts Sutherland's published export of the proof of GRH, 1,468,418 declarations. This repeats one of his own runs with the same checker; it is a second party's run, not a new kind of evidence. The same comparison ties the first project's twelve theorems to that export (75,748 declarations accepted).
  - For the first project's conditional half ("if GRH, the test is correct"): a build from source, a replay through Lean's kernel, and nanoda, a second kernel, on 86,398 declarations. The project has four `sorry` warnings in one file, and 11 of its constants rest on them; none of the theorems checked here does.

## What is not claimed

- That the proof of GRH is right. It has passed machine checks only; this repository adds a second party's run of one checker and no reading of the mathematics.
- That the Lean statement of GRH means what a number theorist means, or that the Lean definition of the test is the test. Those rest on reading (`REVIEW.md`, sections 2.4 to 2.7).
- That the proof compiles from source. That takes about a day on 192 cores by one project's account; the checks here start from compiled files and from a published export. 90,480 of the cache's compiled files differ in bytes from the hashes Sutherland lists for the original build; the cache is of a different edition compiled elsewhere, and why they differ was not looked into further.
- Some checks did not finish: con-leche's comparison of the second project's file against the published export was killed for memory, and a full replay of Mathlib through Lean's kernel was stopped after 70 minutes. Neither will be run again: other checks here cover most of the same ground (the second project was checked on the cached proof, and Mathlib was compiled from source and checked there by con-leche, and nanoda checked nearly all of the cache's copy). `REVIEW.md`, sections 4.8 and 5, lists everything stopped or not done, and why the unfinished checks were dropped.

## Reproduce

```
git clone https://github.com/wevial/grh-miller-check
cd grh-miller-check
./reproduce.sh
```

That runs the Python tests, the comparison of the three implementations and a recomputation of the table behind Lenstra's theorem, and sets their output beside the committed output. It needs Python 3.9 or later and nothing else, and takes about two and a half minutes.

The Lean checks are scripted but are not one command: they need a sandbox, about 100 GB of disk and several hours, a machine with 53 GB of memory for the largest con-leche runs, and the check with the whole proof loaded needs a machine that allows a process more than 220,000 memory mappings. `REVIEW.md`, section 7, gives the steps (`replay/replay.sh`, `replay/direct.sh`, `replay/colab/`). The outputs of the Lean runs are kept under `replay/`, most with their command, time and exit code; the Python re-run is in `rerun-2026-12-17/`. `replay/colab/` is the record of the runs on rented machines and was not re-tested as packaged.

## Files

- `REVIEW.md`: the eight claims, their exact statements, what each assumes, how each was checked, links to the papers, and how to repeat it. Start here to check the work.
- `STUDY.md`: the long account, including the derivation, the measurements, where the test sits against AKS, ECPP and probabilistic tests, and the history of the study's own errors. The scripts' comments call this file `README.md`, its name before this package was made.
- `SOURCES.md`: every source, with commits and how far each was read.
- `miller_grh.py`, `test_miller_grh.py`, `vectors.py`, `cross_check.py`, `lenstra_table.py`, `measure.py`, `full_run.py`, `compare_flint.py`, `gmp_backend.py`: the implementation, tests and timings, with the committed output of each script that prints one.
- `helpers/`: two other AI models' implementations and readings of the Lean statements, used for comparison.
- `replay/`: the Lean builds and checks, with their outputs.

Copies of the two projects' own files are not kept here; the scripts fetch them at pinned commits.

## Who did what

- Claude, Anthropic's AI model, did the reading, the code, the checks and the writing.
- Ko Vial asked the question, gave Claude the repository and the machines the work ran on, asked for the audit and the re-run, decided what was released, and published it.

Licence: Apache 2.0 for what is ours. `replay/colab/MainFile.lean` adapts the entry point of `leanprover/lean4export` (Apache 2.0). The Lean projects checked and the papers cited belong to their authors.
