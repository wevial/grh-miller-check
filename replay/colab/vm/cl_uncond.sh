#!/bin/bash
# Added on 18 December while `uncond` was running, as the last thing its work script does.
#
# What it answers to.  The step `bridge` of work_uncond.sh failed: `import Main` loads about 164,000
# compiled files, Lean maps each one into memory, and a Colab machine allows a process 65,530 mappings
# (vm.max_map_count; /proc/sys is read-only there, so it stays).  No Lean process on this machine can
# hold the whole proof of GRH.  So the files that plug the proof into the test are compiled here against
# a stand-in for `Main`: a module of that name which declares the two statements they use as axioms.
# What comes out is a "challenge" in the sense of Sutherland's record: every definition and proof of
# the test, resting on one unproved statement, `LFunction_eq_zero_re : DirichletLZerosOnLine`.
#   - Lean's kernel (leanchecker) and nanoda check it here, with that one axiom allowed.
#   - It is exported (one file for each of the two projects) and sent to machine `export`, where con-leche's --compare run checks it against
#     the published export of the real proof ("axiom ... justified by the solution").
#   - Last, con-leche reads the compiled files directly, with the REAL `Main` of the community cache on
#     its search path in place of the stand-in.  It reads files itself and checks every constant it
#     loads, so a file compiled against the stand-in is checked against the real theorem.  That run
#     goes through the whole proof as the cache holds it; this machine has 51 GB and it may not fit.
. "$K/cl_lib.sh"
export LEAN_NUM_THREADS=$TH
note "second half starts"
cd /work/rh
L=/work/rh/.lake/build/lib/lean
LPL=$(lake env printenv LEAN_PATH)           # the tree's search path, without Lean's own library
S=$X/stub; B=$X/b2
mkdir -p "$S" "$B"
cp "$N" "$H/nanoda_bin" 2>/dev/null

cat > "$S/Main.lean" <<'EOF'
import Statements

/-!
A stand-in, mine, for the root module `Main` of the November 2026 proof.  The real one proves these
two statements; this one assumes them, so that files which use them can be compiled and exported
without loading the 164,000 modules of the proof.  The statements are copied from the real `Main.lean`.
-/

axiom riemannHypothesis : RiemannHypothesis
axiom LFunction_eq_zero_re : DirichletLZerosOnLine
EOF
if [ ! -e "$O/stub_ucheck.out" ]; then       # not yet done by an earlier run of this script (see `early` below)
  step stub_main 3600 sh -c "cd $S && LEAN_PATH='$LPL' lean -o Main.olean Main.lean && ls -l Main.olean && sha256sum Main.lean"
  cp /work/repo/grh-bridge/GRHBridge.lean "$K/UCheck.lean" "$B"/
  step stub_bridge 21600 sh -c "cd $B && sha256sum GRHBridge.lean && LEAN_PATH='$S:$LPL' lean -o GRHBridge.olean GRHBridge.lean"
  step stub_ucheck 21600 sh -c "cd $B && LEAN_PATH='$S:$LPL' lean -o UCheck.olean UCheck.lean"
fi
for n in millerDet_correct millerDetBits_correct sqrtModDet_correct sqrtModDet_isSome_iff charBound_table charBound_eventually \
         subgroupBound_eventually millerDet_70_correct millerDetBest_correct charBound_record charBound_record076 \
         charBound_record_tight garden_miller_one garden_miller_70 garden_miller_best; do echo "s:$n"; done > "$B/names_tests.txt"
GM=no
if [ "${1:-}" != early ] && [ -e "$L/GRHMiller/MillerTest.olean" ]; then      # the other project, if its build above succeeded
  step stub_gm 21600 sh -c "LEAN_PATH='$S:$LPL' lean -o $B/Unconditional.olean src/Unconditional/Unconditional.lean"
  [ -e "$B/Unconditional.olean" ] && GM=yes
  for n in dirichletLZerosOnLine bach exists_miller_witness_lt prime_iff_no_miller_witness_lt small_ne_one small_nonresidue \
           prime_iff_no_small_miller_witness prime_iff_no_miller_witness_le_cutoff millerPrime_iff abelian_dedekindZeta_RH; do echo "s:$n"; done > "$B/names_gm.txt"
