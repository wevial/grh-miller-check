#!/bin/bash
# The conditional project at its pinned commit, Mathlib's sources at the commit it pins, and Mathlib's
# published cache of compiled files.  The same three things as `replay.sh fetch` on 16 December.
. "$K/fetch_lib.sh"
echo "fetch start $(date -u +%FT%TZ)"
cd /work
clone https://github.com/MaxFeldman1/Deterministic-Primality-GRH repo $DETPRIM || exit 12
cd /work/repo/lean
cache_get 5 || exit 17
lake build Mathlib || exit 18     # compiles no project module; fetches what Mathlib still needs from the network
du -sh .lake; echo "fetch end $(date -u +%FT%TZ)"
