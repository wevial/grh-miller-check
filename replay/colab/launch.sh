#!/bin/bash
# launch.sh ROLE [flags for `colab new`]: start Colab machine grh-ROLE, send the kit, start the driver detached.
# ROLE is cond, src, uncond, export or smoke.  Run where the google-colab-cli tool `colab --auth adc` is signed in.
# NANODA below is the nanoda_bin shipped with the Lean v4.35.0 toolchain; set it to your copy.
set -u
ROLE=$1; shift; S=grh-$ROLE
HERE=$(cd "$(dirname "$0")" && pwd); REPLAY=$(dirname "$HERE"); 
D=$HOME/.local/state/garden-grh-colab; mkdir -p "$D/$ROLE"
C="$HOME/.local/bin/colab --auth adc"
NANODA=${NANODA:-$HOME/.elan/toolchains/leanprover--lean4---v4.35.0/bin/nanoda_bin}
# the kit: this directory's files, the fence (nonet.py), the 16 December scripts, the checker
T=$D/$ROLE/kit; mkdir -p "$T/study/nanoda" "$T/bin"
cp "$HERE"/vm/*.py "$HERE"/vm/*.sh "$HERE"/*.lean "$HERE/export_fingerprint.py" "$HERE/export_show.py" "$HERE/nonet.py" "$T/"
cp "$HERE/vm/bin/elan" "$T/bin/"
cp "$REPLAY"/Check.lean "$REPLAY"/CtlBad.lean "$REPLAY"/CtlGood.lean "$T/study/"
cp "$REPLAY"/nanoda/{ctl.sh,export.sh,export2.sh,Origins.lean,export_count.py,names.txt,names_audit.txt,names_sorry.txt,main.cfg.json,audit.cfg.json,sorry.cfg.json} "$T/study/nanoda/"
cp "$NANODA" "$T/nanoda_bin"
tar czf "$D/$ROLE/kit.tgz" -C "$T" .
echo "kit: $(stat -c %s "$D/$ROLE/kit.tgz") bytes, sha256 $(sha256sum "$D/$ROLE/kit.tgz" | cut -c1-16)"
$C new -s "$S" "$@" 2>&1 | tail -2
ok=0
for t in 1 2 3 4 5 6 7 8; do
  sleep 8
  echo 'import os; os.makedirs("/content/k", exist_ok=True); print("MK", os.cpu_count())' | timeout 200 $C exec -s "$S" --timeout 120 2>&1 | grep -q '^MK' && { ok=1; break; }
done
[ $ok = 1 ] || { echo "the machine did not answer"; exit 1; }
ok=0
for t in 1 2 3 4 5 6; do
  timeout 300 $C upload -s "$S" "$D/$ROLE/kit.tgz" /content/k/kit.tgz 2>&1 | grep -q Uploaded && { ok=1; break; }
  sleep 6
done
[ $ok = 1 ] || { echo "the kit did not upload"; exit 1; }
sed "s/@ROLE@/$ROLE/" "$HERE/vm/start_cell.py" > "$D/$ROLE/start_cell.py"
timeout 300 $C exec -s "$S" --timeout 180 -f "$D/$ROLE/start_cell.py" 2>&1 | tail -3
date -u +"%F %T launched $ROLE ($*)" >> "$D/collect.log"
