#!/usr/bin/env bash
# reproduce.sh: run the Python checks of this package again and set their output beside the committed
# output. See README.md. About two and a half minutes on one core; lenstra_table.py uses every core.
#
#   ./reproduce.sh          tests, the three-way comparison, Lenstra's table
#   ./reproduce.sh timings  the same, then measure.py (six minutes; times depend on the machine, so
#                           they are printed and not compared)
#
# Needs: python3 >= 3.9 and nothing else for the default. `timings` loads GMP's shared library
# (libgmp) through ctypes. The Lean checks are not run from here: they need a sandbox, 100 GB of disk
# and several hours. REVIEW.md, section 7, says how to repeat them with replay/replay.sh,
# replay/direct.sh and replay/colab/.
set -euo pipefail
cd "$(dirname "$0")"
WORK=${GMC_WORK:-./work}; mkdir -p "$WORK"
fail=0
# Times and the machine's load differ from run to run; everything else must be the same.
mask() { sed -E 's/[0-9][0-9,.]* (s|ms|µs|us|min)\b/T \1/g; s/in [0-9.]+ s/in T s/g; s/[0-9.]+ CPU-minutes, [0-9]+ workers/T CPU-minutes, N workers/' "$1"; }
run() {  # run NAME: python3 NAME.py, exit code 0, and output equal to NAME.out but for times
  local n=$1; printf '== %s\n' "$n"
  if ! python3 "$n.py" > "$WORK/$n.out" 2> "$WORK/$n.err"; then echo "FAILED: $n.py exited non-zero (see $WORK/$n.err)"; fail=1; return; fi
  if diff <(mask "$n.out") <(mask "$WORK/$n.out") > "$WORK/$n.diff"; then echo "ok: same as $n.out but for times"
  else echo "DIFFERS from $n.out: see $WORK/$n.diff"; fail=1; fi
}
run test_miller_grh
run cross_check
run lenstra_table
if [ "${1:-}" = timings ]; then echo "== measure"; python3 measure.py | tee "$WORK/measure.out"; fi
[ "$fail" = 0 ] && echo "ALL OK" || { echo "SOMETHING FAILED"; exit 1; }
