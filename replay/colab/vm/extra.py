"""extra.py ROLE SCRIPT SECONDS : root, detached; runs one more script as nobody under the network filter,
the way driver.py runs the work script.  For a step that has to be added to a machine already at work."""
import os, subprocess, sys

K = "/content/k"
sys.path.insert(0, K)
import nonet  # noqa: E402

role, script, secs = sys.argv[1], sys.argv[2], sys.argv[3]
env = {"HOME": "/work/home", "PATH": f"{K}/bin:/opt/lean/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "K": K, "ROLE": role,
       "OUT": "/work/out", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "NPROC": str(os.cpu_count())}
drop = ["/usr/bin/setpriv", "--reuid=65534", "--regid=65534", "--clear-groups", "--no-new-privs", "--"]
with open(f"{K}/logs/extra.log", "ab") as log:
    rc = subprocess.run(drop + ["/usr/bin/timeout", "--kill-after=120", secs, "/usr/bin/bash", f"{K}/{script}"], cwd="/work",
                        env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                        preexec_fn=nonet.apply).returncode
    log.write(f"== extra exit {rc}\n".encode())
