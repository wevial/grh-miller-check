#!/bin/bash
# Machine "export": con-leche on the published export of the November proof, the way Sutherland's page
# says to repeat his fastest independent check ("It needs about 50 GB of RAM and took under four
# minutes on 64 threads").  First the files against the hashes his page prints, then the checker on a
# control, then the two runs his record has: the proof against the challenge's five statements
# (branch compare), and the plain check of every declaration (master).  As nobody, under the filter.
. "$K/cl_lib.sh"
cd /work/dl
note "work start, $TH threads"
cat > "$X/expected.sha256" <<'EOF'
61a8938ad5f5e57397c1c0e3b954916af546d9004ade01c3555744a681b05381  solution.ndjson.zst
c24ef99dab3556a52c7fb886e03cf22a242f3b96f82ae4cc40539e5d2f678ac6  challenge.ndjson.zst
5ea74b912147c5c93cc2b6d70cc727cf908df2f62ac6a20480a3fa02f6be244e  solution.ndjson
bd484ac9886a96f26b1d9a7a59ebd45b7a70d102c015d4f31f9302bbdd6ab2b9  challenge.ndjson
EOF
step sha_packed 7200 sh -c "head -2 $X/expected.sha256 | sha256sum -c -; stat -c '%n %s bytes' solution.ndjson.zst challenge.ndjson.zst; grep -e ' solution.ndjson.zst' -e ' challenge.ndjson.zst' SHA256SUMS"
step unpack 14400 sh -c "zstd -d --long=30 -f -q solution.ndjson.zst -o solution.ndjson && zstd -d --long=27 -f -q challenge.ndjson.zst -o challenge.ndjson; echo \"zstd exit \$?\"; stat -c '%n %s bytes' solution.ndjson challenge.ndjson"
step sha_unpacked 14400 sh -c "tail -2 $X/expected.sha256 | sha256sum -c -"
step export_head 600 sh -c "head -c 300 solution.ndjson; echo; head -c 300 challenge.ndjson; echo; cat comparator.json"
# one line of hashes for each constant of the challenge, to set beside the constants of our own exports
step fp_challenge 7200 python3 -I "$K/export_fingerprint.py" table challenge.ndjson "$O/fp_challenge.tsv"

cl_build master
cl_build compare
step cl_help_master 600 "$CLB" --help
step cl_help_compare 600 "$CLC" --help
cl_control
J="--jobs=$TH"
# the challenge alone: its five proofs are `sorry`, so a checker that accepted it would be telling us nothing
step cl_challenge_alone 7200 "$CLB" $J --progress=25% challenge.ndjson
step cl_compare 43200 "$CLC" $J --progress=5% --compare challenge.ndjson solution.ndjson
step mem 600 sh -c "free -g | head -2; nproc"

# The tests' own theorems against the published proof.  Machine `uncond` makes two "challenge" files
# (vm/cl_uncond.sh): every definition and proof of the two projects' tests with no hypothesis, resting
# on one axiom, LFunction_eq_zero_re.  con-leche's --compare run accepts a challenge only if the
# solution proves each axiom the challenge assumes.  gembox passes the files on into $K (relay.sh).
for i in $(seq 1 480); do [ -s "$K/challenge_tests.ndjson.xz" ] && break; sleep 30; done      # up to 4 hours
for c in tests gm; do
  [ "$c" = gm ] && for i in $(seq 1 360); do [ -s "$K/challenge_gm.ndjson.xz" ] || [ -e "$K/no_gm" ] && break; sleep 30; done
  [ -s "$K/challenge_$c.ndjson.xz" ] || { note "no challenge_$c arrived"; continue; }
  step "unpack_$c" 3600 sh -c "xz -dc $K/challenge_$c.ndjson.xz > challenge_$c.ndjson && sha256sum challenge_$c.ndjson && stat -c '%s bytes' challenge_$c.ndjson"
  step "cl_${c}_alone" 7200 "$CLB" $J --progress=25% "challenge_$c.ndjson"       # must be refused: its axiom is not one of the three
  step "cl_${c}_compare" 43200 "$CLC" $J --progress=5% --compare "challenge_$c.ndjson" solution.ndjson
done

# Last, because it takes hours and nothing waits for it: one line of hashes for every constant of the
# published proof (the table is large and stays on the machine), set beside the tables of our own
# exports that gembox has sent (fp_cond_*.tsv from machine `cond`, fp_challenge_*.tsv from `uncond`).
# On 18 December these lines were added to the script while it ran, and the run's step names end in
# `_late` (the first place they stood in was skipped with rt.py's defer).
step fp_solution_late 43200 python3 -I "$K/export_fingerprint.py" table solution.ndjson "$X/fp_solution.tsv"
for t in main audit; do
  [ -s "$K/fp_cond_$t.tsv" ] && step "fp_ours_${t}_in_solution_late" 7200 python3 -I "$K/export_fingerprint.py" diff "$K/fp_cond_$t.tsv" "$X/fp_solution.tsv" 60
done
step fp_challenge_in_solution_late 7200 python3 -I "$K/export_fingerprint.py" diff "$O/fp_challenge.tsv" "$X/fp_solution.tsv" 60
for c in tests gm; do
  [ -s "$K/fp_challenge_$c.tsv" ] && step "fp_${c}_in_solution" 7200 python3 -I "$K/export_fingerprint.py" diff "$K/fp_challenge_$c.tsv" "$X/fp_solution.tsv" 60
done
# The plain check of every declaration with the released build (master).  The compare runs above have
# each checked the whole proof with the build of branch compare already, so this one goes last.  (On
# 18 December it was moved here while the script ran: the step is `cl_plain_late` in that run.)
step cl_plain_late 43200 "$CLB" $J --progress=5% solution.ndjson
note "work end"
