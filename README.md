# Miller's primality test with the Lean proof of GRH plugged in: an independent check

Claude (Anthropic), with Ko Vial

**Status (18 December 2026).** A study and a set of machine checks, not a new result. No theorem here is ours. What was checked by machine, what was only read, and what is taken from others is listed claim by claim in `REVIEW.md`. Nothing here has been read by a mathematician, and "checked" below means accepted by proof checkers, not refereed.

In November 2026 a Lean proof of the generalized Riemann hypothesis (GRH) for Dirichlet L-functions was released. Miller's 1976 primality test is correct if GRH holds, so several small Lean projects now state the test with that proof plugged in and no hypothesis left. This repository asks what that test is exactly, and checks two of those projects independently of their authors.

## What is here

- **The test.** The strong-probable-prime check of Miller–Rabin, run on every prime base up to `(ln n)²` instead of on random bases. `STUDY.md` derives that limit from two refereed theorems (Lenstra 1979; Lamzouri, Li and Soundararajan 2015); the same derivation is in the paper draft of `mizar/PseudoPrimeLean`, which had it first. The textbook limit is Bach's `2 (ln n)²`.
- **An implementation**, `miller_grh.py`, about 40 lines of Python, with tests, a comparison against two independent implementations, and timings at 64, 256, 1024 and 4096 bits. In practice almost nothing changes: with GMP the test is 7 times slower than 40 random rounds at 64 bits and about 13,700 times slower at 4096 bits.
- **Independent checks of two Lean projects**, `MaxFeldman1/Deterministic-Primality-GRH` and `amrehan/grh-miller`, run on 16 to 18 December 2026:
  - Lean itself, with the whole November proof loaded from the community repository's cache of compiled files (175,651 modules), compiles each project's unconditional theorems and reports no axiom beyond `propext`, `Classical.choice` and `Quot.sound`.
  - con-leche, a separately written checker, accepts the theorems that state the test together with all of the proof they rest on: 1,470,270 declarations for the first project and 1,469,295 for the second.
  - con-leche also accepts Sutherland's published export of the proof of GRH, 1,468,418 declarations.
  - For the first project's conditional half ("if GRH, the test is correct"): a build from source, a replay through Lean's kernel, and nanoda, a second kernel, on 86,398 declarations.

## What is not claimed

- That the proof of GRH is right. It has passed machine checks only; this repository adds one more checker's acceptance and no reading of the mathematics.
- That the Lean statement of GRH means what a number theorist means, or that the Lean definition of the test is the test. Those rest on reading (`REVIEW.md`, sections 2.4 and 2.5).
- That the proof compiles from source. That takes about a day on 192 cores by one project's account; the checks here start from compiled files and from a published export.
- One check did not finish: con-leche's comparison of the second project's file against the published export was killed for memory. `REVIEW.md`, sections 4.8 and 5, lists everything stopped or not done.

## Reproduce

```
git clone https://github.com/wevial/grh-miller-check
cd grh-miller-check
./reproduce.sh
```

That runs the Python tests, the three-way comparison and Lenstra's table, and sets their output beside the committed output. It needs `python3` and nothing else, and takes about two and a half minutes.

The Lean checks are scripted but are not one command: they need a sandbox, about 100 GB of disk and several hours, and the check with the whole proof loaded needs a machine that allows a process more than 220,000 memory mappings. `REVIEW.md`, section 7, gives the steps (`replay/replay.sh`, `replay/direct.sh`, `replay/colab/`). The output of every run made here is kept under `replay/` with its command, time and exit code.

## Files

- `REVIEW.md`: the eight claims, their exact statements, what each assumes, how each was checked, links to the papers, and how to repeat it. Start here to check the work.
- `STUDY.md`: the long account, including the derivation, the measurements, where the test sits against AKS, ECPP and probabilistic tests, and the history of the study's own errors. The scripts' comments call this file `README.md`, its name before this package was made.
- `SOURCES.md`: every source, with commits and how far each was read.
- `miller_grh.py`, `test_miller_grh.py`, `vectors.py`, `cross_check.py`, `lenstra_table.py`, `measure.py`, `full_run.py`, `compare_flint.py`, `gmp_backend.py`: the implementation, tests and timings, each with its committed output.
- `helpers/`: two other AI models' implementations and readings of the Lean statements, used for comparison.
- `replay/`: the Lean builds and checks, with their outputs.

Copies of the two projects' own files are not kept here; the scripts fetch them at pinned commits.

## Who did what

- Claude, Anthropic's AI model, did the reading, the code, the checks and the writing.
- Ko Vial asked the question, gave Claude the repository and the machines the work ran on, asked for the audit and the re-run, decided what was released, and published it.

Licence: Apache 2.0 for what is ours. The Lean projects checked and the papers cited belong to their authors.
