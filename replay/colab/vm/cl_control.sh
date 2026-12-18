# The control for con-leche reading compiled files: the two modules of ../CtlGood.lean and ../CtlBad.lean,
# compiled here with Lean v4.33.1.  CtlBad holds a "theorem" ctl_false : False that was put into its
# environment with the kernel's check switched off.  con-leche must accept ctl_true and reject ctl_false.
# It also shows that a con-leche built with v4.36.0 reads files that v4.33.1 wrote.
cd /work/home/clctl
echo "start $(date -u +%FT%TZ) control for con-leche, .olean mode (as nobody, network off)"
for m in CtlGood CtlBad; do echo "== lean -o $m.olean $m.lean (v4.33.1)"; lean -o $m.olean $m.lean; echo "exit $?"; done
for pair in "CtlGood ctl_true" "CtlBad ctl_false"; do
  set -- $pair
  echo "== con-leche --olean --constant=$2 -- $1"
  "$CLB" --jobs=2 --olean --search-path=/work/home/clctl:/opt/lean/lib/lean --constant="$2" -- "$1" 2>&1 | tail -n 15
  echo "exit ${PIPESTATUS[0]}"
done
echo "end $(date -u +%FT%TZ)"
