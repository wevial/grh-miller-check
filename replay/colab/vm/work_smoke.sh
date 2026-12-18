#!/bin/bash
. "$K/lib.sh"
note "smoke work"
step s_versions 300 sh -c 'lean --version; lake --version; python3 --version; which stdbuf timeout tar zstd time git curl; ulimit -n; ulimit -Hn; id; echo HOME=$HOME; ls -ld /work /content /content/k; curl --version | head -1'
step s_net 120 sh -c 'curl -sS -m 10 -I https://pypi.org | head -1; echo "pypi: curl exit $?"; curl -sS -m 5 http://169.254.169.254/ | head -c 100; echo "metadata: curl exit $?"; touch /content/k/x 2>&1; echo "write to the kit: exit $?"'
mkdir -p "$H/ctl"; cp "$K"/study/CtlBad.lean "$K"/study/CtlGood.lean "$H/ctl/"; cp "$K"/study/nanoda/* "$X"/
ln -sfn /opt/l4e "$H/lean4export"; cp "$N" "$H/nanoda_bin"
step leanchecker_control 600 bash "$K/ctl_leanchecker.sh"
step nanoda_control 600 bash "$X/ctl.sh"
printf 's:Nat\ts:add_comm\n' > "$X/one.tsv"
step s_export 600 sh -c "cd $X && $E/lean4export-file one.tsv Init > one.export && $E/lean4export Init -- Nat.add_comm > one2.export && cmp one.export one2.export && echo same && wc -c one.export"
cfg "$X/one.export" > "$X/one.cfg.json"
step s_nanoda 600 "$N" "$X/one.cfg.json"
( cd /opt/lean/lib/lean && find Init/Data/Nat -name '*.olean' | sed 's/\.olean$//' | sort | head -50 ) > "$X/list.txt"
step s_compare 600 lean --run "$K/CompareOleans.lean" /opt/lean/lib/lean /opt/lean/lib/lean "$X/list.txt"
step s_hash 600 python3 -I "$K/hashtree.py" /opt/lean/lib/lean/Init/Data/Nat "$X/h.sha256"
step s_cmpbytes 600 python3 -I "$K/cmp_bytes.py" /opt/lean/lib/lean/Init/Data/Nat /opt/lean/lib/lean/Init/Data/Nat "$O/differ_smoke.txt"
step s_probe 600 lean "$K/Probe.lean"
step s_lake 600 sh -c 'mkdir -p /work/home/lk && cd /work/home/lk && printf "name = \"t\"\n[[lean_lib]]\nname = \"T\"\n" > lakefile.toml && echo "leanprover/lean4:v4.33.1" > lean-toolchain && echo "def x := 1" > T.lean && lake build T && lake env printenv LEAN_PATH'
note "smoke end"
