#!/usr/bin/env bash
# Print the memory counters of the running replay scope (the systemd scope that replay.sh starts).
base=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
found=0
for s in $(systemctl --user list-units --type=scope --state=running --no-legend 'run-*.scope' | awk '{print $1}'); do
  cg=$base/$s
  [ -d "$cg" ] || continue
  # only scopes started by replay.sh: their first process is "nice -n 10 bwrap ..."
  systemctl --user show -p Description --value "$s" | grep -q 'nice -n 10 bwrap' || continue
  found=1
  mb() { awk '{printf "%d", $1/1048576}' "$1"; }
  stat() { awk -v k="$1" '$1==k {printf "%d", $2/1048576}' "$cg/memory.stat"; }
  ev() { awk -v k="$1" '$1==k {print $2}' "$cg/memory.events"; }
  echo "$(date -u +%T) $s cur=$(mb "$cg/memory.current")MB peak=$(mb "$cg/memory.peak")MB cap=$(mb "$cg/memory.max")MB anon=$(stat anon)MB file=$(stat file)MB hit_cap=$(ev max) oom_kill=$(ev oom_kill) procs=$(wc -l < "$cg/cgroup.procs")"
done
[ $found = 1 ] || echo "$(date -u +%T) no replay scope running"
