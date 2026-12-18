#!/usr/bin/env bash
# direct.sh STEP   The direct check of the unconditional theorems, on gembox: Lean itself compiling
# grh-bridge/GRHBridge.lean with the proof of GRH loaded, and reporting the axioms of each theorem.
#
# The rented machines of colab/ could not run this: a process there may hold 65,530 memory mappings
# and Lean needs one for each of the proof's 164,000 compiled modules (colab/README.md).  gembox
# allows 1,048,576.  It has 27 GB, shared, so every step runs under a hard memory cap with swap
# disallowed, a CPU quota and idle I/O priority, and the whole job is meant to be over before the
# research routine's 10:20 UTC run.
#
#   direct.sh clone      plain git, no sandbox: the community repository of the proof and the project
#   direct.sh fetch      network on:  the community repository's cache of compiled files, restored
#   direct.sh intree     network off: the project compiled inside that tree (as colab/vm/work_uncond.sh)
#   direct.sh bridge     network off: GRHBridge.lean and colab/UCheck.lean against the real `Main`, as they
#                        are (17 axiom reports; too much reading for this machine, see `one`)
#   direct.sh one        network off: the bridge's twelve theorems and one axiom report (Direct.lean)
#   direct.sh gm         the second project, amrehan/grh-miller: cloned (plain git), built in the same
#                        tree, and its ten unconditional theorems with one axiom report (DirectGm.lean)
#   direct.sh sh CMD     network off: any other command
#
# The sandbox is replay.sh's (bubblewrap: /usr and the toolchain read-only, the checkout and a scratch
# home read-write, nothing else of the machine, a cleared environment).  Under "fetch" the code that
# runs is Lake, git, curl, leantar and the community repository's own cache tool, which I read on
# 17 December; no module of the proof or of the project is compiled with the network on.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
R=${R:-$HOME/.cache/garden-grh-direct}
TC=${TC:-$HOME/.elan/toolchains/leanprover--lean4---v4.33.1}
THREADS=${THREADS:-2}; MEM=${MEM:-10G}; CPU=${CPU:-600%}
RH=f28a764e76a18f68680446bf09682c24d1a8b5c4      # leanprover-community/riemann-hypothesis
DP=06b967aa93bd631fcca4d02b411e4459b2375a16      # MaxFeldman1/Deterministic-Primality-GRH
mkdir -p "$R/home/x" "$R/etc" "$R/out" "$R/kit/bin"
printf 'user:x:%s:%s::/work/home:/bin/sh\n' "$(id -u)" "$(id -g)" > "$R/etc/passwd"
printf 'user:x:%s:\n' "$(id -g)" > "$R/etc/group"
cp "$HERE/colab/vm/bin/elan" "$R/kit/bin/elan"; chmod 755 "$R/kit/bin/elan"
cp "$HERE/colab/UCheck.lean" "$HERE/colab/Probe.lean" "$R/kit/"

sandbox() {   # sandbox net|nonet CMD...
  local net=$1; shift
  local a=(--unshare-all --die-with-parent --new-session
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64
    --symlink usr/sbin /sbin --proc /proc --dev /dev --tmpfs /tmp
    --ro-bind "$TC" /opt/lean
    --bind "$R/rh" /work/rh --ro-bind "$R/detprim" /work/repo --bind "$R/home" /work/home
    --bind "$R/out" /work/out --ro-bind "$R/kit" /work/kit
    --ro-bind "$R/etc/passwd" /etc/passwd --ro-bind "$R/etc/group" /etc/group
    --clearenv --setenv PATH /opt/lean/bin:/work/kit/bin:/usr/bin --setenv HOME /work/home --setenv LANG C.UTF-8
    --setenv LEAN_NUM_THREADS "$THREADS"
    --chdir /work/rh)
  [ -d "$R/gm" ] && a+=(--ro-bind "$R/gm" /work/gm)
  [ -d "$R/z23" ] && a+=(--ro-bind "$R/z23" /work/z23)
  if [ "$net" = net ]; then
    a+=(--share-net --ro-bind /etc/ssl /etc/ssl --ro-bind /etc/hosts /etc/hosts
        --ro-bind /etc/nsswitch.conf /etc/nsswitch.conf
        --ro-bind "$(readlink -f /etc/resolv.conf)" /etc/resolv.conf)
  fi
  systemd-run --user --scope --quiet -p MemoryMax="$MEM" -p MemorySwapMax=0 -p CPUQuota="$CPU" -- \
    nice -n 10 ionice -c 3 bwrap "${a[@]}" "$@"
}

