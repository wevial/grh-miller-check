set -u
X=/work/home/x; E=/work/home/lean4export/.lake/build/bin/lean4export
cd /work/repo/lean
LP=$(lake env printenv LEAN_PATH)
cd "$X"
echo "== lean -o Check.olean Check.lean (against the build)"
LEAN_PATH="$LP" lean -o Check.olean Check.lean > check_compile.out 2>&1; echo "exit $? ($(wc -l < check_compile.out) lines of output)"
NAMES="replay_miller_one replay_miller_70 replay_miller_65 replay_bound replay_bound_ge replay_bases replay_sprp replay_decomp DetPrimality.millerDet_correct_of_GRH DetPrimality.millerDet_correct_of_GRH_70 DetPrimality.millerDet_correct_of_GRH_66 DetPrimality.millerDet_correct_of_GRH_65 DetPrimality.millerDetBest_correct_of_GRH DetPrimality.charBound_table_of_GRH DetPrimality.charBound_eventually_of_GRH DetPrimality.charBound_record_tight_of_GRH DetPrimality.subgroupBound_table_of_GRH DetPrimality.subgroupBound_eventually_of_GRH DetPrimality.bachBoundComposite_one_ge_3000_of_GRH"
echo "$NAMES" | tr ' ' '\n' > names.txt
echo "== lean4export Check -- $(wc -l < names.txt) names"
LEAN_PATH="$LP:$X" "$E" Check -- $NAMES > main.export 2> export.err; echo "exit $?"
head -c 400 export.err
echo "export: $(stat -c %s main.export) bytes, $(wc -l < main.export) lines"
