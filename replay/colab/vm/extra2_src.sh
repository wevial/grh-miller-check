#!/bin/bash
# Added on 18 December while `src` was running: the constants that differ between the cached Mathlib
# and the one compiled here, printed from both copies (ShowConst.lean).
. "$K/lib.sh"
export LEAN_NUM_THREADS=2
cd /work/repo/lean
R=/work/ref/mathlib/lib/lean; M=.lake/packages/mathlib/.lake/build/lib/lean
S="lean --run $K/ShowConst.lean $R $M"
step show_take_eq_2 3600 $S Mathlib/Combinatorics/SimpleGraph/Walk/Operations SimpleGraph.Walk.take.eq_2 SimpleGraph.Walk.take SimpleGraph.Walk.take.eq_1
step show_others 3600 sh -c "$S Mathlib/Algebra/MvPolynomial/Rename MvPolynomial.coeff_killCompl; $S Mathlib/Computability/PartrecCode Nat.Partrec.Code.evaln_mono._f Nat.Partrec.Code.evaln_mono; $S Mathlib/Algebra/Homology/BifunctorHomotopy HomologicalComplex.mapBifunctorMapHomotopy.comm₁; $S Mathlib/RingTheory/MvPolynomial/MonomialOrder MonomialOrder.sPolynomial_decomposition"
note "extra2 end"
