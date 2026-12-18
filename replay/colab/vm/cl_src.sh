#!/bin/bash
# Added on 18 December while `src` was running, as the last thing its work script does: con-leche,
# reading compiled files directly, on the Mathlib that was compiled here from source (every constant
# of every module that `Mathlib` imports), and on the project's theorems on top of it.
. "$K/cl_lib.sh"
note "con-leche steps start"
cl_ready || { note "con-leche's source was not put on the machine"; exit 0; }
cl_build master || { note "con-leche did not build"; exit 0; }
step cl_help 600 "$CLB" --help
cl_control
cd /work/repo/lean
LP="$(lake env printenv LEAN_PATH):$CORE"
J="--jobs=$TH --progress=10%"
step cl_mathlib_all 28800 "$CLB" $J --olean --search-path="$LP" -- Mathlib
step cl_cond 14400 "$CLB" $J --olean --search-path="$LP" \
  --constant=DetPrimality.millerDet_correct_of_GRH --constant=DetPrimality.millerDet_correct_of_GRH_70 \
  --constant=DetPrimality.millerDetBest_correct_of_GRH -- DetPrimality
# every constant of the project too: this one must NOT be accepted, since five of its theorems rest on sorry
step cl_project_all 14400 "$CLB" $J --olean --search-path="$LP" -- DetPrimality
note "con-leche steps end"
