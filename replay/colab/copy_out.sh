#!/bin/bash
# copy_out.sh   On gembox: copy what the machines sent back into out/ROLE/, leaving out what is large
# and can be made again (the tables of hashes, the packed exports) and Python's caches.
HERE=$(cd "$(dirname "$0")" && pwd); D=$HOME/.local/state/garden-grh-colab
for r in cond src uncond export smoke; do
  [ -d "$D/$r/out" ] || continue
  mkdir -p "$HERE/out/$r"
  rsync -a --delete --include='steps.tsv' --exclude='*.tsv' --exclude='*.xz' --exclude='*.part' --exclude='__pycache__' --exclude='*.done' \
        --max-size=3m "$D/$r/out/" "$HERE/out/$r/"
  echo "$r: $(ls "$HERE/out/$r" | wc -l) files, $(du -sh "$HERE/out/$r" | cut -f1)"
done
