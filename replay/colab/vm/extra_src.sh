#!/bin/bash
# Added on 18 December while `src` was running.  Its comparison of constants found five modules of
# Mathlib where the copy compiled here and the cached copy do not hold the same constants, and the
# tool then said only how many each holds.  CompareOleans.lean now names them; this runs it again,
# on the modules whose bytes differ and on every module, beside the rest of work_src.sh, which was
# given a line that waits for extra.done.
. "$K/lib.sh"
export LEAN_NUM_THREADS=4
cd /work/repo/lean
R=/work/ref/mathlib/lib/lean; M=.lake/packages/mathlib/.lake/build/lib/lean
step cache_only 3600 sh -c "( cd $R && find . -name '*.olean' | sort ) > $X/ref_list.txt; ( cd $M && find . -name '*.olean' | sort ) > $X/new_list.txt; wc -l $X/ref_list.txt $X/new_list.txt; echo 'compiled files in the cache with no counterpart compiled here:'; comm -23 $X/ref_list.txt $X/new_list.txt; echo 'compiled here with no counterpart in the cache:'; comm -13 $X/ref_list.txt $X/new_list.txt"
step cmp_detail_mathlib 28800 lean --run "$K/CompareOleans2.lean" "$R" "$M" "$O/differ_mathlib.txt"
step cmp_detail_all_mathlib 28800 lean --run "$K/CompareOleans2.lean" "$R" "$M" "$X/all_mathlib.txt"
touch "$O/extra.done"
note "extra end"
