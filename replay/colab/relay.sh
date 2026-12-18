#!/bin/bash
# relay.sh   Runs on gembox beside collect.sh:  systemd-run --user --unit=garden-grh-colab-relay --collect bash relay.sh
# Passes the two challenge files that machine `uncond` makes (vm/cl_uncond.sh) on to machine `export`,
# which waits for them (the lines appended to vm/work_export.sh).  A file is sent only once its sha256
# matches the one the machine printed when it packed it, and it is renamed into place on the far side
# after the upload, so the waiting script never sees half a file.
D=$HOME/.local/state/garden-grh-colab; C="$HOME/.local/bin/colab --auth adc"
log() { date -u +"%F %T relay: $*" >> "$D/collect.log"; }
cell() {     # $1: Python for a cell on `export`.  It must print the word DONE_OK built from two pieces
             # ('DONE_'+'OK'): a cell that fails prints its own source in the error, and on 18 December a
             # plain word in the source was taken for success when the file had not arrived.
  printf '%s\n' "$1" > "$D/tmp/relay_cell.py"
  for t in 1 2 3 4 5; do
    timeout 180 $C exec -s grh-export --timeout 120 -f "$D/tmp/relay_cell.py" 2>&1 | grep -q DONE_OK && return 0; sleep 10
  done
  return 1
}
send() {     # $1: local file; $2: its name in /content/k on `export`.  Sent in 30 MB parts (one upload of
             # 136 MB timed out on 18 December; 111 MB had gone through), joined there and moved into place
             # only if the joined file has the size and sha256 of the local one.
  local tmp=$D/tmp/relay_parts; mkdir -p "$tmp"; find "$tmp" -maxdepth 1 -type f -name 'part.*' -delete
  split -b 30M -d "$1" "$tmp/part."
  local n=0 p
  for p in "$tmp"/part.*; do
    for t in 1 2 3 4 5; do
      timeout 300 $C upload -s grh-export "$p" "/content/k/$2.$(basename "$p")" 2>&1 | grep -q Uploaded && break; sleep 20
    done
    n=$((n+1))
  done
  cell "import os, hashlib
a='/content/k/$2'; h=hashlib.sha256(); n=0
with open(a+'.up','wb') as o:
    for i in range($n):
        b=open(a+'.part.%02d'%i,'rb').read(); o.write(b); h.update(b); n+=len(b)
assert n==$(stat -c %s "$1") and h.hexdigest()=='$(sha256sum "$1" | cut -d' ' -f1)', (n, h.hexdigest())
os.chown(a+'.up',0,0); os.chmod(a+'.up',0o644); os.replace(a+'.up',a)
for i in range($n): os.remove(a+'.part.%02d'%i)
print('DONE_'+'OK', os.path.getsize(a))" \
    && log "sent $2 ($(stat -c %s "$1") bytes)" || log "could not send $2"
}
log "started"
for c in tests gm; do
  for i in $(seq 1 1440); do                       # up to 12 hours
    f=$D/uncond/out/challenge_$c.ndjson.xz; p=$D/uncond/out/stub_pack_$c.out
    if [ -s "$f" ] && grep -q "exit 0" "$p" 2>/dev/null; then
      want=$(grep -oE '^[0-9a-f]{64}' "$p" | tail -1)
      if [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$want" ]; then
        [ -s "$D/uncond/out/fp_challenge_$c.tsv" ] && send "$D/uncond/out/fp_challenge_$c.tsv" "fp_challenge_$c.tsv"
        send "$f" "challenge_$c.ndjson.xz"; break
      fi
    fi
    # the machine has gone past the place where it makes this file, or has stopped: tell `export` not to wait
    if grep -q "^cl_help" "$D/uncond/out/steps.tsv" 2>/dev/null || [ -e "$D/uncond/stopped" ]; then
      sleep 400                                    # one more collection, in case the file was on its way
      [ -s "$f" ] && continue
      log "no challenge_$c from uncond"
      [ "$c" = gm ] && cell "open('/content/k/no_gm','w').close(); print('DONE_'+'OK')"
      break
    fi
    sleep 30
  done
done
log "done"