fi
note "the other project's file compiled against the stand-in: $GM"
AX='"propext","Quot.sound","Classical.choice","LFunction_eq_zero_re"'
challenge() {        # $1: tests or gm; $2: the modules.  Exports their theorems, checks the export twice, packs it.
  step "stub_leanchecker_$1" 21600 sh -c "cd $B && LEAN_PATH='$S:$LPL:$B' stdbuf -oL -eL leanchecker -v $2"
  step "stub_export_$1" 21600 sh -c "cd $B && LEAN_PATH='$S:$LPL:$B' $E/lean4export-file names_$1.txt $2 > challenge_$1.ndjson && sha256sum challenge_$1.ndjson && stat -c '%s bytes' challenge_$1.ndjson && grep -c '^{\"axiom\"' challenge_$1.ndjson"
  [ -s "$B/challenge_$1.ndjson" ] || return 1
  printf '{"use_stdin":false,"export_file_path":"%s","permitted_axioms":[%s],"unpermitted_axiom_hard_error":true,"nat_extension":true,"string_extension":true,"num_threads":%s,"pp_declars":[],"pp_to_stdout":true,"print_success_message":true}' "$B/challenge_$1.ndjson" "$AX" "$TH" > "$B/challenge_$1.cfg.json"
  cfg "$B/challenge_$1.ndjson" > "$B/challenge_$1.strict.cfg.json"
  step "stub_nanoda_strict_$1" 14400 "$H/nanoda_bin" "$B/challenge_$1.strict.cfg.json"    # must refuse: the stand-in's axiom is not one of the three
  step "stub_nanoda_$1" 14400 "$H/nanoda_bin" "$B/challenge_$1.cfg.json"
  step "fp_challenge_$1" 7200 python3 -I "$K/export_fingerprint.py" table "$B/challenge_$1.ndjson" "$O/fp_challenge_$1.tsv"
  # it leaves through /work/out, compressed; gembox passes it on to machine `export`
  step "stub_pack_$1" 7200 sh -c "xz -T$TH -3 -c $B/challenge_$1.ndjson > /work/out/challenge_$1.ndjson.xz.part && mv /work/out/challenge_$1.ndjson.xz.part /work/out/challenge_$1.ndjson.xz && ls -l /work/out/challenge_$1.ndjson.xz && sha256sum /work/out/challenge_$1.ndjson.xz"
}
[ -e "$O/stub_pack_tests.out" ] || challenge tests "GRHBridge UCheck"
# `cl_uncond.sh early` was started by hand as soon as this script existed, beside the steps of
# work_uncond.sh that were still running, so that machine `export` would have the first challenge sooner.
[ "${1:-}" = early ] && { note "early part ends"; touch "$O/early.done"; exit 0; }
[ "$GM" = yes ] && challenge gm "Unconditional"

# --- con-leche on compiled files ---
cl_ready || { note "con-leche's source was not put on the machine"; exit 0; }
cl_build master || { note "con-leche did not build"; exit 0; }
step cl_help 600 "$CLB" --help
cl_control
J="--jobs=$TH --progress=10%"
# 1. the conditional theorems, from the project compiled in this tree
step cl_cond 14400 "$CLB" $J --olean --search-path="$LPL:$CORE" \
  --constant=DetPrimality.millerDet_correct_of_GRH --constant=DetPrimality.millerDet_correct_of_GRH_70 \
  --constant=DetPrimality.millerDetBest_correct_of_GRH -- DetPrimality
# 2. the theorems with no hypothesis, against the real Main of the community cache
step cl_real 43200 "$CLB" $J --olean --search-path="$LPL:$CORE:$B" \
  --constant=millerDet_correct --constant=millerDet_70_correct --constant=millerDetBest_correct \
  --constant=garden_miller_one --constant=garden_miller_70 --constant=garden_miller_best -- GRHBridge UCheck
[ "$GM" = yes ] && step cl_real_gm 43200 "$CLB" $J --olean --search-path="$LPL:$CORE:$B" \
  --constant=millerPrime_iff --constant=exists_miller_witness_lt -- Unconditional
step mem 600 sh -c "free -g | head -2; cat /proc/sys/vm/max_map_count"
note "second half ends"
