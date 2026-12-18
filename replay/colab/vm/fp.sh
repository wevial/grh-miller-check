#!/bin/bash
# Added on 18 December while the machines were running: one line of hashes for each constant in the
# exports (export_fingerprint.py), so that the export built on cached Mathlib (`cond`) and the one built
# on Mathlib compiled from source (`src`) can be compared constant by constant on gembox.
. "$K/lib.sh"
X=/work/home/x
for e in main audit sorry; do
  [ -s "$X/$e.export" ] && step "fp_$e" 7200 python3 -I "$K/export_fingerprint.py" table "$X/$e.export" "$O/fp_$e.tsv"
done
step fp_sha 3600 sh -c "cd $X && sha256sum main.export && stat -c '%n %s bytes' main.export"
touch "$O/fp.done"
note "fp end"
