#!/bin/bash
# Added on 18 December while `cond` was running.  The plain leanchecker step of work_cond.sh was killed
# by the machine after 83 s at 48.7 GB: leanchecker replays its target modules as parallel tasks, each
# with an environment of its own, and the step had 8 threads.  On 16 December it ran with one.  This runs
# it again with 2, beside the remaining steps of work_cond.sh, which was given a line that waits for
# extra.done (the driver kills whatever nobody still runs when the work script ends).
. "$K/lib.sh"
export LEAN_NUM_THREADS=2
cd /work/repo/lean
step leanchecker2 28800 stdbuf -oL -eL lake env leanchecker -v DetPrimality Statements
touch "$O/extra.done"
note "extra end"
