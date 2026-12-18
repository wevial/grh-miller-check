"""rt.py NAME SECONDS CMD... : run one step of a job and keep its record.

Output of the command goes to $OUT/NAME.out (both streams).  One line goes to $OUT/steps.tsv and to
standard output: name, start (UTC), wall seconds, exit code, the largest resident set of any process
the step waited for, in GB.  The command is stopped at SECONDS (exit code 124, as `timeout` gives).
Run as `python3 -I`, so nothing in the working directory or the environment can stand in for a module.
"""
import os, resource, subprocess, sys, time

name, secs, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
out = os.environ.get("OUT", "/work/out")
os.makedirs(out, exist_ok=True)
# A step can be put off on a machine that is already running its script: if $K/defer/NAME exists the
# step is skipped here, and the script's later lines can run it under another name.  Used on 18 December
# to move the two-hour fingerprint of the published export behind the checks that were waited for.
if os.path.exists(os.path.join(os.environ.get("K", "/content/k"), "defer", name)):
    print(f"{name}\tput off (defer)", flush=True)
    sys.exit(0)
# leanchecker replays its target modules as parallel tasks, each with an environment of its own, so
# its memory grows with the thread count: with 8 threads `cond` lost the step at 48.7 GB on 18 December.
# Two threads; one where each environment holds the whole proof of GRH.  --fresh is one task anyway.
if any("leanchecker" in c for c in cmd) and not any("--fresh" in c for c in cmd):
    os.environ["LEAN_NUM_THREADS"] = "1" if name == "leanchecker_bridge" else "2"
start = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
t0 = time.time()
with open(f"{out}/{name}.out", "ab") as f:
    f.write(f"== {name}: start {start}: {' '.join(cmd)[:400]}\n".encode())
    f.flush()
    rc = subprocess.run(["/usr/bin/timeout", "--kill-after=60", str(secs), *cmd], stdin=subprocess.DEVNULL,
                        stdout=f, stderr=subprocess.STDOUT).returncode
    wall = time.time() - t0
    gb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1048576
    f.write(f"== {name}: exit {rc}, {wall:.0f} s, largest process {gb:.1f} GB\n".encode())
line = f"{name}\t{start}\t{wall:.0f}\t{rc}\t{gb:.1f}"
with open(f"{out}/steps.tsv", "a") as f:
    f.write(line + "\n")
print(line, flush=True)
sys.exit(rc)
