#!/bin/bash
# The community repository of the November proof at the commit the other project pins, with its cache
# of compiled files; the two projects that state the unconditional test; and Sutherland's list of the
# hashes of the compiled files of his own build.
. "$K/fetch_lib.sh"
echo "fetch start $(date -u +%FT%TZ)"
cd /work
clone https://github.com/leanprover-community/riemann-hypothesis rh f28a764e76a18f68680446bf09682c24d1a8b5c4 || exit 11
clone https://github.com/MaxFeldman1/Deterministic-Primality-GRH repo $DETPRIM || exit 12
clone https://github.com/amrehan/grh-miller gm e3e573a104d39b2f211a68dd5f1b64829942fa6b || exit 13
clone https://github.com/anthropics/zeta-23-lean z23 16a5ce41304fcdaea4e0be7c132e1c361dc26da5 || exit 14
mkdir -p /work/dl
curl -sSfL --retry 5 -A curl -o /work/dl/project-oleans.sha256 https://math.mit.edu/~drew/grh/project-oleans.sha256 || echo "the list of hashes was not fetched"
ulimit -n 65536 2>/dev/null || ulimit -n "$(ulimit -Hn)" 2>/dev/null || true
cd /work/rh
echo "community cache start $(date -u +%FT%TZ)"
cache_get 20 || exit 15
echo "community cache end $(date -u +%FT%TZ)"
lake build --no-build || exit 16   # every compiled file of the default targets is present and current
echo "no-build check end $(date -u +%FT%TZ)"
# for the fallback only: the project on its own, as on the other machines
cd /work/repo/lean
cache_get 5 || exit 17
lake build Mathlib || exit 18
du -sh /work/rh/.lake /work/repo/lean/.lake; df -h / | tail -1; echo "fetch end $(date -u +%FT%TZ)"
