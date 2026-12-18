set -u
X=/work/home/x; E=/work/home/lean4export/.lake/build/bin/lean4export; N=/work/home/nanoda_bin
cfg() { printf '{"use_stdin":false,"export_file_path":"%s","permitted_axioms":["propext","Quot.sound","Classical.choice"],"unpermitted_axiom_hard_error":true,"nat_extension":true,"string_extension":true,"pp_declars":["%s"],"pp_to_stdout":true}' "$1" "$2"; }
cd /work/home/ctl
for pair in "CtlGood ctl_true" "CtlBad ctl_false"; do
  set -- $pair
  echo "== lean4export $1 -- $2"
  LEAN_PATH=/work/home/ctl "$E" "$1" -- "$2" > "$X/$1.export"; echo "exit $? ($(wc -l < "$X/$1.export") lines)"
  head -c 170 "$X/$1.export"; echo
  cfg "$X/$1.export" "$2" > "$X/$1.cfg.json"
  echo "== nanoda_bin on $1.export"
  "$N" "$X/$1.cfg.json" 2>&1 | cut -c1-300 | head -n 12; echo "exit ${PIPESTATUS[0]}"
done
