#!/bin/bash
# A two-minute test of the kit on a small machine, before the long runs.
echo "fetch start $(date -u +%FT%TZ)"; id; python3 --version; git --version
curl -sS -m 20 -I https://github.com | head -1