step() {      # step NAME net|nonet CMD...: output to out/NAME.out, a line to out/steps.tsv
  local name=$1 net=$2; shift 2
  local t0 rc=0; t0=$(date +%s)
  { echo "== $name: start $(date -u +%FT%TZ), THREADS=$THREADS MEM=$MEM: $*"
    sandbox "$net" "$@" || rc=$?
    echo "== $name: exit $rc, $(( $(date +%s) - t0 )) s"; } >> "$R/out/$name.out" 2>&1
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$name" "$(date -u -d "@$t0" +%FT%TZ)" "$(( $(date +%s) - t0 ))" "$rc" "$THREADS" "$MEM" >> "$R/out/steps.tsv"
  return "$rc"
}

L=.lake/build/lib/lean
case "${1:-}" in
  clone)
    g() { GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 git "$@"; }
    [ -d "$R/rh/.git" ] || g clone -q https://github.com/leanprover-community/riemann-hypothesis "$R/rh"
    g -C "$R/rh" -c advice.detachedHead=false checkout -q "$RH"
    [ -d "$R/detprim/.git" ] || g clone -q https://github.com/MaxFeldman1/Deterministic-Primality-GRH "$R/detprim"
    g -C "$R/detprim" -c advice.detachedHead=false checkout -q "$DP"
    echo "rh at $(g -C "$R/rh" rev-parse HEAD); detprim at $(g -C "$R/detprim" rev-parse HEAD)" | tee "$R/out/clone.out" ;;
  fetch)
    step cache_get net sh -c 'ulimit -n 65536 2>/dev/null || ulimit -n "$(ulimit -Hn)"; for i in $(seq 1 20); do lake exe cache get && exit 0; echo "cache get failed ($i of 20)"; sleep 15; done; exit 1'
    step no_build net lake build --no-build      # every compiled file of the default targets is present and current
    step restored_files nonet sh -c "echo \"\$(find $L -name '*.olean' | wc -l) .olean files, \$(du -sb $L | cut -f1) bytes\"; git rev-parse HEAD; sha256sum src/Statements.lean src/Main.lean /work/repo/lean/Statements.lean /work/repo/grh-bridge/GRHBridge.lean" ;;
  intree)
    # the project's sources into the proof's tree, with the project's own compiler options
    [ -e "$R/home/x/lakefile.before.toml" ] || {
      cp "$R/rh/lakefile.toml" "$R/home/x/lakefile.before.toml"
      cp -R "$R/detprim/lean/DetPrimality" "$R/rh/src/DetPrimality"
      cp "$R/detprim/lean/DetPrimality.lean" "$R/rh/src/DetPrimality.lean"
      cp "$R/kit/Probe.lean" "$R/rh/src/GardenProbe.lean"
      OPTS='leanOptions = { autoImplicit = false, maxHeartbeats = 400000, maxSynthPendingDepth = 1 }'
      printf '\n[[lean_lib]]\nname = "DetPrimality"\nroots = ["DetPrimality"]\n%s\n\n[[lean_lib]]\nname = "GardenProbe"\nroots = ["GardenProbe"]\n%s\n' "$OPTS" "$OPTS" >> "$R/rh/lakefile.toml"
      touch "$R/home/marker"; sleep 2
    }
    step probe nonet lake build GardenProbe
    # the one heavy module alone (replay.sh's header: 12 GB with one thread), then the rest
    THREADS=1 MEM=12G step build_heavy nonet lake build DetPrimality.Bach.ConstPsiOneGrid2
    step build_intree nonet lake build DetPrimality
    step audit_intree nonet lake env lean /work/repo/lean/DetPrimality/Audit.lean ;;
  bridge)
    cp "$R/detprim/grh-bridge/GRHBridge.lean" "$R/kit/UCheck.lean" "$R/home/x/"
    LP=$(sandbox nonet lake env printenv LEAN_PATH)
    X=/work/home/x
    step mapcount nonet sh -c 'cat /proc/sys/vm/max_map_count; free -g | head -2'
    step bridge nonet sh -c "cd $X && sha256sum GRHBridge.lean && LEAN_PATH='$LP' /usr/bin/time -v lean -o GRHBridge.olean GRHBridge.lean"
    step ucheck nonet sh -c "cd $X && LEAN_PATH='$LP' /usr/bin/time -v lean -o UCheck.olean UCheck.lean"
    step restored_untouched nonet sh -c "echo 'files under $L newer than the start of the work, outside DetPrimality and GardenProbe:'; find $L -type f -newer /work/home/marker | grep -v -e '^$L/DetPrimality' -e '^$L/GardenProbe' | wc -l" ;;
  one)
    # One file and one axiom report, in place of `bridge`.  On 18 December `bridge` was stopped after
    # 35 minutes and 347 GB of reads without printing its first report: GRHBridge.lean asks for
    # twelve, each walks every proof term of the proof of GRH, and 94 GB does not fit in this
    # machine's memory, so every one of them reads the proof from disk again.  Direct.lean is the
    # bridge file less its `#print axioms` lines, then DirectTail.lean, which asks once for a term
    # that uses all twelve theorems.  It is tried first against a stand-in for `Main` (seconds), so
    # that a slip in my half does not cost an import of the whole proof.
    X=/work/home/x; mkdir -p "$R/home/x/stub"
    grep -v '^#print axioms ' "$R/detprim/grh-bridge/GRHBridge.lean" > "$R/home/x/Direct.lean"
    cat "$HERE/DirectTail.lean" >> "$R/home/x/Direct.lean"
    printf 'import Statements\n\naxiom riemannHypothesis : RiemannHypothesis\naxiom LFunction_eq_zero_re : DirichletLZerosOnLine\n' > "$R/home/x/stub/Main.lean"
    { echo "GRHBridge.lean: $(sha256sum < "$R/detprim/grh-bridge/GRHBridge.lean" | cut -d' ' -f1), $(wc -l < "$R/detprim/grh-bridge/GRHBridge.lean") lines"
      echo "DirectTail.lean: $(sha256sum < "$HERE/DirectTail.lean" | cut -d' ' -f1), $(wc -l < "$HERE/DirectTail.lean") lines"
      echo "Direct.lean: $(sha256sum < "$R/home/x/Direct.lean" | cut -d' ' -f1), $(wc -l < "$R/home/x/Direct.lean") lines"
      echo "lines of GRHBridge.lean that Direct.lean leaves out:"; grep -n '^#print axioms ' "$R/detprim/grh-bridge/GRHBridge.lean"
      echo "and the rest of it is the head of Direct.lean, byte for byte: $(grep -v '^#print axioms ' "$R/detprim/grh-bridge/GRHBridge.lean" | cmp - <(head -c "$(grep -v '^#print axioms ' "$R/detprim/grh-bridge/GRHBridge.lean" | wc -c)" "$R/home/x/Direct.lean") && echo yes)"
    } > "$R/out/direct_file.out"
    LP=$(sandbox nonet lake env printenv LEAN_PATH)
    step direct_stub nonet sh -c "cd $X/stub && LEAN_PATH='$LP' lean -o Main.olean Main.lean && cd $X && LEAN_PATH='$X/stub:$LP' lean -o stub/Direct.olean Direct.lean"
    step mapcount nonet sh -c 'cat /proc/sys/vm/max_map_count; free -g | head -2'
    step direct nonet sh -c "cd $X && LEAN_PATH='$LP' /usr/bin/time -v lean -o Direct.olean Direct.lean"
    step restored_untouched nonet sh -c "echo 'files under $L newer than the start of the work, outside DetPrimality and GardenProbe:'; find $L -type f -newer /work/home/marker | grep -v -e '^$L/DetPrimality' -e '^$L/GardenProbe' | wc -l" ;;
  gm)
    # The second project, amrehan/grh-miller, the same way: its sources into the proof's tree as
    # colab/vm/work_uncond.sh does it, built there, then its Unconditional.lean with the real `Main`,
    # less its ten `#print axioms` lines and with one report on a bundle (DirectGmTail.lean).
    GM=e3e573a104d39b2f211a68dd5f1b64829942fa6b      # amrehan/grh-miller
    Z23=16a5ce41304fcdaea4e0be7c132e1c361dc26da5     # anthropics/zeta-23-lean, which it takes its explicit formula from
    g() { GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 git "$@"; }
    [ -d "$R/gm/.git" ] || g clone -q https://github.com/amrehan/grh-miller "$R/gm"
    g -C "$R/gm" -c advice.detachedHead=false checkout -q "$GM"
    [ -d "$R/z23/.git" ] || g clone -q https://github.com/anthropics/zeta-23-lean "$R/z23"
    g -C "$R/z23" -c advice.detachedHead=false checkout -q "$Z23"
    echo "gm at $(g -C "$R/gm" rev-parse HEAD); z23 at $(g -C "$R/z23" rev-parse HEAD)" | tee "$R/out/clone_gm.out"
    [ -e "$R/home/x/lakefile.before-gm.toml" ] || {
      cp "$R/rh/lakefile.toml" "$R/home/x/lakefile.before-gm.toml"
      cp -R "$R/z23/zeta23/Zeta23" "$R/rh/src/Zeta23"
      cp -R "$R/gm/GRHMiller" "$R/rh/src/GRHMiller"; cp "$R/gm/GRHMiller.lean" "$R/rh/src/GRHMiller.lean"
      printf '\n[[lean_lib]]\nname = "Zeta23"\nglobs = ["Zeta23.+"]\nleanOptions = { autoImplicit = true, relaxedAutoImplicit = false }\n' >> "$R/rh/lakefile.toml"
      printf '\n[[lean_lib]]\nname = "GRHMiller"\nglobs = ["GRHMiller", "GRHMiller.+"]\n' >> "$R/rh/lakefile.toml"
    }
    # the one long module (12 minutes on Colab, where the build's largest process was 13.9 GB) alone on
    # one thread, after what it imports; then the rest
    THREADS=4 MEM=14G step gm_deps nonet lake build GRHMiller.Ankeny
    THREADS=1 MEM=16G step gm_heavy nonet lake build GRHMiller.Explicit
    THREADS=4 MEM=14G step gm_build nonet lake build GRHMiller GRHMiller.AbelianDedekindRH
    X=/work/home/x
    grep -v '^#print axioms ' "$R/gm/Unconditional/Unconditional.lean" > "$R/home/x/DirectGm.lean"
    cat "$HERE/DirectGmTail.lean" >> "$R/home/x/DirectGm.lean"
    { echo "Unconditional.lean: $(sha256sum < "$R/gm/Unconditional/Unconditional.lean" | cut -d' ' -f1), $(wc -l < "$R/gm/Unconditional/Unconditional.lean") lines"
      echo "DirectGmTail.lean: $(sha256sum < "$HERE/DirectGmTail.lean" | cut -d' ' -f1), $(wc -l < "$HERE/DirectGmTail.lean") lines"
      echo "DirectGm.lean: $(sha256sum < "$R/home/x/DirectGm.lean" | cut -d' ' -f1), $(wc -l < "$R/home/x/DirectGm.lean") lines"
      echo "lines of Unconditional.lean that DirectGm.lean leaves out:"; grep -n '^#print axioms ' "$R/gm/Unconditional/Unconditional.lean"
      echo "and the rest of it is the head of DirectGm.lean, byte for byte: $(grep -v '^#print axioms ' "$R/gm/Unconditional/Unconditional.lean" | cmp - <(head -c "$(grep -v '^#print axioms ' "$R/gm/Unconditional/Unconditional.lean" | wc -c)" "$R/home/x/DirectGm.lean") && echo yes)"
    } > "$R/out/direct_gm_file.out"
    LP=$(sandbox nonet lake env printenv LEAN_PATH)
    [ -e "$R/home/x/stub/Main.olean" ] || { echo "run direct.sh one first: it makes the stand-in" >&2; exit 3; }
    THREADS=1 MEM=16G step direct_gm_stub nonet sh -c "cd $X && LEAN_PATH='$X/stub:$LP' lean -o stub/DirectGm.olean DirectGm.lean"
    THREADS=1 MEM=16G step direct_gm nonet sh -c "cd $X && LEAN_PATH='$LP' /usr/bin/time -v lean -o DirectGm.olean DirectGm.lean"
    step restored_untouched_gm nonet sh -c "echo 'files under $L newer than the start of the work, outside DetPrimality, GardenProbe, Zeta23 and GRHMiller:'; find $L -type f -newer /work/home/marker | grep -v -e '^$L/DetPrimality' -e '^$L/GardenProbe' -e '^$L/Zeta23' -e '^$L/GRHMiller' | wc -l" ;;
  sh) shift; sandbox nonet "$@" ;;
  *) echo "usage: direct.sh clone|fetch|intree|bridge|one|gm|sh" >&2; exit 2 ;;
esac
