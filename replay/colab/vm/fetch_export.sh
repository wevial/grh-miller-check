#!/bin/bash
# Machine "export": the published export of the November proof, from A. V. Sutherland's record
# (math.mit.edu/~drew/grh/): the proof as lean4export wrote it from module Main (7.7 GB packed,
# 61.6 GB unpacked) and the challenge file with the five statements.  Data only; nothing here is run.
. "$K/fetch_lib.sh"
echo "fetch start $(date -u +%FT%TZ)"
mkdir -p /work/dl && cd /work/dl || exit 10
B=https://math.mit.edu/~drew/grh
for f in SHA256SUMS comparator.json challenge.ndjson.zst con-leche-compare.log con-leche-master.log; do
  curl -sSfL --retry 5 -A curl -o "$f" "$B/$f" || exit 11
done
for t in 1 2 3 4 5 6 7 8; do
  curl -sSfL --retry 5 -C - -A curl -o solution.ndjson.zst "$B/solution.ndjson.zst" && break
  echo "try $t of the large file stopped; resuming in 20 s"; sleep 20
done
ls -l /work/dl; df -h / | tail -1
[ "$(stat -c %s solution.ndjson.zst)" = 7699933588 ] || exit 12
echo "fetch end $(date -u +%FT%TZ)"
