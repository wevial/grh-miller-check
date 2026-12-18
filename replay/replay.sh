#!/usr/bin/env bash
# Build a third-party Lean project inside a sandbox, with caps on memory and CPU.
#
#   replay.sh fetch    network on:  Mathlib and its pinned dependencies, the prebuilt Mathlib cache
#   replay.sh build    network off: the project's own modules (or only the modules named after it)
#   replay.sh audit    network off: the project's axiom report
#   replay.sh check    network off: leanchecker (Lean's own re-check of compiled modules by the kernel)
#   replay.sh sh CMD   network off: any other command, for inspection
#
# The sandbox (bubblewrap) sees: /usr read-only, the Lean toolchain read-only, the checkout and a
# scratch home of its own read-write, and nothing else of the machine: not the real home directory,
# no credentials, a cleared environment, its own process table.  The third-party sources are compiled only with the network off.  Under
# "fetch" the only code that runs is Lake, git, curl and Mathlib's own cache tool at its pinned tag.
#
# R   = where the checkout lives; it must be on disk, not on a RAM-backed /tmp (Mathlib's cache is 5 GB)
# TC  = the Lean toolchain the project pins
#
# What the run of 2026-12-16 taught (Deterministic-Primality-GRH at 06b967a, on gembox; build.log and
# leanchecker.out have the record):
#   - LEAN_NUM_THREADS is what limits Lake's parallel `lean` jobs.  THREADS=6 under MEM=12G and
#     THREADS=4 under MEM=10G were both stopped by the cap.  What worked: the one heavy module alone,
#     `THREADS=1 MEM=12G replay.sh build DetPrimality.Bach.ConstPsiOneGrid2`, then the rest with the
#     defaults below.
#   - A scope that reaches MemoryMax with swap disallowed is stopped as a whole.  The wrapper exits
#     143, and `journalctl --user` says "Failed with result 'oom-kill'".
#   - leanchecker replays one module per thread, and each replay builds its own environment in memory
#     (2 to 2.6 GB of anonymous memory here with one thread).  With THREADS=3 under 10G it was stopped
#     after about a minute.  Use THREADS=1.  Give it namespace prefixes, which it accepts, and not a long
#     list of module names: it walks the whole search path once per target, about 4 s each here.  Its
#     output is block-buffered, so run it as
#         THREADS=1 MEM=12G replay.sh sh stdbuf -oL -eL lake env leanchecker -v PREFIX...
#     to see each module as it is replayed.
#   - With a cold page cache `lean` waits on the disk at a few percent of a core.  Reading every
#     .olean once first (`cat` to /dev/null, half a minute for 5.7 GB) fixes that.
#   - mem.sh, beside this file, prints the scope's memory counters while a step runs.
set -euo pipefail
R=${R:-$HOME/.cache/garden-grh-replay}
TC=${TC:-$HOME/.elan/toolchains/leanprover--lean4---v4.33.1}
SUB=${SUB:-lean}                 # directory inside the checkout that holds the lakefile
THREADS=${THREADS:-2}            # Lake's parallel jobs, and Lean's threads
MEM=${MEM:-10G}                  # hard cap for the whole step; no swap, so it stops instead of thrashing
CPU=${CPU:-800%}

[ -d "$R/repo/$SUB" ] || { echo "no checkout at $R/repo/$SUB" >&2; exit 2; }
mkdir -p "$R/home" "$R/etc"
printf 'user:x:%s:%s::/work/home:/bin/sh\n' "$(id -u)" "$(id -g)" > "$R/etc/passwd"
printf 'user:x:%s:\n' "$(id -g)" > "$R/etc/group"

sandbox() {   # sandbox net|nonet CMD...
  local net=$1; shift
  local a=(--unshare-all --die-with-parent --new-session
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64
    --symlink usr/sbin /sbin --proc /proc --dev /dev --tmpfs /tmp
    --ro-bind "$TC" /opt/lean
    --bind "$R/repo" /work/repo --bind "$R/home" /work/home
    --ro-bind "$R/etc/passwd" /etc/passwd --ro-bind "$R/etc/group" /etc/group
    --clearenv --setenv PATH /opt/lean/bin:/usr/bin --setenv HOME /work/home --setenv LANG C.UTF-8
    --setenv LEAN_NUM_THREADS "$THREADS"
    --chdir "/work/repo/$SUB")
  if [ "$net" = net ]; then
    a+=(--share-net --ro-bind /etc/ssl /etc/ssl --ro-bind /etc/hosts /etc/hosts
        --ro-bind /etc/nsswitch.conf /etc/nsswitch.conf
        --ro-bind "$(readlink -f /etc/resolv.conf)" /etc/resolv.conf)
  fi
  systemd-run --user --scope --quiet -p MemoryMax="$MEM" -p MemorySwapMax=0 -p CPUQuota="$CPU" -- \
    nice -n 10 bwrap "${a[@]}" "$@"
}

case "${1:-}" in
  fetch)
    sandbox net lake exe cache get
    # Anything Mathlib still needs from the network is fetched here.  This compiles no project module.
    sandbox net lake build Mathlib ;;
  build)  shift; sandbox nonet lake build "$@" ;;
  audit)  sandbox nonet lake env lean "${2:-DetPrimality/Audit.lean}" ;;
  check)  shift; sandbox nonet lake env leanchecker "$@" ;;
  sh)     shift; sandbox nonet "$@" ;;
  *) echo "usage: replay.sh fetch|build|audit|check|sh" >&2; exit 2 ;;
esac
