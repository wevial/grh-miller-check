#!/bin/bash
# Machine "uncond": the two unconditional statements, compiled against the community repository's
# cache of the November proof.  The compiled files of that proof (164,464 modules in this repository's
# edition; the original archive has 175,187) are downloaded, not built and not re-checked by a kernel
# here; what is checked here is everything laid on top of them.
# On a Colab machine the steps `bridge`, `ucheck`, `leanchecker_bridge` and `gm_unconditional` fail:
# they import the proof's root module, and a process there may hold only 65,530 memory mappings
# (README.md).  They are left in as the direct check for a machine without that limit (../direct.sh
# runs the first two on gembox); cl_uncond.sh, run at the end, is the route that works here.
. "$K/lib.sh"
export LEAN_NUM_THREADS=$TH
cd /work/rh
L=.lake/build/lib/lean
note "work start, $TH threads"
step restored_files 14400 sh -c "echo \"\$(find $L -name '*.olean' | wc -l) .olean files, \$(find $L -type f | wc -l) files in all, \$(du -sb $L | cut -f1) bytes\"; git rev-parse HEAD; git status --porcelain | head -5; sha256sum src/Statements.lean src/Main.lean /work/repo/lean/Statements.lean; diff src/Statements.lean /work/repo/lean/Statements.lean; true"
step hash_restored 28800 python3 -I "$K/hashtree.py" "$L" "$X/restored.sha256"
step against_sutherland 7200 python3 -I "$K/cmp_manifest.py" /work/dl/project-oleans.sha256 "$X/restored.sha256"
touch "$H/marker"; sleep 2

# --- the project compiled inside the community checkout, against its Statements module ---
cp -R /work/repo/lean/DetPrimality src/DetPrimality
cp /work/repo/lean/DetPrimality.lean src/DetPrimality.lean
cp "$K/Probe.lean" src/GardenProbe.lean
cp lakefile.toml "$X/lakefile.before.toml"
OPTS='leanOptions = { autoImplicit = false, maxHeartbeats = 400000, maxSynthPendingDepth = 1 }'
printf '\n[[lean_lib]]\nname = "DetPrimality"\nroots = ["DetPrimality"]\n%s\n\n[[lean_lib]]\nname = "GardenProbe"\nroots = ["GardenProbe"]\n%s\n' "$OPTS" "$OPTS" >> lakefile.toml
step probe 7200 lake build GardenProbe
step build_intree 28800 lake build DetPrimality
INTREE=$?
LP=$(lake env printenv LEAN_PATH)
cp /work/repo/grh-bridge/GRHBridge.lean "$K/UCheck.lean" "$X"/
sha256sum "$X/GRHBridge.lean"
if [ "$INTREE" = 0 ]; then
  step audit_intree 14400 lake env lean /work/repo/lean/DetPrimality/Audit.lean
  step bridge 21600 sh -c "cd $X && LEAN_PATH='$LP' lean -o GRHBridge.olean GRHBridge.lean"
  step ucheck 21600 sh -c "cd $X && LEAN_PATH='$LP' lean -o UCheck.olean UCheck.lean"
  step leanchecker_bridge 21600 sh -c "cd $X && LEAN_PATH='$LP:$X' stdbuf -oL -eL leanchecker -v GRHBridge UCheck"
  step leanchecker_intree 28800 stdbuf -oL -eL lake env leanchecker -v DetPrimality
else
  # the authors' own way (bin/check_bridge.sh): the project built on its own, then both search paths
  note "the build inside the community checkout failed; falling back to the authors' way"
  ( cd /work/repo/lean && step build_standalone 28800 lake build )
  LPA=/work/rh/$L; for p in /work/rh/.lake/packages/*/.lake/build/lib/lean; do LPA=$LPA:$p; done; LPA=$LPA:/work/repo/lean/.lake/build/lib/lean
  step bridge_authors_way 21600 sh -c "cd $X && LEAN_PATH='$LPA' lean -o GRHBridge.olean GRHBridge.lean"
  step leanchecker_bridge_authors_way 21600 sh -c "cd $X && LEAN_PATH='$LPA:$X' stdbuf -oL -eL leanchecker -v GRHBridge"
fi
step restored_untouched 7200 sh -c "echo 'files under $L newer than the start of the work, outside DetPrimality and GardenProbe:'; find $L -type f -newer $H/marker | grep -v -e '^$L/DetPrimality' -e '^$L/GardenProbe' | wc -l; echo 'and under .lake/packages:'; find .lake/packages -type f -newer $H/marker | wc -l"

# --- the other project (amrehan/grh-miller), the unconditional steps of its reproduce.sh by hand ---
cp -R /work/z23/zeta23/Zeta23 src/Zeta23
rm -rf src/GRHMiller src/GRHMiller.lean
cp -R /work/gm/GRHMiller src/GRHMiller; cp /work/gm/GRHMiller.lean src/GRHMiller.lean
mkdir -p src/Unconditional; cp /work/gm/Unconditional/Unconditional.lean src/Unconditional/
printf '\n[[lean_lib]]\nname = "Zeta23"\nglobs = ["Zeta23.+"]\nleanOptions = { autoImplicit = true, relaxedAutoImplicit = false }\n' >> lakefile.toml
printf '\n[[lean_lib]]\nname = "GRHMiller"\nglobs = ["GRHMiller", "GRHMiller.+"]\n' >> lakefile.toml
diff "$X/lakefile.before.toml" lakefile.toml > "$O/lakefile.diff"
step gm_build 28800 lake build GRHMiller GRHMiller.AbelianDedekindRH
step gm_demo 7200 lake env lean /work/gm/examples/MillerDemo.lean
step gm_kernelprime 7200 lake env lean /work/gm/examples/KernelPrime.lean
step gm_unconditional 21600 lake env lean src/Unconditional/Unconditional.lean
step gm_leanchecker 43200 sh -c 'for m in GRHMiller.Hypothesis GRHMiller.Ankeny GRHMiller.Explicit GRHMiller.Bach.Cheb GRHMiller.Bach.Prime GRHMiller.Bach.Arch GRHMiller.Bach.Assemble GRHMiller.Bach.Close GRHMiller.Bach.Small GRHMiller.Bach.SmallData GRHMiller.Bach.Theorem GRHMiller.Bach.Miller GRHMiller.MillerTest GRHMiller.AbelianDedekindRH; do lake env leanchecker "$m"; echo "leanchecker $m: exit $?"; done'
# the route that needs no process to load the whole proof: the stand-in, the two challenge files, con-leche
# (on 18 December this line was added to the script while it ran)
bash "$K/cl_uncond.sh"
note "work end"
