#!/bin/bash
# collect.sh ROLE:HOURS...   Runs on gembox as a transient systemd user unit, so it outlives the session
# that started it:   systemd-run --user --unit=garden-grh-colab --collect bash collect.sh cond:23 src:9 uncond:18
# Every 5 minutes, for each machine: one cell (kernel activity keeps the session; it also packs the
# results as the job's user), then the pack and the log tails are copied here and unpacked as data.
# A machine is stopped when its driver says done, when its hours are up, or after 8 polls in a row
# with no answer (three tries each).
HERE=$(cd "$(dirname "$0")" && pwd)
D=$HOME/.local/state/garden-grh-colab; C="$HOME/.local/bin/colab --auth adc"
log() { date -u +"%F %T $*" >> "$D/collect.log"; }
declare -A END MISS
for a in "$@"; do r=${a%%:*}; END[$r]=$(( $(date +%s) + ${a##*:} * 3600 )); MISS[$r]=0; mkdir -p "$D/$r"; : > "$D/$r/running"; done
log "collector started, pid $$, for: $*"
while :; do
  left=0
  for r in "${!END[@]}"; do
    [ -e "$D/$r/running" ] || continue
    # up to three tries: on a busy machine a cell now and then gets no reply at all, while the next one
    # sent to the same kernel is answered in two seconds (18 December; see the README)
    for try in 1 2 3; do
      out=$(timeout 180 $C exec -s "grh-$r" --timeout 150 -f "$HERE/vm/collect_cell.py" 2>&1)
      printf '%s\n' "$out" | grep -q '^COLLECT' && break
      sleep 5
    done
    printf '%s\n' "$out" > "$D/$r/last_cell.txt"
    phase=$(printf '%s\n' "$out" | sed -n 's/^STATE //p' | tail -1 | python3 -I -c 'import json,sys
try: d = json.loads(sys.stdin.read() or "{}")
except ValueError: d = {}
print(d.get("phase", "?"), d.get("rc", ""), d.get("note", ""))')
    if printf '%s\n' "$out" | grep -q '^COLLECT'; then
      MISS[$r]=0; n=
      printf '%s\n' "$out" | sed -n 's/^STATE //p' | tail -1 > "$D/$r/state.json"
      timeout 300 $C download -s "grh-$r" /content/k/collect/out.tgz "$D/$r/out.tgz.tmp" >/dev/null 2>&1 && mv "$D/$r/out.tgz.tmp" "$D/$r/out.tgz" \
        && n=$(python3 -I "$HERE/unpack.py" "$D/$r/out.tgz" "$D/$r/out" 2>&1 | tail -1)
      for l in driver base fetch work; do
        timeout 120 $C download -s "grh-$r" "/content/k/collect/$l.log" "$D/$r/$l.log.tmp" >/dev/null 2>&1 && mv "$D/$r/$l.log.tmp" "$D/$r/$l.log"
      done
      log "$r: $phase; out: ${n:-not copied}; last step: $(tail -1 "$D/$r/out/steps.tsv" 2>/dev/null | cut -f1,3,4 | tr '\t' ' ')"
    else
      MISS[$r]=$(( ${MISS[$r]} + 1 )); log "$r: no answer (${MISS[$r]})"
    fi
    if [[ "$phase" == done* ]] || [ "$(date +%s)" -gt "${END[$r]}" ] || [ "${MISS[$r]}" -ge 8 ]; then
      $C stop -s "grh-$r" >> "$D/collect.log" 2>&1; mv "$D/$r/running" "$D/$r/stopped"; log "stopped $r ($phase)"
    else left=1; fi
  done
  [ $left = 0 ] && break
  sleep 300
done
log "collector finished"
