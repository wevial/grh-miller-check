#!/bin/bash
# Machine "cond": the replay of 16 December again from a fresh fetch, then the checks that the larger
# machine makes room for.  All of it as nobody, under the network filter.
. "$K/lib.sh"
export LEAN_NUM_THREADS=$TH
cd /work/repo/lean
mkdir -p "$H/ctl"; touch "$H/marker"; sleep 2
note "work start, $TH threads"

# --- the 16 December replay, with the same scripts ---
step build 28800 lake build
for f in DetPrimality/Audit.lean DetPrimality/Bach/ExplicitAudit.lean DetPrimality/Bach/GrowthAudit.lean \
         DetPrimality/Bach/HadamardAudit.lean DetPrimality/Barrier/dual2_Audit.lean DetPrimality/Barrier/dual_Audit.lean; do
  step "audit_$(basename "$f" .lean)" 7200 lake env lean "$f"
done
LP=$(lake env printenv LEAN_PATH)
cp "$K"/study/Check.lean "$K"/study/nanoda/* "$X"/
cp "$K"/study/CtlBad.lean "$K"/study/CtlGood.lean "$H/ctl/"
ln -sfn /opt/l4e "$H/lean4export"; cp "$N" "$H/nanoda_bin"
step check 7200 sh -c "cd $X && LEAN_PATH='$LP' lean Check.lean"
step leanchecker_control 3600 bash "$K/ctl_leanchecker.sh"
# leanchecker replays its targets as parallel tasks, an environment each: with 8 threads the machine
# killed it at 48.7 GB (18 December; the run that stands is extra_cond.sh's, with 2).
step leanchecker 28800 env LEAN_NUM_THREADS=2 stdbuf -oL -eL lake env leanchecker -v DetPrimality Statements
step nanoda_control 3600 bash "$X/ctl.sh"
step export 7200 bash "$X/export.sh"
step nanoda_main 14400 "$H/nanoda_bin" "$X/main.cfg.json"
step export2 14400 bash "$X/export2.sh"
step nanoda_audit 14400 "$H/nanoda_bin" "$X/audit.cfg.json"
step nanoda_sorry 14400 "$H/nanoda_bin" "$X/sorry.cfg.json"
step export_sha 3600 sh -c "cd $X && sha256sum main.export audit.export sorry.export && stat -c '%n %s bytes' main.export audit.export sorry.export"
step export_count 7200 python3 -I "$K/study/nanoda/export_count.py" "$X/main.export" "$X/audit.export" "$X/sorry.export"
step origins 7200 sh -c "cd $X && LEAN_PATH='$LP:$X' lean Origins.lean"

# --- new: the second kernel on every constant of the project, then on every constant that is loaded ---
step allnames 14400 sh -c "cd $X && cp $K/AllNames.lean . && LEAN_PATH='$LP:$X' lean AllNames.lean && wc -l names_*.tsv && sha256sum names_*.tsv"
step full_export 28800 sh -c "cd $X && LEAN_PATH='$LP:$X' $E/lean4export-file names_project_ok.tsv DetPrimality Check > full.export && sha256sum full.export && stat -c '%s bytes' full.export"
cfg "$X/full.export" > "$X/full.cfg.json"
step nanoda_full 28800 "$N" "$X/full.cfg.json"
step count_full 14400 python3 -I "$K/study/nanoda/export_count.py" "$X/full.export"
# the project's constants that rest on sorryAx: the same checker must refuse them
step sorryfull_export 14400 sh -c "cd $X && LEAN_PATH='$LP:$X' $E/lean4export-file names_project_sorry.tsv DetPrimality Check > sorryfull.export && stat -c '%s bytes' sorryfull.export"
cfg "$X/sorryfull.export" > "$X/sorryfull.cfg.json"
step nanoda_sorryfull 14400 "$N" "$X/sorryfull.cfg.json"
step env_export 43200 sh -c "cd $X && LEAN_PATH='$LP:$X' $E/lean4export-file names_env_ok.tsv DetPrimality Check > env.export && sha256sum env.export && stat -c '%s bytes' env.export"
cfg "$X/env.export" > "$X/env.cfg.json"
step nanoda_env 43200 "$N" "$X/env.cfg.json"
step count_env 28800 python3 -I "$K/study/nanoda/export_count.py" "$X/env.export"
step packages_untouched 3600 sh -c "echo 'files under .lake/packages newer than the start of the work:'; find .lake/packages -type f -newer $H/marker | wc -l"

# --- new, and long: Lean's own kernel on everything, from an empty environment, one thread ---
rm -f "$X"/env.export "$X"/full.export "$X"/sorryfull.export     # room in the page cache
step fresh 54000 stdbuf -oL -eL lake env leanchecker --fresh -v DetPrimality
note "work end"
