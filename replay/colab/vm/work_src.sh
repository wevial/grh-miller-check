#!/bin/bash
# Machine "src": Mathlib and its dependencies compiled here from source, with no cache, and compared
# with the published cache file by file; then the project on top of the Mathlib that was compiled here.
. "$K/lib.sh"
J=$(( TH > 14 ? 14 : TH ))        # jobs: the machine has 47 GB
export LEAN_NUM_THREADS=$J
cd /work/repo/lean
P=.lake/packages
PKGS="mathlib batteries aesop Qq plausible LeanSearchClient importGraph Cli"
note "work start, $TH threads, $J jobs"
ls "$P" > "$O/packages.txt"
mkdir -p /work/ref
for p in $PKGS; do
  if [ -d "$P/$p/.lake/build" ]; then mv "$P/$p/.lake/build" "/work/ref/$p"; else echo "no build directory for $p"; fi
done
step ref_sizes 3600 sh -c "du -sh /work/ref/*; for p in $PKGS; do echo \"\$p: \$(find /work/ref/\$p -name '*.olean' | wc -l) .olean files in the cache\"; done"
touch "$H/marker"; sleep 2
step mathlib_from_source 39600 lake build Mathlib
for p in $PKGS; do
  step "cmp_bytes_$p" 14400 python3 -I "$K/cmp_bytes.py" "/work/ref/$p/lib/lean" "$P/$p/.lake/build/lib/lean" "$O/differ_$p.txt"
done
for p in $PKGS; do
  if [ -s "$O/differ_$p.txt" ]; then
    step "cmp_consts_$p" 28800 lean --run "$K/CompareOleans.lean" "/work/ref/$p/lib/lean" "$P/$p/.lake/build/lib/lean" "$O/differ_$p.txt"
  fi
done
# every module, not only the ones whose bytes differ, for Mathlib itself: the comparison of constants on its own
( cd "$P/mathlib/.lake/build/lib/lean" && find . -name '*.olean' | sed -e 's|^\./||' -e 's|\.olean$||' | sort ) > "$X/all_mathlib.txt"
step cmp_consts_all_mathlib 28800 lean --run "$K/CompareOleans.lean" /work/ref/mathlib/lib/lean "$P/mathlib/.lake/build/lib/lean" "$X/all_mathlib.txt"

# --- the project on the Mathlib compiled here ---
export LEAN_NUM_THREADS=$(( TH > 8 ? 8 : TH ))   # one module of the project needs 12 GB by itself
step build 28800 lake build
step audit_Audit 7200 lake env lean DetPrimality/Audit.lean
LP=$(lake env printenv LEAN_PATH)
cp "$K"/study/Check.lean "$K"/study/nanoda/* "$X"/
ln -sfn /opt/l4e "$H/lean4export"; cp "$N" "$H/nanoda_bin"
step check 7200 sh -c "cd $X && LEAN_PATH='$LP' lean Check.lean"
step export 7200 bash "$X/export.sh"
step export_sha 3600 sh -c "cd $X && sha256sum main.export && stat -c '%n %s bytes' main.export"
step nanoda_main 14400 "$H/nanoda_bin" "$X/main.cfg.json"
note "work end"
