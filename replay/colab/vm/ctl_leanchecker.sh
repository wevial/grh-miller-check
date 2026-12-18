# The control for leanchecker, as on 16 December: a module holding a false "theorem" put into its
# environment with the kernel's check switched off must be refused; a true one must pass.
cd /work/home/ctl
echo "start $(date -u +%FT%TZ) control for leanchecker (Lean v4.33.1 toolchain, as nobody, network off)"
for m in CtlBad CtlGood; do echo "== lean -o $m.olean $m.lean"; lean -o $m.olean $m.lean; echo "exit $?"; done
for m in CtlGood CtlBad; do echo "== leanchecker -v $m"; LEAN_PATH=/work/home/ctl leanchecker -v $m 2>&1; echo "exit $?"; done
echo "end $(date -u +%FT%TZ)"
