"""pack.py : root, started by collect_cell.py as a process of its own.  Packs /work/out as nobody,
under the network filter, into a file that root opened in root's directory, and prints tar's exit code.
It is a separate process because the filter is put on between fork and exec (preexec_fn), and doing
that inside the notebook kernel, which has several threads, hung the cell now and then (18 December).
"""
import os, subprocess, sys

K = "/content/k"
sys.path.insert(0, K)
import nonet  # noqa: E402

os.makedirs(K + "/collect", exist_ok=True)
part, final = K + "/collect/out.tgz.part", K + "/collect/out.tgz"
with open(part, "wb") as f:
    rc = subprocess.run(["/usr/bin/setpriv", "--reuid=65534", "--regid=65534", "--clear-groups", "--no-new-privs", "--",
                         "/usr/bin/timeout", "240", "/usr/bin/tar", "czf", "-", "-C", "/work/out", "."],
                        stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, preexec_fn=nonet.apply).returncode
os.replace(part, final)
print(rc)
